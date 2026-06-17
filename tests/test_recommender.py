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
                "majorCategories": ["工学"],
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
                "majorCategories": ["工学"],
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
                "majorCategories": ["工学"],
                "majorPreferences": ["计算机科学与技术"],
                "allowPrivate": True,
                "allowCooperation": True,
            },
        )

        total = sum(len(result[key]) for key in ["aspire", "stable", "safe"])
        self.assertGreater(total, 0)
        self.assertFalse(result["insufficientData"])

    def test_category_and_specific_major_filters_are_combined(self):
        rows = [
            {**DEMO_PROGRAMS[0], "university": "计算机测试大学", "major": "计算机科学与技术", "major_category": "工学", "major_tags": "计算机科学与技术,工学", "min_score": 620, "min_rank": 20000},
            {**DEMO_PROGRAMS[0], "university": "机械测试大学", "major": "机械类", "major_category": "工学", "major_tags": "机械类,工学", "min_score": 618, "min_rank": 21000},
        ]

        result = recommend_choices(
            rows,
            {
                "score": 630,
                "rank": 18000,
                "subjects": ["物理", "化学", "生物"],
                "majorCategories": ["工学"],
                "majorPreferences": ["计算机科学与技术"],
                "allowPrivate": True,
                "allowCooperation": True,
            },
        )

        strict_items = [item for item in self._all_items(result) if item["matchLevel"] == "严格匹配"]
        self.assertTrue(strict_items)
        self.assertTrue(all(item["major"] == "计算机科学与技术" for item in strict_items))

    def test_empty_specific_majors_do_not_restrict_category_filter(self):
        result = recommend_choices(
            DEMO_PROGRAMS,
            {
                "score": 600,
                "rank": 25000,
                "subjects": ["物理", "化学", "生物"],
                "majorCategories": ["文学"],
                "majorPreferences": [],
                "allowPrivate": True,
                "allowCooperation": True,
            },
        )

        all_items = self._all_items(result)
        self.assertTrue(all_items)
        strict_items = [item for item in all_items if item["matchLevel"] == "严格匹配"]
        self.assertTrue(strict_items)
        self.assertTrue(all(item["major_category"] == "文学" for item in strict_items))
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
                "majorCategories": ["工学"],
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

    def test_batch_preference_is_a_hard_constraint(self):
        rows = [
            {
                **OFFICIAL_REFERENCE_PROGRAMS[0],
                "university": "第一段大学",
                "major": "计算机科学与技术",
                "batch": "第一段",
                "min_score": 620,
                "min_rank": 20000,
            },
            {
                **OFFICIAL_REFERENCE_PROGRAMS[0],
                "university": "第二段大学",
                "major": "软件工程",
                "batch": "第二段",
                "min_score": 615,
                "min_rank": 23000,
            },
        ]

        result = recommend_choices(
            rows,
            {
                "score": 620,
                "rank": 22000,
                "subjects": ["物理", "化学", "生物"],
                "batchPreferences": ["第二段"],
                "majorCategories": [],
                "majorPreferences": [],
                "allowPrivate": True,
                "allowCooperation": True,
            },
        )

        all_items = self._all_items(result)
        self.assertTrue(all_items)
        self.assertTrue(all(item["batch"] == "第二段" for item in all_items))
        self.assertEqual(result["filterSummary"]["batchPreferences"], ["第二段"])

    def test_rank_gap_can_raise_score_band_risk_tier(self):
        result = recommend_choices(
            [
                {
                    **OFFICIAL_REFERENCE_PROGRAMS[0],
                    "university": "位次风险大学",
                    "major": "计算机科学与技术",
                    "batch": "第一段",
                    "min_score": 650,
                    "min_rank": 1000,
                }
            ],
            {
                "score": 655,
                "rank": 18000,
                "subjects": ["物理", "化学", "生物"],
                "majorCategories": [],
                "majorPreferences": [],
                "allowPrivate": True,
                "allowCooperation": True,
            },
        )

        all_items = self._all_items(result)
        self.assertTrue(all_items)
        self.assertTrue(all(item["tierKey"] == "aspire" for item in all_items))
        self.assertTrue(any("位次风险" in flag for item in all_items for flag in item["riskFlags"]))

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
        self.assertIn("当前硬条件下只找到", result["fillSummary"]["notes"][0])
        self.assertNotIn("页面每条都显示补入原因", " ".join(result["fillSummary"]["notes"]))

    def test_fill_summary_shortage_notes_describe_formal_slot_gaps_not_candidate_pool_gaps(self):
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

        notes = result["fillSummary"]["notes"]
        self.assertTrue(notes)
        self.assertTrue(any("正式志愿仍缺" in note for note in notes))
        self.assertFalse(any("候选不足：需要" in note for note in notes))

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
