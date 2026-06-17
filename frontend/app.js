const form = document.querySelector("#profileForm");
const formMessage = document.querySelector("#formMessage");
const healthStatus = document.querySelector("#healthStatus");
const resultsEl = document.querySelector("#results");
const plannerWorkspace = document.querySelector("#plannerWorkspace");
const adviceEl = document.querySelector("#aiAdvice");
const dataNotice = document.querySelector("#dataNotice");
const rankNotice = document.querySelector("#rankNotice");
const filterSummaryEl = document.querySelector("#filterSummary");
const fillSummaryEl = document.querySelector("#fillSummary");
const disclaimerEl = document.querySelector("#disclaimer");
const copyButton = document.querySelector("#copyButton");
const downloadWishlistButton = document.querySelector("#downloadWishlistButton");
const copyStatus = document.querySelector("#copyStatus");
const copyFallback = document.querySelector("#copyFallback");
const copyFallbackText = document.querySelector("#copyFallbackText");
const syncButton = document.querySelector("#syncButton");
const importButton = document.querySelector("#importButton");
const sourceStatus = document.querySelector("#sourceStatus");
const sourceList = document.querySelector("#sourceList");
const dataQualitySummary = document.querySelector("#dataQualitySummary");
const dataQualityMetrics = document.querySelector("#dataQualityMetrics");
const subjectChips = document.querySelector("#subjectChips");
const provinceChips = document.querySelector("#provinceChips");
const batchChips = document.querySelector("#batchChips");
const categoryChips = document.querySelector("#categoryChips");
const majorChips = document.querySelector("#majorChips");
const subjectCount = document.querySelector("#subjectCount");
const categoryCount = document.querySelector("#categoryCount");
const majorCount = document.querySelector("#majorCount");
const provinceSearch = document.querySelector("#provinceSearch");
const majorSearch = document.querySelector("#majorSearch");
const strategyModeRecommended = document.querySelector("#strategyModeRecommended");
const strategyModeCustom = document.querySelector("#strategyModeCustom");
const riskPreference = document.querySelector("#riskPreference");
const candidateMultiplier = document.querySelector("#candidateMultiplier");
const applyCandidateMultiplierButton = document.querySelector("#applyCandidateMultiplierButton");
const addStrategyBandButton = document.querySelector("#addStrategyBandButton");
const strategyBandsBody = document.querySelector("#strategyBandsBody");
const strategyTotalStatus = document.querySelector("#strategyTotalStatus");
const resetStrategyButton = document.querySelector("#resetStrategyButton");
const candidatePoolEl = document.querySelector("#candidatePool");
const candidatePoolCount = document.querySelector("#candidatePoolCount");
const wishlistBoard = document.querySelector("#wishlistBoard");
const wishlistCount = document.querySelector("#wishlistCount");
const resultStaleNotice = document.querySelector("#resultStaleNotice");
const wishlistActionStatus = document.querySelector("#wishlistActionStatus");
const fillDefaultWishlistButton = document.querySelector("#fillDefaultWishlistButton");
const clearWishlistButton = document.querySelector("#clearWishlistButton");
const mainLayout = document.querySelector("#mainLayout");
const formPanel = document.querySelector(".form-panel");
const layoutResizer = document.querySelector("#layoutResizer");
const dataReviewModal = document.querySelector("#dataReviewModal");
const dataReviewModalText = document.querySelector("#dataReviewModalText");
const reviewModalSourceButton = document.querySelector("#reviewModalSourceButton");
const reviewModalCloseButtons = document.querySelectorAll("[data-review-close]");
const appAlertModal = document.querySelector("#appAlertModal");
const appAlertTitle = document.querySelector("#appAlertTitle");
const appAlertText = document.querySelector("#appAlertText");
const appAlertCloseButtons = document.querySelectorAll("[data-alert-close]");
const allowPrivateInput = document.querySelector("#allowPrivate");
const allowCooperationInput = document.querySelector("#allowCooperation");
const allowPrivateStatus = document.querySelector("#allowPrivateStatus");
const allowCooperationStatus = document.querySelector("#allowCooperationStatus");

const defaultStrategyBands = [
  { id: "aspire_15_20", tier: "aspire", label: "高15~20分", scoreBand: "+15~+20", minGap: 15, maxGap: 20, targetSlots: 5, candidateSlots: 10 },
  { id: "aspire_10_15", tier: "aspire", label: "高10~15分", scoreBand: "+10~+15", minGap: 10, maxGap: 15, targetSlots: 5, candidateSlots: 10 },
  { id: "aspire_5_10", tier: "aspire", label: "高5~10分", scoreBand: "+5~+10", minGap: 5, maxGap: 10, targetSlots: 5, candidateSlots: 10 },
  { id: "aspire_0_5", tier: "aspire", label: "高0~5分", scoreBand: "+0~+5", minGap: 0, maxGap: 5, targetSlots: 5, candidateSlots: 10 },
  { id: "stable_0_5", tier: "stable", label: "低0~5分", scoreBand: "-0~-5", minGap: -5, maxGap: 0, targetSlots: 15, candidateSlots: 30 },
  { id: "stable_5_10", tier: "stable", label: "低5~10分", scoreBand: "-5~-10", minGap: -10, maxGap: -5, targetSlots: 15, candidateSlots: 30 },
  { id: "stable_10_15", tier: "stable", label: "低10~15分", scoreBand: "-10~-15", minGap: -15, maxGap: -10, targetSlots: 10, candidateSlots: 20 },
  { id: "safe_15_20", tier: "safe", label: "低15~20分", scoreBand: "-15~-20", minGap: -20, maxGap: -15, targetSlots: 5, candidateSlots: 10 },
  { id: "safe_20_25", tier: "safe", label: "低20~25分", scoreBand: "-20~-25", minGap: -25, maxGap: -20, targetSlots: 5, candidateSlots: 10 },
  { id: "safe_25_30", tier: "safe", label: "低25~30分", scoreBand: "-25~-30", minGap: -30, maxGap: -25, targetSlots: 5, candidateSlots: 10 },
  { id: "safe_30_35", tier: "safe", label: "低30~35分", scoreBand: "-30~-35", minGap: -35, maxGap: -30, targetSlots: 5, candidateSlots: 10 },
];

const recommendedStrategyTargetTotals = {
  "均衡": { aspire: 20, stable: 40, safe: 20 },
  "稳妥": { aspire: 10, stable: 45, safe: 25 },
  "冲刺": { aspire: 30, stable: 40, safe: 10 },
};

const recommendedStrategyBandsByRisk = Object.fromEntries(
  Object.entries(recommendedStrategyTargetTotals).map(([preference, targets]) => [
    preference,
    buildRecommendedStrategyBands(targets),
  ]),
);

const tierMeta = {
  aspire: { title: "冲刺", fullTitle: "冲刺志愿", tag: "冲", className: "aspire" },
  stable: { title: "稳妥", fullTitle: "稳妥志愿", tag: "稳", className: "stable" },
  safe: { title: "保底", fullTitle: "保底志愿", tag: "保", className: "safe" },
};

const chineseTierToKey = {
  冲刺: "aspire",
  稳妥: "stable",
  保底: "safe",
};

const state = {
  subjects: [],
  provinces: [],
  batches: [],
  categories: [],
  majors: [],
  strategy: {
    mode: "recommended",
    bands: cloneBands(recommendedStrategyBandsByRisk["均衡"]),
    candidateMultiplier: 2,
  },
  candidatePool: [],
  defaultWishlist: [],
  wishlist: [],
  options: {
    subjects: [],
    provinces: [],
    batches: [],
    majorCategories: [],
    majors: [],
    majorMap: {},
  },
};

let latestResult = null;
let latestPayloadSignature = "";
let resultsStale = false;
let dataReviewWarningShown = false;
let resizePointerId = null;
let resizeStartX = 0;
let resizeStartWidth = 0;

function setLayoutMode(mode) {
  if (!mainLayout) return;
  mainLayout.classList.toggle("layout-editing", mode === "editing");
  mainLayout.classList.toggle("layout-generated", mode === "generated");
  mainLayout.style.removeProperty("--form-column-width");
}

function clampFormColumnWidth(width) {
  if (!mainLayout) return width;
  const layoutWidth = mainLayout.getBoundingClientRect().width;
  const maxWidth = Math.max(360, layoutWidth - 420);
  return Math.min(Math.max(320, width), maxWidth);
}

function currentFormColumnWidth() {
  return formPanel?.getBoundingClientRect().width || 430;
}

function setManualFormColumnWidth(width) {
  if (!mainLayout) return;
  mainLayout.style.setProperty("--form-column-width", `${clampFormColumnWidth(width)}px`);
}

function hideDataReviewWarning() {
  dataReviewModal?.classList.add("hidden");
}

function hideAppAlert() {
  appAlertModal?.classList.add("hidden");
}

function showAppAlert(message, title = "请先处理这个问题") {
  if (!appAlertModal) return;
  appAlertTitle.textContent = title;
  appAlertText.textContent = message;
  appAlertModal.classList.remove("hidden");
}

function showDataReviewWarning(officialCount, pendingCount, force = false) {
  const pending = Number(pendingCount || 0);
  if (!dataReviewModal || pending <= 0) return;
  if (dataReviewWarningShown && !force) return;
  const official = Number(officialCount || 0);
  dataReviewModalText.textContent = `AI 已自动整理官方投档线 ${official} 条，可以先用于筛选、排序和参考。正式填报前，请你回到官方来源再核对一遍。`;
  dataReviewModal.classList.remove("hidden");
  dataReviewWarningShown = true;
}

function cloneBands(bands) {
  return bands.map((band) => ({ ...band }));
}

function distributeSlots(total, count) {
  if (!count) return [];
  const base = Math.floor(total / count);
  const remainder = total % count;
  return Array.from({ length: count }, (_, index) => base + (index < remainder ? 1 : 0));
}

function buildRecommendedStrategyBands(targets) {
  const distributions = {};
  Object.keys(targets).forEach((tier) => {
    const tierCount = defaultStrategyBands.filter((band) => band.tier === tier).length;
    distributions[tier] = distributeSlots(targets[tier], tierCount);
  });
  const seen = { aspire: 0, stable: 0, safe: 0 };
  return defaultStrategyBands.map((band) => {
    const tierIndex = seen[band.tier] || 0;
    const targetSlots = distributions[band.tier][tierIndex] || 0;
    seen[band.tier] = tierIndex + 1;
    return {
      ...band,
      targetSlots,
      candidateSlots: targetSlots * 2,
    };
  });
}

function recommendedBandsForCurrentRisk() {
  return recommendedStrategyBandsByRisk[riskPreference?.value] || recommendedStrategyBandsByRisk["均衡"];
}

function applyRecommendedStrategyFromRisk() {
  if (state.strategy.mode !== "recommended") return;
  state.strategy.candidateMultiplier = 2;
  state.strategy.bands = cloneBands(recommendedBandsForCurrentRisk());
  renderStrategySettings();
}

function hasGapValue(value) {
  return String(value ?? "").trim() !== "";
}

function normalizeBlankStrategyBand(band = {}) {
  return {
    id: band.id || `custom_${Date.now()}`,
    tier: "",
    minGap: "",
    maxGap: "",
    label: "",
    scoreBand: "",
    targetSlots: 0,
    candidateSlots: 0,
  };
}

function isBlankStrategyBand(band) {
  return (
    !band.tier &&
    !hasGapValue(band.minGap) &&
    !hasGapValue(band.maxGap) &&
    Number(band.targetSlots || 0) === 0 &&
    Number(band.candidateSlots || 0) === 0
  );
}

function inferTierFromRange(minGapValue, maxGapValue) {
  if (!hasGapValue(minGapValue) || !hasGapValue(maxGapValue)) return "";
  const minGap = Number(minGapValue);
  const maxGap = Number(maxGapValue);
  if (Number.isNaN(minGap) || Number.isNaN(maxGap) || minGap > maxGap) return "";
  if (minGap >= 0 && maxGap > 0) return "aspire";
  if (minGap >= -20 && maxGap <= 0) return "stable";
  if (maxGap < -20) return "safe";
  return "cross";
}

function shouldWarnCrossRange(band) {
  return inferTierFromRange(band.minGap, band.maxGap) === "cross";
}

function formatGap(value) {
  if (!hasGapValue(value)) return "";
  const number = Number(value || 0);
  if (number > 0) return `+${number}`;
  return String(number);
}

function formatScoreBand(minGap, maxGap) {
  if (!hasGapValue(minGap) || !hasGapValue(maxGap)) return "待填写";
  const min = Number(minGap);
  const max = Number(maxGap);
  if (min >= 0 && max >= 0) return `+${min}~+${max}`;
  if (min < 0 && max <= 0) return `-${Math.abs(max)}~-${Math.abs(min)}`;
  return `${formatGap(min)}~${formatGap(max)}`;
}

function formatBandLabel(band) {
  if (!hasGapValue(band.minGap) || !hasGapValue(band.maxGap)) return "待填写";
  const min = Number(band.minGap);
  const max = Number(band.maxGap);
  if (min >= 0 && max >= 0) return `高${min}~${max}分`;
  if (min <= 0 && max <= 0) return `低${Math.abs(max)}~${Math.abs(min)}分`;
  return `${formatGap(min)}~${formatGap(max)}分`;
}

function normalizeStrategyBand(band, index) {
  if (isBlankStrategyBand(band)) return normalizeBlankStrategyBand(band);
  const minGap = hasGapValue(band.minGap) ? Number(band.minGap) : "";
  const maxGap = hasGapValue(band.maxGap) ? Number(band.maxGap) : "";
  const inferredTier = inferTierFromRange(minGap, maxGap);
  const tier = tierMeta[band.tier] ? band.tier : tierMeta[inferredTier] ? inferredTier : "";
  return {
    ...band,
    id: band.id || `custom_${index + 1}`,
    tier,
    minGap,
    maxGap,
    label: formatBandLabel({ minGap, maxGap }),
    scoreBand: formatScoreBand(minGap, maxGap),
    targetSlots: Math.max(0, Number(band.targetSlots || 0)),
    candidateSlots: Math.max(0, Number(band.candidateSlots || 0)),
  };
}

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function displayRequiredSubjects(value) {
  const text = String(value || "").trim();
  if (!text) return "不限";
  if (text === ["待", "核验"].join("")) return "请以官方来源为准";
  return text;
}

function officialFieldsForDisplay(item) {
  const fields = item.officialFields || {};
  return {
    schoolCode: fields.schoolCode || item.school_code || "当前库暂无",
    majorCode: fields.majorCode || item.major_code || "当前库暂无",
    batch: fields.batch || item.batch || "当前库暂无",
    planCount: fields.planCount || item.plan_count || "当前库暂无",
    requiredSubjects: displayRequiredSubjects(fields.requiredSubjects || item.required_subjects),
    tuition: fields.tuition || item.tuition || "当前库暂无",
    programNote: fields.programNote || item.program_note || "当前库暂无，正式填报前请回到高校招生章程核对。",
    sourceUrl: fields.sourceUrl || item.sourceEvidence?.url || item.source_url || "",
    sourceTitle: fields.sourceTitle || item.sourceEvidence?.title || item.source_title || "官方公开来源",
  };
}

function tierKeyForItem(item) {
  if (tierMeta[item.tier]) return item.tier;
  if (tierMeta[item.tierKey]) return item.tierKey;
  return chineseTierToKey[item.tier] || "stable";
}

function candidateKey(item) {
  return [item.university, item.major, item.year].join("||");
}

function isInWishlist(item) {
  const key = candidateKey(item);
  return state.wishlist.some((row) => candidateKey(row) === key);
}

function findWishlistInsertIndexByScore(item) {
  const score = Number(item.min_score || 0);
  let insertIndex = 0;
  state.wishlist.forEach((row, index) => {
    if (Number(row.min_score || 0) >= score) {
      insertIndex = index + 1;
    }
  });
  return insertIndex;
}

function updateWishlistRanks() {
  state.wishlist.forEach((item, index) => {
    item.fillRank = index + 1;
  });
}

function toggleValue(list, value, limit) {
  const index = list.indexOf(value);
  if (index >= 0) {
    list.splice(index, 1);
    return true;
  }
  if (limit && list.length >= limit) {
    return false;
  }
  list.push(value);
  return true;
}

function currentPayloadSignature() {
  const data = new FormData(form);
  return JSON.stringify({
    score: String(data.get("score") || "").trim(),
    rank: String(data.get("rank") || "").trim(),
    subjects: [...state.subjects].sort(),
    provinces: [...state.provinces].sort(),
    batches: [...state.batches].sort(),
    categories: [...state.categories].sort(),
    majors: [...state.majors].sort(),
    allowPrivate: data.get("allowPrivate") === "on",
    allowCooperation: data.get("allowCooperation") === "on",
    riskPreference: data.get("riskPreference"),
    strategy: state.strategy.bands.map((band) => ({
      id: band.id,
      tier: band.tier,
      minGap: band.minGap,
      maxGap: band.maxGap,
      targetSlots: band.targetSlots,
      candidateSlots: band.candidateSlots,
    })),
  });
}

function markResultsStale(reason) {
  if (!latestResult) return;
  resultsStale = true;
  const message = `${reason}，条件已变，请重新生成。旧结果已标记为过期，不能继续当作当前条件结果使用。`;
  resultStaleNotice.textContent = message;
  resultStaleNotice.classList.remove("hidden");
  formMessage.textContent = message;
  copyButton.disabled = true;
  downloadWishlistButton.disabled = true;
  wishlistActionStatus.textContent = "条件已变，请重新生成后再调整右侧志愿表。";
}

function markResultsFresh(payloadSignature) {
  latestPayloadSignature = payloadSignature;
  resultsStale = false;
  resultStaleNotice.textContent = "";
  resultStaleNotice.classList.add("hidden");
}

function renderChip(container, value, selected, onClick) {
  const button = document.createElement("button");
  button.type = "button";
  button.className = `chip${selected ? " selected" : ""}`;
  button.textContent = value;
  button.addEventListener("click", onClick);
  container.appendChild(button);
}

function renderSubjects() {
  subjectChips.innerHTML = "";
  state.options.subjects.forEach((subject) => {
    renderChip(subjectChips, subject, state.subjects.includes(subject), () => {
      const ok = toggleValue(state.subjects, subject, 3);
      if (!ok) {
        const message = "选科必须正好选择 3 门。";
        formMessage.textContent = message;
        showAppAlert(message);
      }
      markResultsStale("选科已变化");
      renderSubjects();
    });
  });
  subjectCount.textContent = `已选 ${state.subjects.length}/3`;
}

function renderProvinces() {
  const needle = provinceSearch.value.trim();
  provinceChips.innerHTML = "";
  state.options.provinces
    .filter((province) => !needle || province.includes(needle))
    .forEach((province) => {
      renderChip(provinceChips, province, state.provinces.includes(province), () => {
        toggleValue(state.provinces, province);
        markResultsStale("院校省份已变化");
        renderProvinces();
      });
    });
}

function renderBatches() {
  batchChips.innerHTML = "";
  const batches = state.options.batches?.length ? state.options.batches : ["第一段", "第二段"];
  batches.forEach((batch) => {
    renderChip(batchChips, batch, state.batches.includes(batch), () => {
      toggleValue(state.batches, batch);
      markResultsStale("批次已变化");
      renderBatches();
    });
  });
}

function renderCategories() {
  categoryChips.innerHTML = "";
  state.options.majorCategories.forEach((category) => {
      renderChip(categoryChips, category, state.categories.includes(category), () => {
        toggleValue(state.categories, category);
        markResultsStale("专业门类已变化");
        renderCategories();
        renderMajors();
      });
  });
  categoryCount.textContent = `已选 ${state.categories.length} 个，不选表示不限`;
}

function selectedMajorOptions() {
  const allMajors = state.options.majors || [];
  if (!state.categories.length) return allMajors;
  const fromCategories = state.categories.flatMap((category) => state.options.majorMap[category] || []);
  return [...new Set([...fromCategories, ...state.majors])].filter((major) => allMajors.includes(major));
}

function renderMajors() {
  const needle = majorSearch.value.trim();
  majorChips.innerHTML = "";
  const matchingMajors = selectedMajorOptions()
    .filter((major) => !needle || major.includes(needle));
  const visibleMajors = needle ? matchingMajors.slice(0, 160) : matchingMajors.slice(0, 120);
  visibleMajors
    .forEach((major) => {
      renderChip(majorChips, major, state.majors.includes(major), () => {
        toggleValue(state.majors, major);
        markResultsStale("具体专业已变化");
        renderMajors();
      });
    });
  const suffix = matchingMajors.length > visibleMajors.length ? `，当前显示 ${visibleMajors.length}/${matchingMajors.length} 个，请搜索缩小范围` : "";
  majorCount.textContent = `已选 ${state.majors.length} 个，不选表示不限${suffix}`;
}

function updateStrategyTotals() {
  const targetTotal = state.strategy.bands.reduce((sum, band) => sum + Number(band.targetSlots || 0), 0);
  const candidateTotal = state.strategy.bands.reduce((sum, band) => sum + Number(band.candidateSlots || 0), 0);
  strategyTotalStatus.textContent = `正式 ${targetTotal} / 候选 ${candidateTotal}`;
  strategyTotalStatus.classList.toggle("invalid", targetTotal !== 80);
}

function tierOptions(selectedTier) {
  const options = ['<option value="">自动判断</option>'];
  options.push(...Object.entries(tierMeta)
    .map(([key, meta]) => `<option value="${key}" ${key === selectedTier ? "selected" : ""}>${meta.title}</option>`)
  );
  return options.join("");
}

function renderStrategySettings() {
  const customMode = state.strategy.mode === "custom";
  strategyModeRecommended.checked = !customMode;
  strategyModeCustom.checked = customMode;
  candidateMultiplier.value = state.strategy.candidateMultiplier;
  candidateMultiplier.disabled = !customMode;
  applyCandidateMultiplierButton.disabled = !customMode;
  addStrategyBandButton.disabled = !customMode;
  state.strategy.bands = state.strategy.bands.map((band, index) => normalizeStrategyBand(band, index));
  strategyBandsBody.innerHTML = state.strategy.bands
    .map((band, index) => {
      const meta = tierMeta[band.tier] || { title: "待填写", tag: "-", className: "neutral" };
      return `
        <tr>
          <td>
            <select class="strategy-tier-select" data-index="${index}" data-field="tier" ${customMode ? "" : "disabled"}>
              ${tierOptions(band.tier)}
            </select>
          </td>
          <td>
            <input class="strategy-number" data-index="${index}" data-field="minGap" type="number" min="-80" max="80" value="${escapeHtml(band.minGap)}" ${customMode ? "" : "disabled"} />
          </td>
          <td>
            <input class="strategy-number" data-index="${index}" data-field="maxGap" type="number" min="-80" max="80" value="${escapeHtml(band.maxGap)}" ${customMode ? "" : "disabled"} />
          </td>
          <td><span class="tag ${meta.className}">${meta.tag}</span>${escapeHtml(formatBandLabel(band))}<small>${escapeHtml(formatScoreBand(band.minGap, band.maxGap))}</small></td>
          <td>
            <input class="strategy-number" data-index="${index}" data-field="targetSlots" type="number" min="0" max="80" value="${escapeHtml(band.targetSlots)}" ${customMode ? "" : "disabled"} />
          </td>
          <td>
            <input class="strategy-number" data-index="${index}" data-field="candidateSlots" type="number" min="0" max="500" value="${escapeHtml(band.candidateSlots)}" ${customMode ? "" : "disabled"} />
          </td>
          <td>
            <button class="secondary compact-action remove-strategy-band" type="button" data-index="${index}" ${customMode && state.strategy.bands.length > 1 ? "" : "disabled"}>删除</button>
          </td>
        </tr>
      `;
    })
    .join("");
  strategyBandsBody.querySelectorAll(".strategy-number").forEach((input) => {
    input.addEventListener("input", () => {
      const index = Number(input.dataset.index);
      const field = input.dataset.field;
      const rawValue = input.value.trim();
      if (["targetSlots", "candidateSlots"].includes(field)) {
        state.strategy.bands[index][field] = Math.max(0, Number(rawValue || 0));
      } else {
        state.strategy.bands[index][field] = rawValue === "" ? "" : Number(rawValue);
      }
      updateStrategyTotals();
    });
    input.addEventListener("change", () => {
      const index = Number(input.dataset.index);
      state.strategy.bands[index] = normalizeStrategyBand(state.strategy.bands[index], index);
      if (shouldWarnCrossRange(state.strategy.bands[index])) {
        showAppAlert("这个分段跨了冲、稳、保区间，请拆成两段后再填写。比如 -10 到 +5，可以拆成 -10 到 0 和 1 到 +5。");
      }
      renderStrategySettings();
    });
  });
  strategyBandsBody.querySelectorAll(".strategy-tier-select").forEach((select) => {
    select.addEventListener("change", () => {
      state.strategy.bands[Number(select.dataset.index)].tier = select.value;
      renderStrategySettings();
    });
  });
  strategyBandsBody.querySelectorAll(".remove-strategy-band").forEach((button) => {
    button.addEventListener("click", () => {
      state.strategy.bands.splice(Number(button.dataset.index), 1);
      renderStrategySettings();
    });
  });
  updateStrategyTotals();
}

function strategyRangesOverlap(first, second) {
  return Number(first.minGap) < Number(second.maxGap) && Number(second.minGap) < Number(first.maxGap);
}

function validateStrategyBands(bands) {
  bands.forEach((band) => {
    if (!tierMeta[band.tier]) {
      throw new Error("这个分段跨了冲、稳、保区间，请拆成两段后再生成。");
    }
    if (Number(band.minGap) > Number(band.maxGap)) {
      throw new Error("自定义策略的最低分差不能大于最高分差。");
    }
    if (Number(band.targetSlots) < 0 || Number(band.candidateSlots) < 0) {
      throw new Error("自定义策略的数量不能小于0。");
    }
  });
  const sorted = [...bands].sort((a, b) => Number(a.minGap) - Number(b.minGap) || Number(a.maxGap) - Number(b.maxGap));
  for (let index = 1; index < sorted.length; index += 1) {
    if (strategyRangesOverlap(sorted[index - 1], sorted[index])) {
      throw new Error("自定义策略的分数段不能重叠。");
    }
  }
}

function buildStrategyPayload() {
  const filledBands = state.strategy.bands
    .filter((band) => !isBlankStrategyBand(band))
    .map((band, index) => normalizeStrategyBand(band, index));
  const targetTotal = filledBands.reduce((sum, band) => sum + Number(band.targetSlots || 0), 0);
  if (targetTotal !== 80) {
    throw new Error("自定义策略的正式志愿总数必须等于 80。");
  }
  validateStrategyBands(filledBands);
  return {
    mode: state.strategy.mode,
    bands: filledBands.map((band) => ({
      id: band.id,
      tier: band.tier,
      label: formatBandLabel(band),
      scoreBand: formatScoreBand(band.minGap, band.maxGap),
      minGap: Number(band.minGap),
      maxGap: Number(band.maxGap),
      targetSlots: Number(band.targetSlots || 0),
      candidateSlots: Number(band.candidateSlots || 0),
    })),
  };
}

function formToPayload() {
  const data = new FormData(form);
  const payload = {
    score: String(data.get("score") || "").trim(),
    rank: String(data.get("rank") || "").trim(),
    subjects: state.subjects,
    directionType: data.get("directionType"),
    provincePreferences: state.provinces,
    batchPreferences: state.batches,
    majorCategories: state.categories,
    majorPreferences: state.majors,
    riskPreference: data.get("riskPreference"),
    allowPrivate: data.get("allowPrivate") === "on",
    allowCooperation: data.get("allowCooperation") === "on",
  };
  payload.strategy = buildStrategyPayload();
  return payload;
}

function validateBeforeSubmit(payload) {
  const missing = [];
  if (!payload.score) missing.push("高考分数未填写");
  if (payload.subjects.length !== 3) missing.push(`选科未选满 3 门，当前已选 ${payload.subjects.length} 门`);
  if (!missing.length) return "";
  return `请先补充：${missing.join("；")}。`;
}

function renderFilterSummary(summary, recommendations) {
  const candidateCount = (recommendations.candidatePool || []).length;
  filterSummaryEl.classList.remove("hidden");
  filterSummaryEl.innerHTML = `
    <strong>筛选条件：</strong>
    选科 ${escapeHtml((summary.subjects || []).join("、")) || "未选"}；
    省份 ${escapeHtml((summary.provincePreferences || []).join("、") || "全国不限")}；
    批次 ${escapeHtml((summary.batchPreferences || []).join("、") || "不限")}；
    门类 ${escapeHtml((summary.majorCategories || []).join("、") || "不限")}；
    专业 ${escapeHtml((summary.majorPreferences || []).join("、") || "不限")}
    <br />
    <strong>已生成：</strong>${escapeHtml(recommendations.totalUnits || 0)} / ${escapeHtml(recommendations.targetUnits || 80)} 个右侧默认志愿；
    左侧候选池 ${escapeHtml(candidateCount)} 个。
  `;
}

function renderSourceLink(item) {
  const evidence = item.sourceEvidence || {};
  const url = evidence.url || item.source_url || "";
  if (!url) return '<span class="source-missing">暂无来源</span>';
  return `
    <a class="source-link" href="${escapeHtml(url)}" target="_blank" rel="noreferrer">查看官方来源</a>
    <small>${escapeHtml(evidence.title || item.source_title || "官方来源")}</small>
  `;
}

function formatPercent(value) {
  const number = Number(value || 0);
  return `${Math.max(0, Math.min(100, Math.round(number)))}%`;
}

function formatSyncTime(value) {
  const text = String(value || "").trim();
  if (!text) return "未记录，点击刷新后记录";
  const date = new Date(text);
  if (Number.isNaN(date.getTime())) return text;
  return date.toLocaleString("zh-CN", {
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
  });
}

function shouldShowParseCompletion(quality = {}) {
  return Boolean(quality.showParseCompletion) && Number(quality.parseDisplaySourceCount || 0) > 0;
}

function renderDataQuality(quality = {}) {
  if (!dataQualityMetrics) return;
  const officialCount = Number(quality.officialExamProgramCount || 0);
  const parsedTargetSourceCount = Number(quality.parsedParseTargetSourceCount ?? quality.parsedDisplaySourceCount ?? 0);
  const parseTargetSourceCount = Number(quality.parseTargetSourceCount ?? quality.parseDisplaySourceCount ?? 0);
  const metrics = [
    `<div><strong>浙江2025一段/二段 ${escapeHtml(officialCount)} 条</strong><span>投档线覆盖</span></div>`,
    `<div><strong>${escapeHtml(formatPercent(quality.majorMappingCoveragePercent))}</strong><span>专业映射覆盖率，未分类 ${escapeHtml(quality.uncategorizedProgramCount || 0)} 条</span></div>`,
    `<div><strong>${escapeHtml(quality.pendingSubjectRequirementCount || 0)} 条</strong><span>选科要求需复核</span></div>`,
    `<div><strong>${escapeHtml(quality.missingTuitionCount || 0)} 条</strong><span>学费缺失</span></div>`,
  ];
  if (shouldShowParseCompletion(quality)) {
    metrics.push(
      `<div><strong>${escapeHtml(formatPercent(quality.parseCompletionPercent))}</strong><span>投档线表解析，${escapeHtml(parsedTargetSourceCount)} / ${escapeHtml(parseTargetSourceCount)} 个</span></div>`,
    );
  }
  metrics.push(`<div><strong>${escapeHtml(formatSyncTime(quality.latestSyncAt))}</strong><span>最近同步时间</span></div>`);
  const warnings = quality.fieldCompletenessWarnings || [];
  dataQualitySummary.textContent = warnings.length ? `官方投档线 ${officialCount} 条，仍有字段缺失` : `官方投档线 ${officialCount} 条`;
  dataQualityMetrics.innerHTML = metrics.join("");
}

function applySampleAvailability(quality = {}) {
  const privateCount = Number(quality.privateProgramCount || 0);
  const cooperationCount = Number(quality.cooperationProgramCount || 0);
  if (allowPrivateStatus && allowPrivateInput) {
    if (privateCount <= 0) {
      allowPrivateInput.checked = false;
      allowPrivateInput.disabled = true;
      allowPrivateInput.closest(".check")?.classList.add("disabled-check");
      allowPrivateStatus.textContent = "当前库无样本";
    } else {
      allowPrivateInput.disabled = false;
      allowPrivateInput.closest(".check")?.classList.remove("disabled-check");
      allowPrivateStatus.textContent = `当前库 ${privateCount} 条`;
    }
  }
  if (allowCooperationStatus && allowCooperationInput) {
    if (cooperationCount <= 0) {
      allowCooperationInput.checked = false;
      allowCooperationInput.disabled = true;
      allowCooperationInput.closest(".check")?.classList.add("disabled-check");
      allowCooperationStatus.textContent = "当前库无样本";
    } else {
      allowCooperationInput.disabled = false;
      allowCooperationInput.closest(".check")?.classList.remove("disabled-check");
      allowCooperationStatus.textContent = `当前库 ${cooperationCount} 条`;
    }
  }
}

function renderFillSummary(summary) {
  if (!summary || !summary.notes || !summary.notes.length) return "";
  return `
    <section class="tier-section expansion-box">
      <div class="tier-title"><span class="tag neutral">补</span><h3>本次候选说明</h3></div>
      <ul class="reason-list">
        ${summary.notes.map((note) => `<li>${escapeHtml(note)}</li>`).join("")}
      </ul>
    </section>
  `;
}

function renderAdvice(advice) {
  if (!advice || !advice.sections) {
    adviceEl.innerHTML = '<p class="advice-empty">暂无解释。</p>';
    return;
  }
  adviceEl.innerHTML = `
    ${advice.sections
      .map(
        (section) => `
          <article class="advice-card">
            <h3>${escapeHtml(section.heading)}</h3>
            <p>${escapeHtml(section.content)}</p>
          </article>
        `,
      )
      .join("")}
  `;
}

function renderCandidatePool() {
  candidatePoolCount.textContent = `${state.candidatePool.length} 个`;
  if (!state.candidatePool.length) {
    candidatePoolEl.innerHTML = '<p class="results-empty">当前条件下没有候选。</p>';
    return;
  }

  const html = ["aspire", "stable", "safe"]
    .map((tier) => {
      const tierItems = state.candidatePool.filter((item) => tierKeyForItem(item) === tier);
      if (!tierItems.length) return "";
      const bandIds = [...new Set(tierItems.map((item) => item.bandId || item.scoreBand))];
      const bandGroups = bandIds
        .map((bandId) => {
          const bandItems = tierItems.filter((item) => (item.bandId || item.scoreBand) === bandId);
          const label = bandItems[0]?.bandLabel || bandItems[0]?.scoreBand || "未分段";
          return `
            <section class="candidate-band">
              <div class="band-title">${escapeHtml(label)}<span>${bandItems.length} 个</span></div>
              ${bandItems.map((item) => renderCandidateCard(item)).join("")}
            </section>
          `;
        })
        .join("");
      return `
        <section class="candidate-tier">
          <div class="tier-title compact-tier"><span class="tag ${tierMeta[tier].className}">${tierMeta[tier].tag}</span><h3>${tierMeta[tier].fullTitle}</h3></div>
          ${bandGroups}
        </section>
      `;
    })
    .join("");

  candidatePoolEl.innerHTML = html;
  candidatePoolEl.querySelectorAll(".candidate-card").forEach((card) => {
    card.addEventListener("dragstart", (event) => {
      event.dataTransfer.setData("candidate-key", card.dataset.key);
    });
  });
  candidatePoolEl.querySelectorAll(".add-candidate").forEach((button) => {
    button.addEventListener("click", () => {
      const item = state.candidatePool.find((row) => candidateKey(row) === button.dataset.key);
      if (item) addToWishlist(item);
    });
  });
}

function renderCandidateCard(item) {
  const key = candidateKey(item);
  const tier = tierKeyForItem(item);
  const selected = isInWishlist(item);
  return `
    <article class="candidate-card${selected ? " selected" : ""}" draggable="true" data-key="${escapeHtml(key)}">
      <div class="candidate-main">
        <span class="tag ${tierMeta[tier].className}">${tierMeta[tier].tag}</span>
        <strong>${escapeHtml(item.university)}</strong>
      </div>
      <div class="candidate-major">${escapeHtml(item.major)}<span>${escapeHtml(item.major_category || "")}</span></div>
      <div class="candidate-metrics">
        <span>${escapeHtml(item.min_score)} 分</span>
        <span>${escapeHtml(item.scoreBand || "")}</span>
        <span>差 ${escapeHtml(item.scoreGap ?? "")}</span>
      </div>
      <p>${escapeHtml(item.sortReason || item.expansionReason || "")}</p>
      <button class="secondary compact-action add-candidate" type="button" data-key="${escapeHtml(key)}" ${selected ? "disabled" : ""}>${selected ? "已在右侧" : "加入右侧"}</button>
    </article>
  `;
}

function renderWishlist() {
  updateWishlistRanks();
  wishlistCount.textContent = `${state.wishlist.length} / 80`;
  wishlistCount.classList.toggle("invalid", state.wishlist.length !== 80);
  copyButton.disabled = resultsStale || !latestResult;
  downloadWishlistButton.disabled = resultsStale || state.wishlist.length === 0;

  if (!state.wishlist.length) {
    wishlistBoard.innerHTML = '<p class="results-empty drop-empty">把左侧候选拖到这里，或点击“填入推荐80表”。</p>';
    renderCandidatePool();
    return;
  }

  wishlistBoard.innerHTML = state.wishlist
    .map((item, index) => {
      const tier = tierKeyForItem(item);
      return `
        <article class="wishlist-row" draggable="true" data-index="${index}">
          <div class="wishlist-rank">${index + 1}</div>
          <div class="wishlist-detail">
            <div><span class="tag ${tierMeta[tier].className}">${tierMeta[tier].tag}</span><strong>${escapeHtml(item.university)}</strong></div>
            <p>${escapeHtml(item.major)} · ${escapeHtml(item.min_score)}分 · ${escapeHtml(item.scoreBand || "")}</p>
            <small>${escapeHtml(item.sortReason || item.expansionReason || "")}</small>
          </div>
          <div class="wishlist-tools">
            <button class="icon-action move-wishlist" type="button" data-direction="-1" data-index="${index}" title="上移">↑</button>
            <button class="icon-action move-wishlist" type="button" data-direction="1" data-index="${index}" title="下移">↓</button>
            <button class="icon-action remove-wishlist" type="button" data-index="${index}" title="移除">×</button>
          </div>
        </article>
      `;
    })
    .join("");

  wishlistBoard.querySelectorAll(".wishlist-row").forEach((row) => {
    row.addEventListener("dragstart", (event) => {
      event.dataTransfer.setData("wishlist-index", row.dataset.index);
    });
    row.addEventListener("dragover", (event) => {
      event.preventDefault();
      row.classList.add("drop-target");
    });
    row.addEventListener("dragleave", () => {
      row.classList.remove("drop-target");
    });
    row.addEventListener("drop", (event) => {
      event.preventDefault();
      event.stopPropagation();
      row.classList.remove("drop-target");
      const sourceIndex = event.dataTransfer.getData("wishlist-index");
      const candidate = event.dataTransfer.getData("candidate-key");
      const targetIndex = Number(row.dataset.index);
      if (sourceIndex !== "") moveWishlistItem(Number(sourceIndex), targetIndex);
      if (candidate) {
        const item = state.candidatePool.find((rowItem) => candidateKey(rowItem) === candidate);
        if (item) addToWishlist(item);
      }
    });
  });

  wishlistBoard.querySelectorAll(".move-wishlist").forEach((button) => {
    button.addEventListener("click", () => {
      moveWishlistItem(Number(button.dataset.index), Number(button.dataset.index) + Number(button.dataset.direction));
    });
  });
  wishlistBoard.querySelectorAll(".remove-wishlist").forEach((button) => {
    button.addEventListener("click", () => removeWishlistItem(Number(button.dataset.index)));
  });
  renderCandidatePool();
}

function setWishlist(items) {
  const used = new Set();
  state.wishlist = [];
  items.forEach((item) => {
    const key = candidateKey(item);
    if (!used.has(key) && state.wishlist.length < 80) {
      state.wishlist.push({ ...item });
      used.add(key);
    }
  });
  updateWishlistRanks();
}

async function persistWishlist() {
  try {
    const response = await fetch("/api/wishlist", {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ rows: buildWishlistExportRows() }),
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data.error || "保存失败");
    wishlistActionStatus.textContent = `右侧志愿表已保存，共 ${data.count} 个。`;
  } catch (error) {
    const message = error.message || "保存失败";
    wishlistActionStatus.textContent = `右侧志愿表未保存：${message}`;
    showAppAlert(wishlistActionStatus.textContent);
  }
}

function addToWishlist(item) {
  if (resultsStale) {
    const message = "条件已变，请重新生成后再调整右侧志愿表。";
    wishlistActionStatus.textContent = message;
    showAppAlert(message);
    return;
  }
  if (state.wishlist.length >= 80) {
    const message = "80个志愿已满，无法添加。请先移除一个志愿。";
    wishlistActionStatus.textContent = message;
    showAppAlert(message);
    return;
  }
  if (isInWishlist(item)) {
    const message = "这个志愿已经在右侧表单里了。";
    wishlistActionStatus.textContent = message;
    showAppAlert(message);
    return;
  }
  const copy = { ...item };
  state.wishlist.splice(findWishlistInsertIndexByScore(copy), 0, copy);
  wishlistActionStatus.textContent = "已按分数插入右侧志愿表。";
  renderWishlist();
  persistWishlist();
}

function moveWishlistItem(fromIndex, toIndex) {
  if (resultsStale) {
    const message = "条件已变，请重新生成后再调整右侧志愿表。";
    wishlistActionStatus.textContent = message;
    showAppAlert(message);
    return;
  }
  if (fromIndex === toIndex || fromIndex < 0 || fromIndex >= state.wishlist.length) return;
  const boundedTarget = Math.max(0, Math.min(toIndex, state.wishlist.length - 1));
  const [item] = state.wishlist.splice(fromIndex, 1);
  state.wishlist.splice(boundedTarget, 0, item);
  wishlistActionStatus.textContent = "右侧顺序已调整。";
  renderWishlist();
  persistWishlist();
}

function removeWishlistItem(index) {
  if (resultsStale) {
    const message = "条件已变，请重新生成后再调整右侧志愿表。";
    wishlistActionStatus.textContent = message;
    showAppAlert(message);
    return;
  }
  if (index < 0 || index >= state.wishlist.length) return;
  state.wishlist.splice(index, 1);
  wishlistActionStatus.textContent = "已从右侧移除。";
  renderWishlist();
  persistWishlist();
}

function renderWorkspace(recommendations) {
  state.candidatePool = recommendations.candidatePool || [];
  state.defaultWishlist = recommendations.defaultWishlist || [
    ...(recommendations.aspire || []),
    ...(recommendations.stable || []),
    ...(recommendations.safe || []),
  ];
  setWishlist(state.defaultWishlist);
  resultsEl.className = "hidden";
  plannerWorkspace.classList.remove("hidden");
  fillSummaryEl.innerHTML = renderFillSummary(recommendations.fillSummary);
  wishlistActionStatus.textContent = recommendations.message || "已生成候选池和右侧志愿表。";
  renderCandidatePool();
  renderWishlist();
  persistWishlist();
}

function resultItemsForText(data) {
  if (state.wishlist.length) return state.wishlist;
  return ["aspire", "stable", "safe"].flatMap((key) => data.recommendations[key] || []);
}

function resultToText(data) {
  const lines = [];
  lines.push("浙江普通类高考志愿参考方案");
  lines.push(`分数：${data.profile.score}；位次：${data.profile.rank}${data.profile.rankEstimated ? "（估算）" : ""}`);
  lines.push(`选科：${data.profile.subjects.join("、")}`);
  lines.push(`省份：${data.profile.provincePreferences.join("、") || "全国不限"}`);
  lines.push(`批次：${data.profile.batchPreferences.join("、") || "不限"}`);
  lines.push(`专业：${data.profile.majorPreferences.join("、") || data.profile.majorCategories.join("、") || "不限"}`);
  lines.push("");
  resultItemsForText(data).forEach((item, index) => {
    const fields = officialFieldsForDisplay(item);
    lines.push(`${index + 1}. ${item.university} - ${item.major}，${item.tierLabel || item.tier || ""}，最低分 ${item.min_score}，最低位次 ${item.min_rank}`);
    lines.push(`   分数段：${item.scoreBand || "未分段"}；匹配：${item.matchLevel || "严格匹配"}；${item.expansionReason || ""}`);
    lines.push(`   来源：${fields.sourceUrl || "暂无"}`);
  });
  lines.push("");
  lines.push(`免责声明：${data.disclaimer}`);
  return lines.join("\n");
}

function showCopyFallback(text) {
  copyFallbackText.value = text;
  copyFallback.classList.remove("hidden");
  copyFallbackText.focus();
  copyFallbackText.select();
}

function hideCopyFallback() {
  copyFallback.classList.add("hidden");
  copyFallbackText.value = "";
}

function buildWishlistExportRows() {
  return state.wishlist.map((item, index) => {
    const fields = officialFieldsForDisplay(item);
    return {
      sequence: index + 1,
      tier: item.tierLabel || item.tier || "",
      university: item.university,
      major: item.major,
      schoolCode: fields.schoolCode,
      majorCode: fields.majorCode,
      province: item.school_province || item.province || "",
      city: item.city || "",
      batch: fields.batch,
      planCount: fields.planCount,
      year: item.year || "",
      minScore: item.min_score || "",
      minRank: item.min_rank || "",
      scoreGap: item.scoreGap ?? "",
      scoreBand: item.scoreBand || "",
      matchLevel: item.matchLevel || "严格匹配",
      sourceUrl: fields.sourceUrl,
    };
  });
}

async function downloadWishlistWorkbook() {
  if (!state.wishlist.length) {
    const message = "右侧志愿表还没有内容，请先生成或加入志愿后再导出。";
    wishlistActionStatus.textContent = message;
    copyStatus.textContent = message;
    showAppAlert(message);
    return;
  }
  if (state.wishlist.length !== 80) {
    const message = `右侧当前只有 ${state.wishlist.length}/80，请先填满80个再导出。`;
    wishlistActionStatus.textContent = message;
    copyStatus.textContent = message;
    showAppAlert(message);
    return;
  }
  try {
    const response = await fetch("/api/wishlist/export", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ rows: buildWishlistExportRows() }),
    });
    if (!response.ok) {
      const data = await response.json().catch(() => ({}));
      throw new Error(data.error || "导出失败");
    }
    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "right-side-80-wishlist.xlsx";
    link.style.display = "none";
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(url);
    copyStatus.textContent = "右侧80志愿表已导出";
    showAppAlert("导出成功：右侧80志愿表已下载。", "导出成功");
  } catch (error) {
    const message = error.message || "导出失败";
    copyStatus.textContent = message;
    wishlistActionStatus.textContent = message;
    showAppAlert(message);
  }
}

function renderResult(data) {
  latestResult = data;
  const recommendations = data.recommendations;
  setLayoutMode("generated");
  dataNotice.textContent = data.dataNotice || recommendations.message;
  disclaimerEl.textContent = data.disclaimer;
  rankNotice.classList.toggle("hidden", !data.profile.rankEstimated);
  rankNotice.textContent = data.profile.rankEstimated ? "当前位次由分数估算。拿到官方一分一段位次后，请重新生成。" : "";
  renderFilterSummary(recommendations.filterSummary || {}, recommendations);
  renderWorkspace(recommendations);
  renderAdvice(data.advice);
  copyButton.disabled = false;
  copyStatus.textContent = "";
  markResultsFresh(currentPayloadSignature());
  hideCopyFallback();
  window.scrollTo({ top: 0, behavior: "smooth" });
}

async function loadOptions() {
  const response = await fetch("/api/options");
  state.options = await response.json();
  renderSubjects();
  renderProvinces();
  renderBatches();
  renderCategories();
  renderMajors();
}

async function loadSources() {
  const response = await fetch("/api/sources");
  const data = await response.json();
  sourceStatus.textContent = `已登记 ${data.sources.length} 个官方公开来源。`;
  sourceList.innerHTML = data.sources
    .map(
      (source) => `
        <article class="source-item">
          <strong>${escapeHtml(source.source_title)}</strong>
          <span>${escapeHtml(source.status)} · ${escapeHtml(source.year)}</span>
          <a href="${escapeHtml(source.source_url)}" target="_blank" rel="noreferrer">打开官方页面</a>
          <small>${escapeHtml(source.source_file || "尚无本地文件")}</small>
        </article>
      `,
    )
    .join("");
}

async function checkHealth() {
  try {
    const response = await fetch("/api/health");
    const data = await response.json();
    const quality = data.dataQuality || {};
    renderDataQuality(quality);
    applySampleAvailability(quality);
    if (data.officialExamProgramCount) {
      const pendingCount = data.pendingReviewProgramCount || 0;
      healthStatus.textContent = `官方投档线 ${data.officialExamProgramCount} 条 · AI 已整理`;
      healthStatus.classList.toggle("warning", pendingCount > 0);
      healthStatus.title = "这些数据来自官方投档线；正式填报前，请回到官方来源核对。";
      showDataReviewWarning(data.officialExamProgramCount, pendingCount);
    } else {
      healthStatus.textContent = `数据 ${data.officialProgramCount || data.programCount} 条 · 来源优先`;
      healthStatus.classList.remove("warning");
      healthStatus.removeAttribute("title");
    }
    disclaimerEl.textContent = data.disclaimer;
  } catch (error) {
    healthStatus.textContent = "服务未连接";
    healthStatus.classList.remove("warning");
    if (dataQualitySummary) dataQualitySummary.textContent = "服务未连接";
  }
}

if (layoutResizer) {
  layoutResizer.addEventListener("pointerdown", (event) => {
    event.preventDefault();
    resizePointerId = event.pointerId;
    resizeStartX = event.clientX;
    resizeStartWidth = currentFormColumnWidth();
    layoutResizer.setPointerCapture(event.pointerId);
    mainLayout?.classList.add("layout-resizing");
  });

  layoutResizer.addEventListener("pointermove", (event) => {
    if (resizePointerId !== event.pointerId) return;
    setManualFormColumnWidth(resizeStartWidth + event.clientX - resizeStartX);
  });

  const stopLayoutResize = (event) => {
    if (resizePointerId !== event.pointerId) return;
    resizePointerId = null;
    mainLayout?.classList.remove("layout-resizing");
    layoutResizer.releasePointerCapture?.(event.pointerId);
  };

  layoutResizer.addEventListener("pointerup", stopLayoutResize);
  layoutResizer.addEventListener("pointercancel", stopLayoutResize);
  layoutResizer.addEventListener("keydown", (event) => {
    if (!["ArrowLeft", "ArrowRight"].includes(event.key)) return;
    event.preventDefault();
    const direction = event.key === "ArrowRight" ? 1 : -1;
    setManualFormColumnWidth(currentFormColumnWidth() + direction * 32);
  });
}

reviewModalCloseButtons.forEach((button) => {
  button.addEventListener("click", hideDataReviewWarning);
});

appAlertCloseButtons.forEach((button) => {
  button.addEventListener("click", hideAppAlert);
});

dataReviewModal?.addEventListener("click", (event) => {
  if (event.target === dataReviewModal) hideDataReviewWarning();
});

appAlertModal?.addEventListener("click", (event) => {
  if (event.target === appAlertModal) hideAppAlert();
});

reviewModalSourceButton?.addEventListener("click", () => {
  hideDataReviewWarning();
  document.querySelector(".source-center")?.scrollIntoView({ behavior: "smooth", block: "start" });
});

strategyModeRecommended.addEventListener("change", () => {
  if (!strategyModeRecommended.checked) return;
  state.strategy.mode = "recommended";
  applyRecommendedStrategyFromRisk();
  markResultsStale("策略已变化");
});

strategyModeCustom.addEventListener("change", () => {
  if (!strategyModeCustom.checked) return;
  state.strategy.mode = "custom";
  renderStrategySettings();
  markResultsStale("策略已变化");
});

resetStrategyButton.addEventListener("click", () => {
  state.strategy.mode = "recommended";
  applyRecommendedStrategyFromRisk();
  markResultsStale("策略已变化");
});

riskPreference.addEventListener("change", () => {
  applyRecommendedStrategyFromRisk();
  markResultsStale("策略已变化");
});

candidateMultiplier.addEventListener("input", () => {
  state.strategy.candidateMultiplier = Math.max(1, Number(candidateMultiplier.value || 1));
  markResultsStale("策略已变化");
});

applyCandidateMultiplierButton.addEventListener("click", () => {
  state.strategy.mode = "custom";
  state.strategy.candidateMultiplier = Math.max(1, Number(candidateMultiplier.value || 1));
  state.strategy.bands = state.strategy.bands.map((band, index) => {
    const normalized = normalizeStrategyBand(band, index);
    return {
      ...normalized,
      candidateSlots: Math.round(Number(normalized.targetSlots || 0) * state.strategy.candidateMultiplier),
    };
  });
  renderStrategySettings();
  markResultsStale("策略已变化");
});

addStrategyBandButton.addEventListener("click", () => {
  state.strategy.mode = "custom";
  state.strategy.bands.push({
    id: `custom_${Date.now()}`,
    tier: "",
    minGap: "",
    maxGap: "",
    targetSlots: 0,
    candidateSlots: 0,
  });
  renderStrategySettings();
  markResultsStale("策略已变化");
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  formMessage.textContent = "正在生成方案...";
  const payloadSignature = currentPayloadSignature();
  let payload;
  try {
    payload = formToPayload();
  } catch (error) {
    formMessage.textContent = error.message;
    showAppAlert(error.message);
    return;
  }
  const validationMessage = validateBeforeSubmit(payload);
  if (validationMessage) {
    formMessage.textContent = validationMessage;
    showAppAlert(validationMessage);
    return;
  }
  try {
    const response = await fetch("/api/recommend", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "生成失败");
    renderResult(data);
    markResultsFresh(payloadSignature);
    formMessage.textContent = data.recommendations.message;
  } catch (error) {
    formMessage.textContent = error.message;
    showAppAlert(error.message);
  }
});

copyButton.addEventListener("click", async () => {
  if (!latestResult) return;
  const text = resultToText(latestResult);
  try {
    await navigator.clipboard.writeText(text);
    copyStatus.textContent = "已复制";
    hideCopyFallback();
  } catch (error) {
    showCopyFallback(text);
    copyStatus.textContent = "复制失败，已展开可复制文本";
    showAppAlert("复制失败，页面已展开可复制文本，请手动复制。");
  }
});

downloadWishlistButton.addEventListener("click", downloadWishlistWorkbook);

fillDefaultWishlistButton.addEventListener("click", () => {
  if (resultsStale) {
    const message = "条件已变，请重新生成后再调整右侧志愿表。";
    wishlistActionStatus.textContent = message;
    showAppAlert(message);
    return;
  }
  setWishlist(state.defaultWishlist);
  wishlistActionStatus.textContent = "已恢复为系统推荐的右侧志愿表。";
  renderWishlist();
  persistWishlist();
});

clearWishlistButton.addEventListener("click", () => {
  if (resultsStale) {
    const message = "条件已变，请重新生成后再调整右侧志愿表。";
    wishlistActionStatus.textContent = message;
    showAppAlert(message);
    return;
  }
  state.wishlist = [];
  wishlistActionStatus.textContent = "右侧已清空。";
  renderWishlist();
  persistWishlist();
});

wishlistBoard.addEventListener("dragover", (event) => {
  event.preventDefault();
});

wishlistBoard.addEventListener("drop", (event) => {
  event.preventDefault();
  const candidate = event.dataTransfer.getData("candidate-key");
  if (!candidate) return;
  const item = state.candidatePool.find((row) => candidateKey(row) === candidate);
  if (item) addToWishlist(item);
});

syncButton.addEventListener("click", async () => {
  syncButton.disabled = true;
  sourceStatus.textContent = "正在下载/刷新官方来源，并同步更新参考数据...";
  try {
    const response = await fetch("/api/data/sync", { method: "POST" });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "同步失败");
    const stats = data.dataStats || {};
    const officialCount = stats.officialExamProgramCount || 0;
    const pendingCount = stats.pendingReviewProgramCount || 0;
    sourceStatus.textContent = `${data.notice || "来源已刷新"} 当前官方投档线 ${officialCount} 条。`;
    showAppAlert(data.notice || "官方来源已同步。", "同步完成");
    showDataReviewWarning(officialCount, pendingCount, true);
    await Promise.all([loadOptions(), loadSources(), checkHealth()]);
  } catch (error) {
    sourceStatus.textContent = error.message;
    showAppAlert(error.message);
  } finally {
    syncButton.disabled = false;
  }
});

if (importButton) {
  importButton.addEventListener("click", async () => {
    importButton.disabled = true;
    sourceStatus.textContent = "正在导入参考数据...";
    try {
      const response = await fetch("/api/data/import", { method: "POST" });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "导入失败");
      sourceStatus.textContent = `${data.notice} 当前官方参考数据 ${data.totalOfficialPrograms} 条。`;
      showAppAlert(data.notice || "参考数据已导入。", "导入完成");
      await Promise.all([loadOptions(), loadSources(), checkHealth()]);
    } catch (error) {
      sourceStatus.textContent = error.message;
      showAppAlert(error.message);
    } finally {
      importButton.disabled = false;
    }
  });
}

provinceSearch.addEventListener("input", renderProvinces);
majorSearch.addEventListener("input", renderMajors);

["score", "rank"].forEach((id) => {
  document.querySelector(`#${id}`)?.addEventListener("input", () => markResultsStale("分数或位次已变化"));
});

[allowPrivateInput, allowCooperationInput].forEach((input) => {
  input?.addEventListener("change", () => markResultsStale("院校类型条件已变化"));
});

renderStrategySettings();
Promise.all([checkHealth(), loadOptions(), loadSources()]);
