import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


class DocsHandoffTests(unittest.TestCase):
    def test_readme_uses_current_import_export_names_and_plain_review_wording(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")

        for stale in [
            "不设人工个数上限",
            "人工核验",
            "待核验",
            "导出填好的志愿表",
            "filled-wishlist.csv",
            "导出导入名单核验表",
            "checked-imported-wishlist.csv",
            "Ran 54 tests",
        ]:
            self.assertNotIn(stale, readme)
        self.assertIn("右侧志愿表", readme)
