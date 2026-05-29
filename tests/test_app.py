import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from backend.app import create_app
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

    def test_health_reports_ok(self):
        response = self.client.get("/api/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["status"], "ok")
        self.assertGreaterEqual(response.json["programCount"], 40)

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
        self.assertTrue(
            any(source["source_title"] == known["source_title"] for source in response.json["sources"])
        )


if __name__ == "__main__":
    unittest.main()
