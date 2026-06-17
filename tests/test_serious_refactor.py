import tempfile
import unittest
from pathlib import Path

from backend.app import create_app
from backend.data_store import DataStore


class SeriousRefactorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp.name) / "admissions.db"
        store = DataStore(self.db_path)
        store.initialize()
        store.seed_official_reference_data()
        self.client = create_app(self.db_path).test_client()

    def tearDown(self):
        self.tmp.cleanup()

    def test_options_endpoint_is_data_driven_and_complete(self):
        response = self.client.get("/api/options")

        self.assertEqual(response.status_code, 200)
        self.assertGreaterEqual(len(response.json["provinces"]), 31)
        self.assertIn("\u82f1\u8bed", response.json["majors"])
        self.assertIn("\u6587\u5b66", response.json["majorCategories"])
        self.assertIn("\u5de5\u5b66", response.json["majorCategories"])
        self.assertNotIn("\u8bed\u8a00\u7c7b", response.json["majorCategories"])

    def test_sources_endpoint_lists_official_sources(self):
        response = self.client.get("/api/sources")

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json["sources"])
        self.assertTrue(all(source["source_url"].startswith("https://") for source in response.json["sources"]))

    def test_recommendation_items_include_source_evidence(self):
        response = self.client.post(
            "/api/recommend",
            json={
                "score": 655,
                "rank": "7800",
                "subjects": ["\u7269\u7406", "\u5316\u5b66", "\u751f\u7269"],
                "provincePreferences": [],
                "majorCategories": ["\u5de5\u5b66"],
                "majorPreferences": ["\u8ba1\u7b97\u673a\u79d1\u5b66\u4e0e\u6280\u672f"],
                "allowPrivate": True,
                "allowCooperation": True,
            },
        )

        self.assertEqual(response.status_code, 200)
        items = []
        for key in ["aspire", "stable", "safe"]:
            items.extend(response.json["recommendations"][key])
        self.assertLessEqual(len(items), 80)
        self.assertTrue(items)
        self.assertTrue(all("sourceEvidence" in item for item in items))
        self.assertTrue(all(item["verifyRequired"] for item in items))

    def test_computer_recommendation_keeps_related_hdu_programs(self):
        response = self.client.post(
            "/api/recommend",
            json={
                "score": 655,
                "rank": "7800",
                "subjects": ["\u7269\u7406", "\u5316\u5b66", "\u751f\u7269"],
                "provincePreferences": ["\u6d59\u6c5f"],
                "majorCategories": ["\u5de5\u5b66"],
                "majorPreferences": ["\u8ba1\u7b97", "\u8f6f\u4ef6", "\u4eba\u5de5\u667a\u80fd"],
                "allowPrivate": True,
                "allowCooperation": True,
            },
        )

        self.assertEqual(response.status_code, 200)
        items = []
        for key in ["aspire", "stable", "safe"]:
            items.extend(response.json["recommendations"][key])
        hdu_items = [
            item
            for item in items
            if item["university"] == "\u676d\u5dde\u7535\u5b50\u79d1\u6280\u5927\u5b66"
        ]
        hdu_majors = {item["major"] for item in hdu_items}
        self.assertGreaterEqual(len(hdu_items), 3)
        self.assertIn("\u8ba1\u7b97\u673a\u79d1\u5b66\u4e0e\u6280\u672f", hdu_majors)
        self.assertIn("\u8f6f\u4ef6\u5de5\u7a0b", hdu_majors)

    def test_recommendation_api_returns_fill_mode_fields(self):
        response = self.client.post(
            "/api/recommend",
            json={
                "score": 666,
                "rank": "6900",
                "subjects": ["\u7269\u7406", "\u5316\u5b66", "\u751f\u7269"],
                "provincePreferences": ["\u6d59\u6c5f"],
                "majorCategories": ["\u5de5\u5b66"],
                "majorPreferences": ["\u8ba1\u7b97\u673a\u79d1\u5b66\u4e0e\u6280\u672f"],
                "allowPrivate": True,
                "allowCooperation": True,
            },
        )

        self.assertEqual(response.status_code, 200)
        recommendations = response.json["recommendations"]
        items = []
        for key in ["aspire", "stable", "safe"]:
            items.extend(recommendations[key])
        self.assertEqual(recommendations["targetUnits"], 80)
        self.assertLessEqual(recommendations["totalUnits"], 80)
        self.assertEqual(recommendations["totalUnits"], len(items))
        self.assertTrue(recommendations["fillSummary"])
        self.assertTrue(all("matchLevel" in item for item in items))
        self.assertTrue(all("fillRank" in item for item in items))

    def test_invalid_custom_strategy_returns_clear_400(self):
        response = self.client.post(
            "/api/recommend",
            json={
                "score": 666,
                "rank": "6900",
                "subjects": ["\u7269\u7406", "\u5316\u5b66", "\u751f\u7269"],
                "majorCategories": ["\u5de5\u5b66"],
                "majorPreferences": [],
                "allowPrivate": True,
                "allowCooperation": True,
                "strategy": {
                    "mode": "custom",
                    "bands": [
                        {
                            "id": "stable_0_5",
                            "tier": "stable",
                            "minGap": -5,
                            "maxGap": 0,
                            "targetSlots": 1,
                            "candidateSlots": 2,
                        }
                    ],
                },
            },
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("\u76ee\u6807\u4e0d\u662f80", response.json["error"])


if __name__ == "__main__":
    unittest.main()
