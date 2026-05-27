import unittest

from backend.recommender import recommend_choices


SAMPLE_PROGRAMS = [
    {
        "university": "浙江大学城市学院",
        "major": "计算机类",
        "city": "杭州",
        "province": "浙江",
        "subject": "物理",
        "school_type": "公办",
        "cooperation": "否",
        "min_score": 610,
        "min_rank": 18000,
        "year": 2025,
        "source": "示例数据",
    },
    {
        "university": "宁波理工学院",
        "major": "计算机科学与技术",
        "city": "宁波",
        "province": "浙江",
        "subject": "物理",
        "school_type": "公办",
        "cooperation": "否",
        "min_score": 590,
        "min_rank": 28000,
        "year": 2025,
        "source": "示例数据",
    },
    {
        "university": "温州医科大学",
        "major": "临床医学",
        "city": "温州",
        "province": "浙江",
        "subject": "物理",
        "school_type": "公办",
        "cooperation": "否",
        "min_score": 620,
        "min_rank": 15000,
        "year": 2025,
        "source": "示例数据",
    },
    {
        "university": "浙江树人学院",
        "major": "计算机科学与技术",
        "city": "杭州",
        "province": "浙江",
        "subject": "物理",
        "school_type": "民办",
        "cooperation": "否",
        "min_score": 520,
        "min_rank": 78000,
        "year": 2025,
        "source": "示例数据",
    },
]


class RecommenderTests(unittest.TestCase):
    def test_recommend_choices_groups_by_conservative_rank_gap(self):
        result = recommend_choices(
            SAMPLE_PROGRAMS,
            {
                "score": 600,
                "rank": 25000,
                "subject": "物理",
                "majorPreference": "计算机",
                "riskPreference": "稳妥",
                "allowPrivate": True,
                "allowCooperation": True,
            },
        )

        self.assertGreaterEqual(len(result["aspire"]), 1)
        self.assertGreaterEqual(len(result["stable"]), 1)
        self.assertGreaterEqual(len(result["safe"]), 1)
        self.assertEqual(result["aspire"][0]["tier"], "冲刺")
        self.assertEqual(result["stable"][0]["tier"], "稳妥")
        self.assertEqual(result["safe"][0]["tier"], "保底")

    def test_recommend_choices_respects_city_major_and_private_filters(self):
        result = recommend_choices(
            SAMPLE_PROGRAMS,
            {
                "score": 600,
                "rank": 25000,
                "subject": "物理",
                "cityPreference": "宁波",
                "majorPreference": "计算机",
                "allowPrivate": False,
                "allowCooperation": True,
            },
        )

        all_items = result["aspire"] + result["stable"] + result["safe"]
        self.assertTrue(all_items)
        self.assertTrue(all(item["city"] == "宁波" for item in all_items))
        self.assertTrue(all("计算机" in item["major"] for item in all_items))
        self.assertTrue(all(item["school_type"] != "民办" for item in all_items))

    def test_recommend_choices_reports_insufficient_data(self):
        result = recommend_choices(
            SAMPLE_PROGRAMS,
            {
                "score": 400,
                "rank": 200000,
                "subject": "历史",
                "majorPreference": "考古",
                "allowPrivate": False,
                "allowCooperation": False,
            },
        )

        self.assertTrue(result["insufficientData"])
        self.assertIn("数据不足", result["message"])


if __name__ == "__main__":
    unittest.main()
