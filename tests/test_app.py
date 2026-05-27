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
        self.assertGreaterEqual(response.json["programCount"], 8)

    def test_recommend_returns_tiers_and_fallback_ai(self):
        response = self.client.post(
            "/api/recommend",
            json={
                "score": 600,
                "rank": 25000,
                "subject": "物理",
                "majorPreference": "计算机",
                "cityPreference": "",
                "allowPrivate": False,
                "allowCooperation": False,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("recommendations", response.json)
        self.assertIn("advice", response.json)
        self.assertIn("AI建议暂不可用", response.json["advice"]["title"])

    def test_recommend_validates_required_fields(self):
        response = self.client.post("/api/recommend", json={"score": ""})

        self.assertEqual(response.status_code, 400)
        self.assertIn("请补充", response.json["error"])


if __name__ == "__main__":
    unittest.main()
