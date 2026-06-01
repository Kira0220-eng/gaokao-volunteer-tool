import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


class FrontendStrategyUiTests(unittest.TestCase):
    def setUp(self):
        self.html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
        self.js = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")

    def test_strategy_settings_and_drag_workspace_are_present(self):
        for marker in [
            'id="strategyModeRecommended"',
            'id="strategyModeCustom"',
            'id="strategyBandsBody"',
            'id="strategyTotalStatus"',
            'id="candidatePool"',
            'id="wishlistBoard"',
            'id="wishlistCount"',
            'id="fillDefaultWishlistButton"',
            'id="clearWishlistButton"',
            'id="downloadWishlistButton"',
        ]:
            self.assertIn(marker, self.html)

    def test_frontend_has_wishlist_and_strategy_handlers(self):
        for marker in [
            "const defaultStrategyBands",
            "function renderStrategySettings",
            "function buildStrategyPayload",
            "function renderWorkspace",
            "function addToWishlist",
            "function moveWishlistItem",
            "function removeWishlistItem",
            "function downloadWishlistCsv",
        ]:
            self.assertIn(marker, self.js)

    def test_wishlist_title_explains_the_80_limit_without_implying_full_count(self):
        self.assertIn("最多 80 个，导出时保留这里的顺序", self.html)
        self.assertNotIn("<h3>右侧 80 志愿表</h3>", self.html)

    def test_copy_failure_exposes_manual_fallback_textarea(self):
        self.assertIn('id="copyFallback"', self.html)
        self.assertIn('id="copyFallbackText"', self.html)
        self.assertIn("function showCopyFallback", self.js)
        self.assertIn("copyFallbackText.select()", self.js)


if __name__ == "__main__":
    unittest.main()
