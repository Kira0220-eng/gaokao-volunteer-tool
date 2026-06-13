import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from backend.app import create_app, server_config_from_env
from backend.data_store import OFFICIAL_SOURCES
from backend.data_store import DataStore


class AppTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp.name) / "admissions.db"
        store = DataStore(self.db_path)
        store.initialize()
        store.seed_demo_data()
        self.client = create_app(self.db_path).test_client()

    def tearDown(self):
        self.tmp.cleanup()

    def test_server_config_defaults_to_private_localhost_port(self):
        with patch.dict(os.environ, {}, clear=True):
            config = server_config_from_env()

        self.assertEqual(config, {"host": "127.0.0.1", "port": 5000})

    def test_server_config_can_bind_lan_host_and_custom_port(self):
        with patch.dict(os.environ, {"GAOKAO_HOST": "0.0.0.0", "GAOKAO_PORT": "8088"}, clear=True):
            config = server_config_from_env()

        self.assertEqual(config, {"host": "0.0.0.0", "port": 8088})

    def test_health_reports_ok(self):
        response = self.client.get("/api/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["status"], "ok")
        self.assertGreaterEqual(response.json["programCount"], 40)
        self.assertIn("dataQuality", response.json)
        quality = response.json["dataQuality"]
        self.assertIn("majorMappingCoveragePercent", quality)
        self.assertIn("parseCompletionPercent", quality)
        self.assertIn("latestSyncAt", quality)
        self.assertIn("privateProgramCount", quality)
        self.assertIn("cooperationProgramCount", quality)

    def test_recommend_returns_tiers_and_fallback_ai_for_7_choose_3(self):
        response = self.client.post(
            "/api/recommend",
            json={
                "score": 655,
                "rank": "",
                "subjects": ["物理", "化学", "生物"],
                "directionType": "理工类",
                "provincePreferences": [],
                "majorCategories": ["计算机类", "工科类"],
                "majorPreferences": ["计算机科学与技术", "软件工程"],
                "allowPrivate": True,
                "allowCooperation": True,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("recommendations", response.json)
        self.assertIn("filterSummary", response.json["recommendations"])
        self.assertIn("AI建议暂不可用", response.json["advice"]["title"])

    def test_recommend_validates_three_subjects(self):
        response = self.client.post(
            "/api/recommend",
            json={
                "score": "600",
                "subjects": ["物理", "化学"],
                "majorPreferences": ["软件工程"],
            },
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("选科必须正好选择3门", response.json["error"])

    def test_recommend_accepts_empty_major_filters_as_unrestricted(self):
        response = self.client.post(
            "/api/recommend",
            json={
                "score": "600",
                "rank": "25000",
                "subjects": ["物理", "化学", "生物"],
                "majorCategories": [],
                "majorPreferences": [],
                "allowPrivate": True,
                "allowCooperation": True,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["profile"]["majorCategories"], [])
        self.assertEqual(response.json["profile"]["majorPreferences"], [])

    def test_recommend_applies_risk_preference_when_no_custom_strategy_is_sent(self):
        response = self.client.post(
            "/api/recommend",
            json={
                "score": "655",
                "rank": "7800",
                "subjects": ["物理", "化学", "生物"],
                "majorCategories": [],
                "majorPreferences": [],
                "riskPreference": "稳妥",
                "allowPrivate": True,
                "allowCooperation": True,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["recommendations"]["tierTargets"]["aspire"], 10)
        self.assertEqual(response.json["recommendations"]["tierTargets"]["stable"], 45)
        self.assertEqual(response.json["recommendations"]["tierTargets"]["safe"], 25)

    def test_sync_downloads_sources_and_updates_reference_data_in_one_click(self):
        known = OFFICIAL_SOURCES[0]
        with patch(
            "backend.app.download_official_sources",
            return_value=[
                {
                    "url": known["source_url"],
                    "title": "乱码标题不会展示",
                    "year": known["year"],
                    "status": "ok",
                    "savedFiles": [known["source_file"]],
                    "parsedCount": 0,
                    "failedCount": 0,
                    "message": "ok",
                }
            ],
        ):
            response = self.client.post("/api/data/sync")

        self.assertEqual(response.status_code, 200)
        self.assertGreater(response.json["totalOfficialPrograms"], 0)
        self.assertIn("同步更新", response.json["notice"])
        self.assertIn("AI 自动整理官方来源", response.json["notice"])
        self.assertIn("正式填报前", response.json["notice"])
        self.assertNotIn("人工核验", response.json["notice"])
        self.assertTrue(
            any(source["source_title"] == known["source_title"] for source in response.json["sources"])
        )

    def test_import_notice_uses_official_source_confirmation_wording(self):
        response = self.client.post("/api/data/import")

        self.assertEqual(response.status_code, 200)
        self.assertIn("AI 自动整理官方来源", response.json["notice"])
        self.assertIn("正式填报前", response.json["notice"])
        self.assertNotIn("人工核验", response.json["notice"])

    def test_recommend_uses_imported_official_exam_rows_for_larger_candidate_pool(self):
        known = OFFICIAL_SOURCES[0]
        store = DataStore(self.db_path)
        rows = []
        for i in range(18):
            rows.append(
                {
                    "university": "杭州电子科技大学",
                    "major": f"计算机科学与技术{i}",
                    "city": "杭州",
                    "province": "浙江",
                    "school_province": "浙江",
                    "required_subjects": "待核验",
                    "subject": "待核验",
                    "major_category": "计算机类",
                    "major_tags": "计算机科学与技术,计算机类",
                    "school_type": "待核验",
                    "cooperation": "否",
                    "min_score": 670 - i,
                    "min_rank": 5000 + i * 300,
                    "year": 2025,
                    "source": known["source_title"],
                    "source_key": known["source_key"],
                    "source_url": known["source_url"],
                    "source_title": known["source_title"],
                    "source_file": "data/official_sources/first.xls",
                    "source_status": "official_exam_parsed",
                    "source_excerpt": "浙江省教育考试院官方投档表",
                    "verify_required": 1,
                    "source_type": "zhejiang_exam",
                    "school_code": "0006",
                    "major_code": f"{i:03d}",
                    "batch": "第一段",
                    "plan_count": 20,
                }
            )
        store.import_official_programs(known, rows)

        response = self.client.post(
            "/api/recommend",
            json={
                "score": 656,
                "rank": "",
                "subjects": ["物理", "化学", "生物"],
                "provincePreferences": ["浙江"],
                "majorCategories": ["计算机类"],
                "majorPreferences": [],
                "allowPrivate": True,
                "allowCooperation": True,
            },
        )

        self.assertEqual(response.status_code, 200)
        recommendations = response.json["recommendations"]
        self.assertGreaterEqual(recommendations["totalUnits"], 18)
        self.assertEqual(response.json["dataStats"]["officialExamProgramCount"], 18)
        self.assertIn("官方投档库", response.json["dataNotice"])
        self.assertIn("AI 已自动整理官方投档线", response.json["dataNotice"])
        self.assertIn("正式填报前请回到官方来源核对", response.json["dataNotice"])
        self.assertNotIn("待人工核验", response.json["dataNotice"])
        self.assertTrue(
            all(item["source_type"] == "zhejiang_exam" for item in recommendations["candidatePool"])
        )
        first_item = recommendations["candidatePool"][0]
        self.assertEqual(first_item["school_code"], "0006")
        self.assertIn("major_code", first_item)
        self.assertIn("tuition", first_item)
        self.assertIn("program_note", first_item)
        self.assertNotIn("officialFields", first_item)

    def test_wishlist_annotate_download_name_matches_import_review_area(self):
        response = self.client.post(
            "/api/wishlist/annotate",
            data={
                "score": "655",
                "rank": "7800",
                "subjects": "物理,化学,生物",
                "file": (io.BytesIO("院校,专业,省份\n不存在大学,虚构专业,浙江\n".encode("utf-8")), "missing.csv"),
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("checked-imported-wishlist.csv", response.headers["Content-Disposition"])


if __name__ == "__main__":
    unittest.main()
