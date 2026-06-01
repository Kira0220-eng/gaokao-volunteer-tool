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
const subjectChips = document.querySelector("#subjectChips");
const provinceChips = document.querySelector("#provinceChips");
const categoryChips = document.querySelector("#categoryChips");
const majorChips = document.querySelector("#majorChips");
const subjectCount = document.querySelector("#subjectCount");
const majorCount = document.querySelector("#majorCount");
const provinceSearch = document.querySelector("#provinceSearch");
const majorSearch = document.querySelector("#majorSearch");
const wishlistFile = document.querySelector("#wishlistFile");
const annotateWishlistButton = document.querySelector("#annotateWishlistButton");
const wishlistStatus = document.querySelector("#wishlistStatus");
const strategyModeRecommended = document.querySelector("#strategyModeRecommended");
const strategyModeCustom = document.querySelector("#strategyModeCustom");
const strategyBandsBody = document.querySelector("#strategyBandsBody");
const strategyTotalStatus = document.querySelector("#strategyTotalStatus");
const resetStrategyButton = document.querySelector("#resetStrategyButton");
const candidatePoolEl = document.querySelector("#candidatePool");
const candidatePoolCount = document.querySelector("#candidatePoolCount");
const wishlistBoard = document.querySelector("#wishlistBoard");
const wishlistCount = document.querySelector("#wishlistCount");
const wishlistActionStatus = document.querySelector("#wishlistActionStatus");
const fillDefaultWishlistButton = document.querySelector("#fillDefaultWishlistButton");
const clearWishlistButton = document.querySelector("#clearWishlistButton");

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
  categories: [],
  majors: [],
  strategy: {
    mode: "recommended",
    bands: cloneBands(defaultStrategyBands),
  },
  candidatePool: [],
  defaultWishlist: [],
  wishlist: [],
  options: {
    subjects: [],
    provinces: [],
    majorCategories: [],
    majors: [],
    majorMap: {},
  },
};

let latestResult = null;

function cloneBands(bands) {
  return bands.map((band) => ({ ...band }));
}

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function escapeCsv(value) {
  const text = String(value ?? "");
  if (!/[",\r\n]/.test(text)) return text;
  return `"${text.replaceAll('"', '""')}"`;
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
      if (!ok) formMessage.textContent = "选科必须正好选择 3 门。";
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
        renderProvinces();
      });
    });
}

function renderCategories() {
  categoryChips.innerHTML = "";
  state.options.majorCategories.forEach((category) => {
    renderChip(categoryChips, category, state.categories.includes(category), () => {
      toggleValue(state.categories, category);
      renderCategories();
      renderMajors();
    });
  });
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
  selectedMajorOptions()
    .filter((major) => !needle || major.includes(needle))
    .forEach((major) => {
      renderChip(majorChips, major, state.majors.includes(major), () => {
        toggleValue(state.majors, major);
        renderMajors();
      });
    });
  majorCount.textContent = `已选 ${state.majors.length} 个，不选表示不限`;
}

function updateStrategyTotals() {
  const targetTotal = state.strategy.bands.reduce((sum, band) => sum + Number(band.targetSlots || 0), 0);
  const candidateTotal = state.strategy.bands.reduce((sum, band) => sum + Number(band.candidateSlots || 0), 0);
  strategyTotalStatus.textContent = `正式 ${targetTotal} / 候选 ${candidateTotal}`;
  strategyTotalStatus.classList.toggle("invalid", targetTotal !== 80);
}

function renderStrategySettings() {
  const customMode = state.strategy.mode === "custom";
  strategyModeRecommended.checked = !customMode;
  strategyModeCustom.checked = customMode;
  strategyBandsBody.innerHTML = state.strategy.bands
    .map((band, index) => {
      const meta = tierMeta[band.tier];
      return `
        <tr>
          <td><span class="tag ${meta.className}">${meta.tag}</span>${escapeHtml(meta.title)}</td>
          <td>${escapeHtml(band.label || band.scoreBand)}</td>
          <td>
            <input class="strategy-number" data-index="${index}" data-field="targetSlots" type="number" min="0" max="80" value="${escapeHtml(band.targetSlots)}" ${customMode ? "" : "disabled"} />
          </td>
          <td>
            <input class="strategy-number" data-index="${index}" data-field="candidateSlots" type="number" min="0" max="200" value="${escapeHtml(band.candidateSlots)}" ${customMode ? "" : "disabled"} />
          </td>
        </tr>
      `;
    })
    .join("");
  strategyBandsBody.querySelectorAll(".strategy-number").forEach((input) => {
    input.addEventListener("input", () => {
      const index = Number(input.dataset.index);
      const field = input.dataset.field;
      state.strategy.bands[index][field] = Math.max(0, Number(input.value || 0));
      updateStrategyTotals();
    });
  });
  updateStrategyTotals();
}

function buildStrategyPayload() {
  const targetTotal = state.strategy.bands.reduce((sum, band) => sum + Number(band.targetSlots || 0), 0);
  if (targetTotal !== 80) {
    throw new Error("自定义策略的正式志愿总数必须等于 80。");
  }
  return {
    mode: state.strategy.mode,
    bands: state.strategy.bands.map((band) => ({
      id: band.id,
      tier: band.tier,
      label: band.label,
      scoreBand: band.scoreBand,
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
    majorCategories: state.categories,
    majorPreferences: state.majors,
    riskPreference: data.get("riskPreference"),
    allowPrivate: data.get("allowPrivate") === "on",
    allowCooperation: data.get("allowCooperation") === "on",
  };
  if (state.strategy.mode === "custom") {
    payload.strategy = buildStrategyPayload();
  }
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
    大类 ${escapeHtml((summary.majorCategories || []).join("、") || "不限")}；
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
    <p class="subtitle">${escapeHtml(advice.title)}</p>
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
  copyButton.disabled = !latestResult;
  downloadWishlistButton.disabled = state.wishlist.length === 0;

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
      const targetIndex = Number(row.dataset.index);
      const sourceIndex = event.dataTransfer.getData("wishlist-index");
      const candidate = event.dataTransfer.getData("candidate-key");
      if (sourceIndex !== "") moveWishlistItem(Number(sourceIndex), targetIndex);
      if (candidate) {
        const item = state.candidatePool.find((rowItem) => candidateKey(rowItem) === candidate);
        if (item) addToWishlist(item, targetIndex);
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

function addToWishlist(item, insertIndex = null) {
  if (state.wishlist.length >= 80) {
    wishlistActionStatus.textContent = "右侧已经有 80 个志愿，请先移除一个再加入。";
    return;
  }
  if (isInWishlist(item)) {
    wishlistActionStatus.textContent = "这个志愿已经在右侧表单里了。";
    return;
  }
  const copy = { ...item };
  if (insertIndex === null || Number.isNaN(insertIndex) || insertIndex >= state.wishlist.length) {
    state.wishlist.push(copy);
  } else {
    state.wishlist.splice(Math.max(insertIndex, 0), 0, copy);
  }
  wishlistActionStatus.textContent = "已加入右侧志愿表。";
  renderWishlist();
}

function moveWishlistItem(fromIndex, toIndex) {
  if (fromIndex === toIndex || fromIndex < 0 || fromIndex >= state.wishlist.length) return;
  const boundedTarget = Math.max(0, Math.min(toIndex, state.wishlist.length - 1));
  const [item] = state.wishlist.splice(fromIndex, 1);
  state.wishlist.splice(boundedTarget, 0, item);
  wishlistActionStatus.textContent = "右侧顺序已调整。";
  renderWishlist();
}

function removeWishlistItem(index) {
  if (index < 0 || index >= state.wishlist.length) return;
  state.wishlist.splice(index, 1);
  wishlistActionStatus.textContent = "已从右侧移除。";
  renderWishlist();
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
  lines.push(`专业：${data.profile.majorPreferences.join("、") || data.profile.majorCategories.join("、") || "不限"}`);
  lines.push("");
  resultItemsForText(data).forEach((item, index) => {
    lines.push(`${index + 1}. ${item.university} - ${item.major}，${item.tierLabel || item.tier || ""}，最低分 ${item.min_score}，最低位次 ${item.min_rank}`);
    lines.push(`   分数段：${item.scoreBand || "未分段"}；匹配：${item.matchLevel || "严格匹配"}；${item.expansionReason || ""}`);
    lines.push(`   来源：${item.sourceEvidence?.url || item.source_url || "暂无"}`);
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

function downloadWishlistCsv() {
  if (!state.wishlist.length) return;
  const header = ["序号", "梯度", "院校", "专业", "省份", "城市", "选科要求", "年份", "最低分", "最低位次", "分差", "分数段", "匹配方式", "来源链接", "排序说明"];
  const rows = state.wishlist.map((item, index) => [
    index + 1,
    item.tierLabel || item.tier || "",
    item.university,
    item.major,
    item.school_province || item.province || "",
    item.city || "",
    item.required_subjects || "不限",
    item.year || "",
    item.min_score || "",
    item.min_rank || "",
    item.scoreGap ?? "",
    item.scoreBand || "",
    item.matchLevel || "严格匹配",
    item.sourceEvidence?.url || item.source_url || "",
    item.sortReason || item.expansionReason || "",
  ]);
  const csv = "\ufeff" + [header, ...rows].map((row) => row.map(escapeCsv).join(",")).join("\r\n");
  const blob = new Blob([csv], { type: "text/csv;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "my-80-wishlist.csv";
  link.click();
  URL.revokeObjectURL(url);
  copyStatus.textContent = "右侧志愿表已导出";
}

function renderResult(data) {
  latestResult = data;
  const recommendations = data.recommendations;
  dataNotice.textContent = data.dataNotice || recommendations.message;
  disclaimerEl.textContent = data.disclaimer;
  rankNotice.classList.toggle("hidden", !data.profile.rankEstimated);
  rankNotice.textContent = data.profile.rankEstimated ? "当前位次由分数估算。拿到官方一分一段位次后，请重新生成。" : "";
  renderFilterSummary(recommendations.filterSummary || {}, recommendations);
  renderWorkspace(recommendations);
  renderAdvice(data.advice);
  copyButton.disabled = false;
  copyStatus.textContent = "";
  hideCopyFallback();
}

async function loadOptions() {
  const response = await fetch("/api/options");
  state.options = await response.json();
  renderSubjects();
  renderProvinces();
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
    if (data.officialExamProgramCount) {
      healthStatus.textContent = `官方投档 ${data.officialExamProgramCount} 条 · 待核验 ${data.pendingReviewProgramCount || 0} 条`;
    } else {
      healthStatus.textContent = `数据 ${data.officialProgramCount || data.programCount} 条 · 来源优先`;
    }
    disclaimerEl.textContent = data.disclaimer;
  } catch (error) {
    healthStatus.textContent = "服务未连接";
  }
}

strategyModeRecommended.addEventListener("change", () => {
  if (!strategyModeRecommended.checked) return;
  state.strategy.mode = "recommended";
  state.strategy.bands = cloneBands(defaultStrategyBands);
  renderStrategySettings();
});

strategyModeCustom.addEventListener("change", () => {
  if (!strategyModeCustom.checked) return;
  state.strategy.mode = "custom";
  renderStrategySettings();
});

resetStrategyButton.addEventListener("click", () => {
  state.strategy.bands = cloneBands(defaultStrategyBands);
  renderStrategySettings();
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  formMessage.textContent = "正在生成方案...";
  let payload;
  try {
    payload = formToPayload();
  } catch (error) {
    formMessage.textContent = error.message;
    return;
  }
  const validationMessage = validateBeforeSubmit(payload);
  if (validationMessage) {
    formMessage.textContent = validationMessage;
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
    formMessage.textContent = data.recommendations.message;
  } catch (error) {
    formMessage.textContent = error.message;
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
  }
});

downloadWishlistButton.addEventListener("click", downloadWishlistCsv);

fillDefaultWishlistButton.addEventListener("click", () => {
  setWishlist(state.defaultWishlist);
  wishlistActionStatus.textContent = "已恢复为系统推荐的右侧志愿表。";
  renderWishlist();
});

clearWishlistButton.addEventListener("click", () => {
  state.wishlist = [];
  wishlistActionStatus.textContent = "右侧已清空。";
  renderWishlist();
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
    const stats = data.dataStats || {};
    sourceStatus.textContent = `${data.notice || "来源已刷新"} 当前官方投档 ${stats.officialExamProgramCount || 0} 条，待核验 ${stats.pendingReviewProgramCount || 0} 条。`;
    await Promise.all([loadOptions(), loadSources(), checkHealth()]);
  } catch (error) {
    sourceStatus.textContent = error.message;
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
      sourceStatus.textContent = `${data.notice} 当前官方参考数据 ${data.totalOfficialPrograms} 条。`;
      await Promise.all([loadOptions(), loadSources(), checkHealth()]);
    } catch (error) {
      sourceStatus.textContent = error.message;
    } finally {
      importButton.disabled = false;
    }
  });
}

provinceSearch.addEventListener("input", renderProvinces);
majorSearch.addEventListener("input", renderMajors);

annotateWishlistButton.addEventListener("click", async () => {
  if (state.subjects.length !== 3) {
    wishlistStatus.textContent = "请先选择3门选科。";
    return;
  }
  if (!wishlistFile.files.length) {
    wishlistStatus.textContent = "请先选择CSV志愿名单。";
    return;
  }
  const payload = formToPayload();
  const formData = new FormData();
  formData.append("file", wishlistFile.files[0]);
  formData.append("score", payload.score);
  formData.append("rank", payload.rank);
  formData.append("subjects", payload.subjects.join(","));
  formData.append("provincePreferences", payload.provincePreferences.join(","));
  formData.append("majorCategories", payload.majorCategories.join(","));
  formData.append("majorPreferences", payload.majorPreferences.join(","));
  formData.append("allowPrivate", payload.allowPrivate);
  formData.append("allowCooperation", payload.allowCooperation);
  wishlistStatus.textContent = "正在生成表格...";
  try {
    const response = await fetch("/api/wishlist/annotate", { method: "POST", body: formData });
    if (!response.ok) {
      const data = await response.json();
      throw new Error(data.error || "导出失败");
    }
    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "filled-wishlist.csv";
    link.click();
    URL.revokeObjectURL(url);
    wishlistStatus.textContent = "已导出填好的志愿表";
  } catch (error) {
    wishlistStatus.textContent = error.message;
  }
});

renderStrategySettings();
Promise.all([checkHealth(), loadOptions(), loadSources()]);
