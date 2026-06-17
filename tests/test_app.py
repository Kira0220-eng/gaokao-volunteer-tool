import os
import tempfile
import unittest
from io import BytesIO
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile
from xml.etree import ElementTree as ET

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
        self.assertIn("parseDisplaySourceCount", quality)
        self.assertIn("parsedDisplaySourceCount", quality)
        self.assertIn("registeredSourceCount", quality)
        self.assertIn("parseTargetSourceCount", quality)
        self.assertIn("parsedParseTargetSourceCount", quality)
        self.assertIn("showParseCompletion", quality)

    def test_health_only_counts_truly_parse_required_sources_in_parse_completion(self):
        response = self.client.get("/api/health")

        self.assertEqual(response.status_code, 200)
        quality = response.json["dataQuality"]
        self.assertEqual(quality["parseDisplaySourceCount"], 2)
        self.assertEqual(quality["parsedDisplaySourceCount"], 0)
        self.assertTrue(quality["showParseCompletion"])

    def test_recommend_returns_tiers_and_fallback_ai_for_7_choose_3(self):
        response = self.client.post(
            "/api/recommend",
            json={
                "score": 655,
                "rank": "",
                "subjects": ["物理", "化学", "生物"],
                "directionType": "理工类",
                "provincePreferences": [],
                "majorCategories": ["工学"],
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

    def test_recommend_rejects_impossible_score_and_rank_values(self):
        base_payload = {
            "subjects": ["物理", "化学", "生物"],
            "majorCategories": [],
            "majorPreferences": [],
            "allowPrivate": True,
            "allowCooperation": True,
        }

        for score in ["-1", "800"]:
            response = self.client.post("/api/recommend", json={**base_payload, "score": score, "rank": "18000"})
            self.assertEqual(response.status_code, 400)
            self.assertIn("高考分数", response.json["error"])

        response = self.client.post("/api/recommend", json={**base_payload, "score": "655", "rank": "0"})

        self.assertEqual(response.status_code, 400)
        self.assertIn("全省位次", response.json["error"])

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
                    "required_subjects": "物理,化学",
                    "subject": "物理,化学",
                    "major_category": "工学",
                    "major_tags": "计算机科学与技术,工学",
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
                "majorCategories": ["工学"],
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

    def test_recommend_template_exports_excel_with_frozen_header_and_gray_bold_titles(self):
        response = self.client.get("/api/recommend/export")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.mimetype,
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        self.assertIn("recommendation-export-template.xlsx", response.headers["Content-Disposition"])

        with ZipFile(BytesIO(response.data)) as workbook:
            workbook_xml = ET.fromstring(workbook.read("xl/workbook.xml"))
            ns = {"main": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
            sheet_name = workbook_xml.find("main:sheets/main:sheet", ns).attrib["name"]
            self.assertEqual(sheet_name, "志愿表模板")

            sheet_xml = ET.fromstring(workbook.read("xl/worksheets/sheet1.xml"))
            pane = sheet_xml.find("main:sheetViews/main:sheetView/main:pane", ns)
            self.assertIsNotNone(pane)
            self.assertEqual(pane.attrib["topLeftCell"], "A2")
            self.assertEqual(pane.attrib["state"], "frozen")

            row_values = [
                cell.find("main:is/main:t", ns).text
                for cell in sheet_xml.findall("main:sheetData/main:row[@r='1']/main:c", ns)
            ]
            self.assertEqual(
                row_values,
                [
                    "序号",
                    "梯度",
                    "院校",
                    "专业",
                    "院校代码",
                    "专业代码",
                    "省份",
                    "城市",
                    "批次",
                    "计划数",
                    "年份",
                    "最低分",
                    "最低位次",
                    "分差",
                    "分数段",
                    "匹配方式",
                    "来源链接",
                ],
            )

            sheet_text = workbook.read("xl/worksheets/sheet1.xml").decode("utf-8")
            self.assertNotIn("选科要求", sheet_text)
            self.assertNotIn("学费", sheet_text)
            self.assertNotIn("备注", sheet_text)
            self.assertNotIn("排序说明", sheet_text)

            styles_xml = ET.fromstring(workbook.read("xl/styles.xml"))
            fills = styles_xml.find("main:fills", ns)
            fonts = styles_xml.find("main:fonts", ns)
            cell_xfs = styles_xml.find("main:cellXfs", ns)
            self.assertIsNotNone(fills)
            self.assertIsNotNone(fonts)
            self.assertIsNotNone(cell_xfs)
            self.assertGreaterEqual(int(fills.attrib["count"]), 3)
            self.assertGreaterEqual(int(fonts.attrib["count"]), 2)
            self.assertGreaterEqual(int(cell_xfs.attrib["count"]), 2)

    def test_wishlist_export_endpoint_returns_excel_without_removed_columns(self):
        response = self.client.post(
            "/api/wishlist/export",
            json={
                "rows": [
                    {
                        "sequence": 1,
                        "tier": "冲刺",
                        "university": "中国人民大学",
                        "major": "人工智能",
                        "schoolCode": "1159",
                        "majorCode": "021",
                        "province": "北京",
                        "city": "北京",
                        "batch": "第一段",
                        "planCount": 4,
                        "year": 2025,
                        "minScore": 686,
                        "minRank": 755,
                        "scoreGap": 20,
                        "scoreBand": "+15~+20",
                        "matchLevel": "严格匹配",
                        "sourceUrl": "https://example.com/source",
                    }
                ]
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.mimetype,
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        self.assertIn("right-side-80-wishlist.xlsx", response.headers["Content-Disposition"])

        with ZipFile(BytesIO(response.data)) as workbook:
            sheet_text = workbook.read("xl/worksheets/sheet1.xml").decode("utf-8")
            self.assertIn("中国人民大学", sheet_text)
            self.assertNotIn("选科要求", sheet_text)
            self.assertNotIn("学费", sheet_text)
            self.assertNotIn("备注", sheet_text)
            self.assertNotIn("排序说明", sheet_text)

    def test_wishlist_endpoint_saves_and_loads_current_order(self):
        rows = [
            {"sequence": 1, "university": "浙江大学", "major": "人工智能"},
            {"sequence": 2, "university": "杭州电子科技大学", "major": "软件工程"},
        ]

        save_response = self.client.put("/api/wishlist", json={"rows": rows})
        load_response = self.client.get("/api/wishlist")

        self.assertEqual(save_response.status_code, 200)
        self.assertEqual(save_response.json["count"], 2)
        self.assertEqual(load_response.status_code, 200)
        self.assertEqual(load_response.json["rows"], rows)

    def test_wishlist_endpoint_rejects_more_than_eighty_rows(self):
        rows = [{"sequence": index + 1, "university": f"学校{index}", "major": "专业"} for index in range(81)]

        response = self.client.put("/api/wishlist", json={"rows": rows})

        self.assertEqual(response.status_code, 400)
        self.assertIn("不能超过80个", response.json["error"])

if __name__ == "__main__":
    unittest.main()
