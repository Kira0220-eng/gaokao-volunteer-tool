import unittest

from backend.wishlist import annotate_wishlist, parse_wishlist_csv


CSV_TEXT = """院校,专业,省份
浙江大学,工科试验班,浙江
复旦大学,经济管理试验班,上海
"""


class WishlistTests(unittest.TestCase):
    def test_parse_wishlist_csv_reads_rows(self):
        rows = parse_wishlist_csv(CSV_TEXT.encode("utf-8"))

        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["university"], "浙江大学")
        self.assertEqual(rows[0]["major"], "工科试验班")

    def test_annotate_wishlist_marks_subject_eligibility_and_tier(self):
        rows = parse_wishlist_csv(CSV_TEXT.encode("utf-8"))
        annotated = annotate_wishlist(
            rows,
            {
                "rank": 7800,
                "subjects": ["物理", "化学", "生物"],
                "allowPrivate": True,
                "allowCooperation": True,
            },
        )

        self.assertEqual(annotated[0]["选科是否满足"], "满足")
        self.assertIn(annotated[0]["推荐梯度"], {"冲刺", "稳妥", "保底", "超出当前分层"})


if __name__ == "__main__":
    unittest.main()
