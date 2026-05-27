import tempfile
import unittest
from pathlib import Path

from backend.app import create_app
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


if __name__ == "__main__":
    unittest.main()
