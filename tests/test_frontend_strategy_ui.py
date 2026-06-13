import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


class FrontendStrategyUiTests(unittest.TestCase):
    def setUp(self):
        self.html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
        self.js = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
        self.css = (ROOT / "frontend" / "styles.css").read_text(encoding="utf-8")

    def test_strategy_settings_and_drag_workspace_are_present(self):
        for marker in [
            'id="dataQualityPanel"',
            'id="dataQualityMetrics"',
            'id="strategyModeRecommended"',
            'id="strategyModeCustom"',
            'id="candidateMultiplier"',
            'id="applyCandidateMultiplierButton"',
            'id="addStrategyBandButton"',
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
            "function findWishlistInsertIndexByScore",
            "function renderWorkspace",
            "function addToWishlist",
            "function moveWishlistItem",
            "function removeWishlistItem",
            "function downloadWishlistCsv",
        ]:
            self.assertIn(marker, self.js)

    def test_data_quality_and_sample_count_ui_are_present(self):
        for marker in [
            'id="allowPrivateStatus"',
            'id="allowCooperationStatus"',
            "function renderDataQuality",
            "function applySampleAvailability",
            "majorMappingCoveragePercent",
            "parseCompletionPercent",
            "latestSyncAt",
            "当前库无样本",
        ]:
            self.assertIn(marker, self.html + self.js)

    def test_official_fields_are_shown_and_exported(self):
        for marker in [
            "function officialFieldsForDisplay",
            "院校代码",
            "专业代码",
            "计划数",
            "批次",
            "选考要求",
            "学费",
            "备注",
            "item.officialFields",
        ]:
            self.assertIn(marker, self.js)
        for header in ["院校代码", "专业代码", "计划数", "批次", "选科要求", "学费", "备注"]:
            self.assertIn(header, self.js)

    def test_wishlist_title_explains_the_80_limit_without_implying_full_count(self):
        self.assertIn("导出时保留这里的 80 个顺序", self.html)
        self.assertNotIn("最多 80 个", self.html)
        self.assertNotIn("最多80个", self.html)
        self.assertNotIn("<h3>右侧 80 志愿表</h3>", self.html)

    def test_copy_failure_exposes_manual_fallback_textarea(self):
        self.assertIn('id="copyFallback"', self.html)
        self.assertIn('id="copyFallbackText"', self.html)
        self.assertIn("function showCopyFallback", self.js)
        self.assertIn("copyFallbackText.select()", self.js)

    def test_strategy_editor_supports_editable_bands_and_candidate_multiplier(self):
        for marker in [
            "candidateMultiplier",
            "applyCandidateMultiplierButton",
            "addStrategyBandButton",
            "strategy-tier-select",
            'data-field="minGap"',
            'data-field="maxGap"',
            "remove-strategy-band",
            "formatBandLabel",
        ]:
            self.assertIn(marker, self.js + self.html)

    def test_exports_are_distinct_and_right_side_requires_eighty_rows(self):
        self.assertIn("导出右侧80志愿表", self.html)
        self.assertIn("导入名单核验", self.html)
        self.assertIn("导出导入名单核验表", self.html)
        self.assertIn("right-side-80-wishlist.csv", self.js)
        self.assertIn("checked-imported-wishlist.csv", self.js)
        self.assertIn("右侧当前只有", self.js)
        self.assertIn("请先填满80个再导出", self.js)

    def test_full_wishlist_warning_and_score_insert_helper_are_present(self):
        self.assertIn("80个志愿已满，无法添加。请先移除一个志愿。", self.js)
        self.assertIn("findWishlistInsertIndexByScore", self.js)
        self.assertIn("Number(item.min_score || 0)", self.js)

    def test_candidate_multiplier_has_plain_language_help(self):
        self.assertIn('id="candidateMultiplierHelp"', self.html)
        self.assertIn("候选数 = 正式数 × 倍率", self.html)
        self.assertIn("默认 2，表示每个正式志愿准备 2 倍候选", self.html)
        self.assertNotIn("不懂就保留", self.html + self.js)

    def test_rank_and_major_category_notes_are_plain_for_non_technical_users(self):
        self.assertIn('placeholder="建议填写官方位次，不知道可不填"', self.html)
        self.assertNotIn('<small class="field-help">不知道可不填</small>', self.html)
        self.assertNotIn("用省教育考试院的一分一段位次更准", self.html)
        self.assertNotIn("系统会按分数估算", self.html)
        self.assertIn('id="categoryCount"', self.html)
        self.assertIn("已选 0 个，不选表示不限", self.html)
        self.assertIn("categoryCount.textContent", self.js)

    def test_layout_starts_wide_then_shrinks_after_generation_and_stays_resizable(self):
        self.assertIn('class="layout layout-editing"', self.html)
        self.assertIn('id="layoutResizer"', self.html)
        self.assertIn("function setLayoutMode", self.js)
        self.assertIn('setLayoutMode("generated")', self.js)
        self.assertIn("--form-column-width", self.css)
        self.assertIn(".layout.layout-editing", self.css)
        self.assertIn(".layout.layout-generated", self.css)
        self.assertIn(".layout-resizer", self.css)

    def test_pending_review_warning_is_plain_and_modal_style(self):
        self.assertIn('id="dataReviewModal"', self.html)
        self.assertIn('class="warning-icon"', self.html)
        self.assertIn("function showDataReviewWarning", self.js)
        self.assertIn("AI 已自动整理官方投档线", self.js)
        self.assertIn("正式填报前，请你回到官方来源再核对一遍", self.js)
        for banned in ["人工复核", "人工逐条复核", "待人工校验", "待人工核验", "还没人工检查", "还没人工复核", "待核验"]:
            self.assertNotIn(banned, self.html + self.js)

    def test_direction_and_risk_controls_are_hidden_but_keep_default_values(self):
        self.assertNotIn("方向分类", self.html)
        self.assertNotIn("风险偏好", self.html)
        self.assertNotIn('<select id="directionType"', self.html)
        self.assertNotIn('<select id="riskPreference"', self.html)
        self.assertIn('<input id="directionType" name="directionType" type="hidden" value="综合类" />', self.html)
        self.assertIn('<input id="riskPreference" name="riskPreference" type="hidden" value="均衡" />', self.html)
        self.assertIn("const recommendedStrategyBandsByRisk", self.js)
        self.assertIn("function applyRecommendedStrategyFromRisk", self.js)
        self.assertIn("payload.strategy = buildStrategyPayload();", self.js)

    def test_new_strategy_band_starts_blank_and_can_infer_tier_from_score_range(self):
        self.assertIn("function inferTierFromRange", self.js)
        self.assertIn("function normalizeBlankStrategyBand", self.js)
        self.assertIn('tier: ""', self.js)
        self.assertIn('minGap: ""', self.js)
        self.assertIn('maxGap: ""', self.js)
        self.assertIn("这个分段跨了冲、稳、保区间", self.js)
        self.assertNotIn('tier: "safe",\n    minGap,\n    maxGap,\n    targetSlots: 0', self.js)

    def test_important_errors_and_blocking_messages_use_modal_alert(self):
        self.assertIn('id="appAlertModal"', self.html)
        self.assertIn("function showAppAlert", self.js)
        for marker in [
            "showAppAlert(validationMessage",
            "showAppAlert(error.message",
            "showAppAlert(message",
            "showAppAlert(\"复制失败",
            "showAppAlert(\"请先选择3门选科",
            "showAppAlert(\"请先选择CSV志愿名单",
            "showAppAlert(data.notice",
            "showAppAlert(\"导出成功",
        ]:
            self.assertIn(marker, self.js)


if __name__ == "__main__":
    unittest.main()
