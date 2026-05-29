const form = document.querySelector("#profileForm");
const formMessage = document.querySelector("#formMessage");
const healthStatus = document.querySelector("#healthStatus");
const resultsEl = document.querySelector("#results");
const adviceEl = document.querySelector("#aiAdvice");
const dataNotice = document.querySelector("#dataNotice");
const rankNotice = document.querySelector("#rankNotice");
const filterSummaryEl = document.querySelector("#filterSummary");
const disclaimerEl = document.querySelector("#disclaimer");
const copyButton = document.querySelector("#copyButton");
const copyStatus = document.querySelector("#copyStatus");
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

const state = {
  subjects: [],
  provinces: [],
  categories: [],
  majors: [],
  options: {
    subjects: [],
    provinces: [],
    majorCategories: [],
    majors: [],
    majorMap: {},
  },
};

let latestResult = null;

const tierMeta = {
  aspire: { title: "冲刺志愿", tag: "冲", className: "aspire" },
  stable: { title: "稳妥志愿", tag: "稳", className: "stable" },
  safe: { title: "保底志愿", tag: "保", className: "safe" },
};

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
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

function formToPayload() {
  const data = new FormData(form);
  return {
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
}

function validateBeforeSubmit(payload) {
  const missing = [];
  if (!payload.score) missing.push("高考分数未填写");
  if (payload.subjects.length !== 3) missing.push(`选科未选满 3 门，当前已选 ${payload.subjects.length} 门`);
  if (!missing.length) return "";
  return `请先补充：${missing.join("；")}。`;
}

function renderFilterSummary(summary, recommendations) {
  filterSummaryEl.classList.remove("hidden");
  filterSummaryEl.innerHTML = `
    <strong>筛选条件：</strong>
    选科 ${escapeHtml((summary.subjects || []).join("、")) || "未选"}；
    省份 ${escapeHtml((summary.provincePreferences || []).join("、") || "全国不限")}；
    大类 ${escapeHtml((summary.majorCategories || []).join("、") || "不限")}；
    专业 ${escapeHtml((summary.majorPreferences || []).join("、") || "不限")}
    <br />
    <strong>已生成：</strong>${escapeHtml(recommendations.totalUnits || 0)} / ${escapeHtml(recommendations.targetUnits || 80)} 个参考志愿。
    补满模式已启用；若扩展专业或省份，原因会逐条写在“为什么推荐”里。
  `;
}

function renderSourceLink(item) {
  const evidence = item.sourceEvidence || {};
  if (!evidence.url) return '<span class="source-missing">暂无来源</span>';
  return `
    <a class="source-link" href="${escapeHtml(evidence.url)}" target="_blank" rel="noreferrer">查看官方来源</a>
    <small>${escapeHtml(evidence.title || "官方来源")}</small>
  `;
}

function renderTier(key, items) {
  const meta = tierMeta[key];
  if (!items.length) {
    return `
      <section class="tier-section">
        <div class="tier-title"><span class="tag ${meta.className}">${meta.tag}</span><h3>${meta.title}</h3></div>
        <p class="results-empty">当前硬筛选条件下暂无匹配项。</p>
      </section>
    `;
  }
  const rows = items
    .map(
      (item, index) => `
        <tr>
          <td>${index + 1}</td>
          <td><strong>${escapeHtml(item.university)}</strong><br><small>${escapeHtml(item.school_province)} · ${escapeHtml(item.city)}</small></td>
          <td>${escapeHtml(item.major)}<br><small>${escapeHtml(item.major_category)}</small></td>
          <td>${escapeHtml(item.required_subjects || "不限")}</td>
          <td>${escapeHtml(item.min_score)}</td>
          <td>${escapeHtml(item.min_rank)}<br><small>差 ${escapeHtml(item.rank_gap)}</small></td>
          <td><ul class="reason-list">${(item.reasonDetails || []).map((reason) => `<li>${escapeHtml(reason)}</li>`).join("")}</ul></td>
          <td><ul class="reason-list risk-list">${(item.riskFlags || []).map((risk) => `<li>${escapeHtml(risk)}</li>`).join("")}</ul></td>
          <td>${renderSourceLink(item)}</td>
        </tr>
      `,
    )
    .join("");

  return `
    <section class="tier-section">
      <div class="tier-title"><span class="tag ${meta.className}">${meta.tag}</span><h3>${meta.title}</h3></div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>序号</th>
              <th>院校</th>
              <th>专业</th>
              <th>选科</th>
              <th>最低分</th>
              <th>最低位次</th>
              <th>为什么推荐</th>
              <th>风险提示</th>
              <th>来源</th>
            </tr>
          </thead>
          <tbody>${rows}</tbody>
        </table>
      </div>
    </section>
  `;
}

function renderFillSummary(summary) {
  if (!summary || !summary.notes || !summary.notes.length) return "";
  return `
    <section class="tier-section expansion-box">
      <div class="tier-title"><span class="tag neutral">补</span><h3>本次补满说明</h3></div>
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

function renderResult(data) {
  latestResult = data;
  const recommendations = data.recommendations;
  dataNotice.textContent = data.dataNotice || recommendations.message;
  disclaimerEl.textContent = data.disclaimer;
  rankNotice.classList.toggle("hidden", !data.profile.rankEstimated);
  rankNotice.textContent = data.profile.rankEstimated ? "当前位次由分数估算。拿到官方一分一段位次后，请重新生成。" : "";
  renderFilterSummary(recommendations.filterSummary || {}, recommendations);

  resultsEl.className = "";
  resultsEl.innerHTML =
    ["aspire", "stable", "safe"].map((key) => renderTier(key, recommendations[key] || [])).join("") +
    renderFillSummary(recommendations.fillSummary);
  renderAdvice(data.advice);
  copyButton.disabled = false;
  copyStatus.textContent = "";
}

function resultToText(data) {
  const lines = [];
  lines.push("浙江普通类高考志愿参考方案");
  lines.push(`分数：${data.profile.score}；位次：${data.profile.rank}${data.profile.rankEstimated ? "（估算）" : ""}`);
  lines.push(`选科：${data.profile.subjects.join("、")}`);
  lines.push(`省份：${data.profile.provincePreferences.join("、") || "全国不限"}`);
  lines.push(`专业：${data.profile.majorPreferences.join("、") || data.profile.majorCategories.join("、") || "不限"}`);
  lines.push("");
  for (const key of ["aspire", "stable", "safe"]) {
    const meta = tierMeta[key];
    lines.push(`【${meta.title}】`);
    const items = data.recommendations[key] || [];
    if (!items.length) lines.push("暂无匹配项");
    items.forEach((item, index) => {
      lines.push(`${item.fillRank || index + 1}. ${item.university} - ${item.major}，最低分 ${item.min_score}，最低位次 ${item.min_rank}`);
      lines.push(`   匹配：${item.matchLevel || "严格匹配"}；${item.expansionReason || ""}`);
      lines.push(`   来源：${item.sourceEvidence?.url || "暂无"}`);
      lines.push(`   风险：${(item.riskFlags || []).join("；")}`);
    });
    lines.push("");
  }
  lines.push(`免责声明：${data.disclaimer}`);
  return lines.join("\n");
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
    healthStatus.textContent = `数据 ${data.officialProgramCount || data.programCount} 条 · 来源优先`;
    disclaimerEl.textContent = data.disclaimer;
  } catch (error) {
    healthStatus.textContent = "服务未连接";
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  formMessage.textContent = "正在生成方案...";
  const payload = formToPayload();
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
  try {
    await navigator.clipboard.writeText(resultToText(latestResult));
    copyStatus.textContent = "已复制";
  } catch (error) {
    copyStatus.textContent = "复制失败，请手动选择文本";
  }
});

syncButton.addEventListener("click", async () => {
  syncButton.disabled = true;
  sourceStatus.textContent = "正在下载/刷新官方来源，并同步更新参考数据...";
  try {
    const response = await fetch("/api/data/sync", { method: "POST" });
    const data = await response.json();
    sourceStatus.textContent = `${data.notice || "来源已刷新"} 当前可用参考数据 ${data.totalOfficialPrograms || 0} 条。`;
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

Promise.all([checkHealth(), loadOptions(), loadSources()]);
