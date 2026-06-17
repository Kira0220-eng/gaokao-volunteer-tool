import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


class FrontendStrategyUiTests(unittest.TestCase):
    def setUp(self):
        self.html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
        self.js = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")
        self.css = (ROOT / "frontend" / "styles.css").read_text(encoding="utf-8")

    def test_header_subtitle_lists_score_and_rank_as_reference_conditions(self):
        self.assertIn("按分数、位次、选科、专业和地域生成参考志愿单位", self.html)
        self.assertNotIn("按选科、专业、地域和位次生成参考志愿单位", self.html)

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
            'id="batchChips"',
            'id="resultStaleNotice"',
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
            "function downloadWishlistWorkbook",
            "function markResultsStale",
            "function persistWishlist",
        ]:
            self.assertIn(marker, self.js)

    def test_filter_changes_mark_existing_results_as_stale(self):
        for marker in [
            "markResultsStale(\"选科已变化",
            "markResultsStale(\"院校省份已变化",
            "markResultsStale(\"批次已变化",
            "markResultsStale(\"专业门类已变化",
            "markResultsStale(\"具体专业已变化",
            "markResultsStale(\"分数或位次已变化",
            "条件已变，请重新生成",
            "latestPayloadSignature",
        ]:
            self.assertIn(marker, self.js)

    def test_major_category_copy_uses_undergraduate_discipline_wording(self):
        self.assertIn("专业门类", self.html)
        self.assertIn("专业门类", self.js)
        self.assertNotIn("专业大类", self.html)
        self.assertNotIn("专业大类", self.js)

    def test_stale_results_disable_old_wishlist_actions(self):
        for marker in [
            "let resultsStale = false",
            "resultsStale = true",
            "resultsStale = false",
            "copyButton.disabled = resultsStale || !latestResult",
            "downloadWishlistButton.disabled = resultsStale || state.wishlist.length === 0",
            "if (resultsStale) {",
            "条件已变，请重新生成后再调整右侧志愿表。",
        ]:
            self.assertIn(marker, self.js)

    def test_batch_filter_and_wishlist_persistence_are_wired(self):
        for marker in [
            "const batchChips",
            "state.batches",
            "function renderBatches",
            "batchPreferences: state.batches",
            "/api/wishlist",
            "method: \"PUT\"",
            "persistWishlist();",
        ]:
            self.assertIn(marker, self.js)

    def test_major_picker_limits_initial_render_for_large_real_major_list(self):
        for marker in [
            "matchingMajors.slice(0, 120)",
            "matchingMajors.slice(0, 160)",
            "请搜索缩小范围",
        ]:
            self.assertIn(marker, self.js)

    def test_data_quality_and_sample_count_ui_are_present(self):
        for marker in [
            'id="allowPrivateStatus"',
            'id="allowCooperationStatus"',
            "function renderDataQuality",
            "function shouldShowParseCompletion",
            "function applySampleAvailability",
            "majorMappingCoveragePercent",
            "parseCompletionPercent",
            "投档线表解析",
            "latestSyncAt",
            "当前库无样本",
        ]:
            self.assertIn(marker, self.html + self.js)

    def test_result_cards_hide_official_detail_grids_from_frontend(self):
        for marker in [
            "function officialFieldsForDisplay",
            "item.officialFields",
        ]:
            self.assertIn(marker, self.js)
        self.assertNotIn("function renderOfficialFieldGrid", self.js)
        self.assertNotIn("official-fields", self.js)
        self.assertNotIn("compact-official-fields", self.js)
        self.assertNotIn("${renderOfficialFieldGrid", self.js)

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

    def test_right_side_export_stays_and_import_review_ui_is_removed(self):
        self.assertIn("导出右侧80志愿表", self.html)
        self.assertIn("right-side-80-wishlist.xlsx", self.js)
        self.assertIn("右侧当前只有", self.js)
        self.assertIn("请先填满80个再导出", self.js)
        self.assertIn("/api/wishlist/export", self.js)
        self.assertNotIn("导入名单核验", self.html)
        self.assertNotIn("下载 CSV 模板", self.html)
        self.assertNotIn("导出导入名单核验表", self.html)
        self.assertNotIn("checked-imported-wishlist.csv", self.js)
        self.assertNotIn("/api/wishlist/template", self.js)
        self.assertNotIn("/api/wishlist/annotate", self.js)

    def test_wishlist_export_removes_hidden_columns_and_uses_excel_template(self):
        self.assertIn('href="/api/recommend/export"', self.html)
        self.assertNotIn("选科要求\", \"学费\", \"备注\"", self.js)
        self.assertNotIn("\"排序说明\"", self.js)
        self.assertIn("sourceUrl", self.js)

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
        self.assertIn("window.scrollTo({ top: 0, behavior: \"smooth\" });", self.js)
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
            "showAppAlert(data.notice",
            "showAppAlert(\"导出成功",
        ]:
            self.assertIn(marker, self.js)

    def test_parse_completion_card_hides_when_no_parse_required_sources(self):
        self.assertIn("shouldShowParseCompletion(quality)", self.js)
        self.assertIn("投档线覆盖", self.html)
        self.assertIn("专业映射覆盖率", self.html)
        self.assertNotIn("解析完成度，${escapeHtml(parsedSourceCount)} / ${escapeHtml(parseRequiredSourceCount)} 个来源", self.js)
        self.assertNotIn("<span>解析完成度</span>", self.html)
        self.assertIn("grid-template-columns: repeat(3, minmax(0, 1fr));", self.css)

    def test_data_quality_panel_keeps_tuition_gap_and_hides_source_registration_card(self):
        self.assertIn("missingTuitionCount", self.js)
        self.assertIn("<span>学费缺失</span>", self.html + self.js)
        self.assertNotIn("<span>官方来源登记</span>", self.html + self.js)

    def test_fill_summary_uses_plain_shortage_wording(self):
        self.assertIn("function renderFillSummary", self.js)
        self.assertIn("本次候选说明", self.js)
        self.assertNotIn("页面每条都显示补入原因", self.js)
        self.assertNotIn("候选不足：需要", self.js)

    def test_ai_fallback_title_is_not_rendered_in_frontend(self):
        self.assertIn("function renderAdvice", self.js)
        self.assertNotIn("${escapeHtml(advice.title)}", self.js)
        self.assertNotIn('<p class="subtitle">${escapeHtml(advice.title)}</p>', self.js)


if __name__ == "__main__":
    unittest.main()
