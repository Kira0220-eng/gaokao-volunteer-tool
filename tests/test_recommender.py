import unittest

from backend.data_store import DEMO_PROGRAMS
from backend.recommender import recommend_choices, subjects_satisfy_requirement


class RecommenderTests(unittest.TestCase):
    def test_subjects_satisfy_requirement_for_physics_chemistry(self):
        self.assertTrue(subjects_satisfy_requirement(["物理", "化学", "生物"], "物理,化学"))
        self.assertFalse(subjects_satisfy_requirement(["物理", "生物", "技术"], "物理,化学"))
        self.assertTrue(subjects_satisfy_requirement(["历史", "地理", "思想政治"], "不限"))

    def test_recommend_choices_filters_by_subject_requirement(self):
        result = recommend_choices(
            DEMO_PROGRAMS,
            {
                "score": 655,
                "rank": 7000,
                "subjects": ["历史", "地理", "思想政治"],
                "majorCategories": ["计算机类"],
                "majorPreferences": ["计算机科学与技术"],
                "allowPrivate": True,
                "allowCooperation": True,
            },
        )

        all_items = result["aspire"] + result["stable"] + result["safe"]
        self.assertTrue(all("物理" not in item["required_subjects"] for item in all_items))

    def test_recommend_choices_supports_province_and_major_filters(self):
        result = recommend_choices(
            DEMO_PROGRAMS,
            {
                "score": 600,
                "rank": 25000,
                "subjects": ["物理", "化学", "生物"],
                "provincePreferences": ["浙江"],
                "majorCategories": ["计算机类"],
                "majorPreferences": ["计算机科学与技术", "软件工程"],
                "allowPrivate": False,
                "allowCooperation": False,
            },
        )

        all_items = result["aspire"] + result["stable"] + result["safe"]
        self.assertTrue(all_items)
        self.assertTrue(all(item["school_province"] == "浙江" for item in all_items))
        self.assertTrue(all(item["school_type"] != "民办" for item in all_items))
        self.assertTrue(all(item["cooperation"] != "是" for item in all_items))

    def test_high_score_has_candidates_when_major_filter_is_narrow(self):
        result = recommend_choices(
            DEMO_PROGRAMS,
            {
                "score": 655,
                "rank": 7000,
                "subjects": ["物理", "化学", "生物"],
                "majorCategories": ["计算机类", "工科类"],
                "majorPreferences": ["计算机科学与技术"],
                "allowPrivate": True,
                "allowCooperation": True,
            },
        )

        total = sum(len(result[key]) for key in ["aspire", "stable", "safe"])
        self.assertGreater(total, 0)
        self.assertFalse(result["insufficientData"])


if __name__ == "__main__":
    unittest.main()
