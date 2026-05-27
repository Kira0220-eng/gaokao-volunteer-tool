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

    def test_normalize_profile_requires_score_subject_and_major(self):
        with self.assertRaises(ValueError) as error:
            normalize_profile({"score": "", "subject": "", "majorPreference": ""}, [])

        self.assertIn("高考分数", str(error.exception))
        self.assertIn("选科", str(error.exception))
        self.assertIn("专业偏好", str(error.exception))

    def test_normalize_profile_estimates_rank_when_missing(self):
        profile = normalize_profile(
            {
                "score": "601",
                "rank": "",
                "subject": "物理",
                "majorPreference": "计算机",
            },
            [{"score": 600, "rank": 26000}],
        )

        self.assertEqual(profile["rank"], 26000)
        self.assertTrue(profile["rankEstimated"])


if __name__ == "__main__":
    unittest.main()
