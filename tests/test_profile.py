import unittest

from backend.profile import estimate_rank_from_score, normalize_profile


class ProfileTests(unittest.TestCase):
    def test_estimate_rank_from_score_uses_nearest_lower_score(self):
        rows = [
            {"score": 620, "rank": 15000},
            {"score": 600, "rank": 26000},
            {"score": 580, "rank": 42000},
        ]

        self.assertEqual(estimate_rank_from_score(605, rows), 26000)

    def test_normalize_profile_requires_score_and_three_subjects(self):
        with self.assertRaises(ValueError) as error:
            normalize_profile({"score": "", "subjects": ["物理"], "majorPreferences": []}, [])

        message = str(error.exception)
        self.assertIn("高考分数", message)
        self.assertIn("选科必须正好选择3门", message)

    def test_normalize_profile_accepts_zhejiang_7_choose_3(self):
        profile = normalize_profile(
            {
                "score": "655",
                "rank": "",
                "subjects": ["物理", "化学", "生物"],
                "directionType": "理工类",
                "provincePreferences": ["浙江", "上海"],
                "majorCategories": ["计算机类", "工科类"],
                "majorPreferences": ["计算机科学与技术", "软件工程"],
            },
            [{"score": 650, "rank": 7000}],
        )

        self.assertEqual(profile["subjects"], ["物理", "化学", "生物"])
        self.assertEqual(profile["rank"], 7000)
        self.assertTrue(profile["rankEstimated"])
        self.assertEqual(profile["provincePreferences"], ["浙江", "上海"])

    def test_normalize_profile_allows_unrestricted_major_filters(self):
        profile = normalize_profile(
            {
                "score": "600",
                "rank": "25000",
                "subjects": ["物理", "化学", "生物"],
                "majorCategories": [],
                "majorPreferences": [],
            },
            [],
        )

        self.assertEqual(profile["majorCategories"], [])
        self.assertEqual(profile["majorPreferences"], [])
        self.assertEqual(profile["majorPreference"], "")

    def test_normalize_profile_accepts_more_than_ten_specific_majors(self):
        majors = [f"专业{i}" for i in range(12)]

        profile = normalize_profile(
            {
                "score": "600",
                "rank": "25000",
                "subjects": ["物理", "化学", "生物"],
                "majorPreferences": majors,
            },
            [],
        )

        self.assertEqual(profile["majorPreferences"], majors)


if __name__ == "__main__":
    unittest.main()
