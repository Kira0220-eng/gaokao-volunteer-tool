import unittest

from backend.official_major_categories import OFFICIAL_MAJOR_CATEGORIES, infer_official_major_category


class OfficialMajorCategoryTests(unittest.TestCase):
    def test_only_undergraduate_twelve_categories_are_exposed(self):
        self.assertEqual(
            OFFICIAL_MAJOR_CATEGORIES,
            [
                "哲学",
                "经济学",
                "法学",
                "教育学",
                "文学",
                "历史学",
                "理学",
                "工学",
                "农学",
                "医学",
                "管理学",
                "艺术学",
            ],
        )

    def test_common_program_names_map_to_undergraduate_categories(self):
        examples = {
            "计算机科学与技术": "工学",
            "软件技术": "工学",
            "大数据与会计": "管理学",
            "临床医学": "医学",
            "英语": "文学",
            "法学": "法学",
            "学前教育": "教育学",
            "历史学": "历史学",
            "农学": "农学",
            "数字媒体艺术": "艺术学",
            "统计学": "理学",
            "金融学": "经济学",
            "哲学": "哲学",
        }

        for major, expected in examples.items():
            with self.subTest(major=major):
                category, tags = infer_official_major_category(major)

                self.assertEqual(category, expected)
                self.assertIn(expected, OFFICIAL_MAJOR_CATEGORIES)
                self.assertIn(expected, tags)

    def test_unknown_program_name_still_uses_a_real_undergraduate_category(self):
        category, tags = infer_official_major_category("未来交叉融合实验班")

        self.assertIn(category, OFFICIAL_MAJOR_CATEGORIES)
        self.assertNotEqual(category, "未分类")
        self.assertNotIn("大类", category)
        self.assertIn(category, tags)


if __name__ == "__main__":
    unittest.main()
