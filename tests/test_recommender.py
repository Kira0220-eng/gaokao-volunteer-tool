import unittest

from backend.data_store import DEMO_PROGRAMS, OFFICIAL_REFERENCE_PROGRAMS
from backend.recommender import recommend_choices, subjects_satisfy_requirement


class RecommenderTests(unittest.TestCase):
    def _all_items(self, result):
        return result["aspire"] + result["stable"] + result["safe"]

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
                "score": 650,
                "rank": 9000,
                "subjects": ["物理", "化学", "生物"],
                "provincePreferences": ["浙江"],
                "majorCategories": ["计算机类"],
                "majorPreferences": ["计算机科学与技术", "软件工程"],
                "allowPrivate": False,
                "allowCooperation": False,
            },
        )

        all_items = result["aspire"] + result["stable"] + result["safe"]
        self.assertLessEqual(len(all_items), result["targetUnits"])
        self.assertTrue(all(item["school_type"] != "民办" for item in all_items))
        self.assertTrue(all(item["cooperation"] != "是" for item in all_items))
        strict_items = [item for item in all_items if item["matchLevel"] == "严格匹配"]
        self.assertTrue(strict_items)
        self.assertTrue(all(item["school_province"] == "浙江" for item in strict_items))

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

    def test_empty_specific_majors_do_not_restrict_category_filter(self):
        result = recommend_choices(
            DEMO_PROGRAMS,
            {
                "score": 600,
                "rank": 25000,
                "subjects": ["物理", "化学", "生物"],
                "majorCategories": ["语言类"],
                "majorPreferences": [],
                "allowPrivate": True,
                "allowCooperation": True,
            },
        )

        all_items = self._all_items(result)
        self.assertTrue(all_items)
        strict_items = [item for item in all_items if item["matchLevel"] == "严格匹配"]
        self.assertTrue(strict_items)
        self.assertTrue(all(item["major_category"] == "语言类" for item in strict_items))
        self.assertTrue(all(item["major"] for item in strict_items))
        self.assertEqual(result["filterSummary"]["majorPreferences"], [])

    def test_no_major_filters_means_all_majors_are_allowed(self):
        result = recommend_choices(
            DEMO_PROGRAMS,
            {
                "score": 600,
                "rank": 25000,
                "subjects": ["物理", "化学", "生物"],
                "majorCategories": [],
                "majorPreferences": [],
                "allowPrivate": True,
                "allowCooperation": True,
            },
        )

        all_items = self._all_items(result)
        categories = {item["major_category"] for item in all_items}
        self.assertGreater(len(categories), 1)
        self.assertEqual(result["filterSummary"]["majorCategories"], [])
        self.assertEqual(result["filterSummary"]["majorPreferences"], [])

    def test_high_score_computer_profile_fills_eighty_units_with_expansion_metadata(self):
        result = recommend_choices(
            OFFICIAL_REFERENCE_PROGRAMS,
            {
                "score": 666,
                "rank": 6900,
                "subjects": ["物理", "化学", "生物"],
                "provincePreferences": ["浙江"],
                "majorCategories": ["计算机类"],
                "majorPreferences": ["计算机科学与技术"],
                "allowPrivate": True,
                "allowCooperation": True,
            },
        )

        all_items = self._all_items(result)
        unique_units = {(item["university"], item["major"], item["year"]) for item in all_items}
        self.assertEqual(result["targetUnits"], 80)
        self.assertLessEqual(result["totalUnits"], 80)
        self.assertEqual(len(all_items), result["totalUnits"])
        self.assertEqual(len(unique_units), result["totalUnits"])
        self.assertEqual([item["fillRank"] for item in all_items], list(range(1, result["totalUnits"] + 1)))
        self.assertTrue(result["aspire"])
        self.assertTrue(result["safe"])
        self.assertTrue(all(item["matchLevel"] for item in all_items))
        self.assertTrue(all("expansionReason" in item for item in all_items))
        self.assertTrue(any(item["matchLevel"] != "严格匹配" for item in all_items))
        self.assertTrue(result["fillSummary"])

    def test_fill_mode_keeps_subject_private_and_cooperation_as_hard_constraints(self):
        result = recommend_choices(
            OFFICIAL_REFERENCE_PROGRAMS,
            {
                "score": 600,
                "rank": 25000,
                "subjects": ["历史", "地理", "思想政治"],
                "majorCategories": [],
                "majorPreferences": [],
                "allowPrivate": False,
                "allowCooperation": False,
            },
        )

        all_items = self._all_items(result)
        self.assertTrue(all_items)
        self.assertTrue(all("物理" not in item["required_subjects"] for item in all_items))
        self.assertTrue(all(item["school_type"] != "民办" for item in all_items))
        self.assertTrue(all(item["cooperation"] != "是" for item in all_items))

    def test_fill_mode_reports_when_official_candidates_are_below_eighty(self):
        result = recommend_choices(
            OFFICIAL_REFERENCE_PROGRAMS[:3],
            {
                "score": 666,
                "rank": 6900,
                "subjects": ["物理", "化学", "生物"],
                "majorCategories": [],
                "majorPreferences": [],
                "allowPrivate": True,
                "allowCooperation": True,
            },
        )

        all_items = self._all_items(result)
        self.assertEqual(result["targetUnits"], 80)
        self.assertEqual(result["totalUnits"], len(all_items))
        self.assertLess(result["totalUnits"], 80)
        self.assertIn("不足部分不会用无关专业硬凑", result["message"])

    def test_recommend_choices_excludes_programs_with_unverified_location(self):
        result = recommend_choices(
            [
                {
                    **DEMO_PROGRAMS[0],
                    "city": "待核验",
                    "school_province": "待核验",
                    "province": "待核验",
                },
                DEMO_PROGRAMS[1],
            ],
            {
                "score": 670,
                "rank": 3900,
                "subjects": ["物理", "化学", "生物"],
                "majorCategories": [],
                "majorPreferences": [],
                "allowPrivate": True,
                "allowCooperation": True,
            },
        )

        all_items = self._all_items(result)
        self.assertTrue(all_items)
        self.assertTrue(all(item["school_province"] != "待核验" for item in all_items))
        self.assertTrue(all(item["city"] != "待核验" for item in all_items))


if __name__ == "__main__":
    unittest.main()
