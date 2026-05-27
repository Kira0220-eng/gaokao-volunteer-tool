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
const subjectChips = document.querySelector("#subjectChips");
const provinceChips = document.querySelector("#provinceChips");
const categoryChips = document.querySelector("#categoryChips");
const majorChips = document.querySelector("#majorChips");
const subjectCount = document.querySelector("#subjectCount");
const majorCount = document.querySelector("#majorCount");
const wishlistFile = document.querySelector("#wishlistFile");
const annotateWishlistButton = document.querySelector("#annotateWishlistButton");
const wishlistStatus = document.querySelector("#wishlistStatus");

const SUBJECTS = ["物理", "化学", "生物", "思想政治", "历史", "地理", "技术"];
const PROVINCES = ["浙江", "上海", "江苏", "北京", "广东", "安徽"];
const MAJOR_MAP = {
  工科类: ["自动化", "电子信息工程", "机械设计制造及其自动化", "车辆工程", "工科试验班"],
  计算机类: ["计算机科学与技术", "软件工程", "人工智能", "数据科学与大数据技术"],
  医学类: ["临床医学", "眼视光医学", "医学影像学", "中医学", "护理学"],
  经济类: ["金融学", "经济学", "国际经济与贸易"],
  管理类: ["会计学", "财务管理", "工商管理"],
  师范教育类: ["小学教育", "教育学类", "心理学", "数学与应用数学"],
  文史法类: ["汉语言文学", "法学", "新闻传播学类"],
  理学类: ["理科试验班", "地理科学类"],
  农学类: ["园林", "动物医学"],
  艺术体育类: ["数字媒体艺术", "体育教育"],
};

const state = {
  subjects: [],
  provinces: [],
  categories: ["计算机类"],
  majors: ["计算机科学与技术"],
};

let latestResult = null;

const tierMeta = {
  aspire: { title: "冲刺志愿", tag: "冲刺", className: "aspire" },
  stable: { title: "稳妥志愿", tag: "稳妥", className: "stable" },
  safe: { title: "保底志愿", tag: "保底", className: "safe" },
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
  SUBJECTS.forEach((subject) => {
    renderChip(subjectChips, subject, state.subjects.includes(subject), () => {
      const ok = toggleValue(state.subjects, subject, 3);
      if (!ok) formMessage.textContent = "选科必须正好选择3门，最多只能选3门。";
      renderSubjects();
    });
  });
  subjectCount.textContent = `已选 ${state.subjects.length}/3`;
}

function renderProvinces() {
  provinceChips.innerHTML = "";
  PROVINCES.forEach((province) => {
    renderChip(provinceChips, province, state.provinces.includes(province), () => {
      toggleValue(state.provinces, province);
      renderProvinces();
    });
  });
}

function renderCategories() {
  categoryChips.innerHTML = "";
  Object.keys(MAJOR_MAP).forEach((category) => {
    renderChip(categoryChips, category, state.categories.includes(category), () => {
      toggleValue(state.categories, category);
      state.majors = state.majors.filter((major) => selectedMajorOptions().includes(major));
      renderCategories();
      renderMajors();
    });
  });
}

function selectedMajorOptions() {
  const categories = state.categories.length ? state.categories : Object.keys(MAJOR_MAP);
  return [...new Set(categories.flatMap((category) => MAJOR_MAP[category] || []))];
}

function renderMajors() {
  majorChips.innerHTML = "";
  selectedMajorOptions().forEach((major) => {
    renderChip(majorChips, major, state.majors.includes(major), () => {
      const ok = toggleValue(state.majors, major, 10);
      if (!ok) formMessage.textContent = "最多选择10个专业。";
      renderMajors();
    });
  });
  majorCount.textContent = `已选 ${state.majors.length}/10`;
}

function formToPayload() {
  const data = new FormData(form);
  return {
    score: data.get("score"),
    rank: data.get("rank"),
    subjects: state.subjects,
    directionType: data.get("directionType"),
    gender: data.get("gender"),
    provincePreferences: state.provinces,
    majorCategories: state.categories,
    majorPreferences: state.majors,
    budget: data.get("budget"),
    riskPreference: data.get("riskPreference"),
    allowPrivate: data.get("allowPrivate") === "on",
    allowCooperation: data.get("allowCooperation") === "on",
  };
}

function renderFilterSummary(summary, relaxed) {
  filterSummaryEl.classList.remove("hidden");
  filterSummaryEl.innerHTML = `
    <strong>筛选条件：</strong>
    选科 ${escapeHtml((summary.subjects || []).join("、"))}；
    方向 ${escapeHtml(summary.directionType || "综合类")}；
    省份 ${escapeHtml((summary.provincePreferences || []).join("、") || "不限")}；
    大类 ${escapeHtml((summary.majorCategories || []).join("、") || "不限")}；
    专业 ${escapeHtml((summary.majorPreferences || []).join("、") || "不限")}
    ${relaxed ? "<em>系统已放宽省份或专业筛选，选科要求未放宽。</em>" : ""}
  `;
}

function renderTier(key, items) {
  const meta = tierMeta[key];
  if (!items.length) {
    return `
      <section class="tier-section">
        <div class="tier-title"><span class="tag ${meta.className}">${meta.tag}</span><h3>${meta.title}</h3></div>
        <p class="results-empty">当前条件下暂无匹配项，可适当放宽省份、专业或院校类型。</p>
      </section>
    `;
  }
  const rows = items
    .map(
      (item, index) => `
        <tr>
          <td>${index + 1}</td>
          <td><strong>${escapeHtml(item.university)}</strong><br>${escapeHtml(item.school_province)} · ${escapeHtml(item.city)}</td>
          <td>${escapeHtml(item.major)}<br><small>${escapeHtml(item.major_category)}</small></td>
          <td>${escapeHtml(item.required_subjects || "不限")}</td>
          <td>${escapeHtml(item.min_score)}</td>
          <td>${escapeHtml(item.min_rank)}</td>
          <td>${escapeHtml(item.reason)}</td>
          <td>${escapeHtml(item.risk)}</td>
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
              <th>院校/省份</th>
              <th>专业</th>
              <th>选考要求</th>
              <th>往年最低分</th>
              <th>往年最低位次</th>
              <th>推荐理由</th>
              <th>风险提示</th>
            </tr>
          </thead>
          <tbody>${rows}</tbody>
        </table>
      </div>
    </section>
  `;
}

function renderAdvice(advice) {
  if (!advice || !advice.sections) {
    adviceEl.innerHTML = '<p class="advice-empty">暂无 AI 建议。</p>';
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
  rankNotice.textContent = data.profile.rankEstimated ? "当前位次由分数估算，仅供参考。拿到正式一分一段位次后建议重新生成。" : "";
  renderFilterSummary(recommendations.filterSummary || {}, recommendations.relaxed);

  resultsEl.className = "";
  resultsEl.innerHTML = ["aspire", "stable", "safe"].map((key) => renderTier(key, recommendations[key] || [])).join("");
  renderAdvice(data.advice);
  copyButton.disabled = false;
  copyStatus.textContent = "";
}

function resultToText(data) {
  const lines = [];
  lines.push("浙江普通类高考志愿参考方案");
  lines.push(`分数：${data.profile.score}；位次：${data.profile.rank}${data.profile.rankEstimated ? "（估算）" : ""}`);
  lines.push(`选科：${data.profile.subjects.join("、")}；方向：${data.profile.directionType}`);
  lines.push(`省份：${data.profile.provincePreferences.join("、") || "不限"}；专业：${data.profile.majorPreferences.join("、") || data.profile.majorCategories.join("、")}`);
  lines.push("");
  for (const key of ["aspire", "stable", "safe"]) {
    const meta = tierMeta[key];
    lines.push(`【${meta.title}】`);
    const items = data.recommendations[key] || [];
    if (!items.length) lines.push("暂无匹配项");
    items.forEach((item, index) => {
      lines.push(`${index + 1}. ${item.university} - ${item.major}（${item.school_province}${item.city}），选考要求 ${item.required_subjects || "不限"}，最低分 ${item.min_score}，最低位次 ${item.min_rank}`);
      lines.push(`   推荐理由：${item.reason}`);
      lines.push(`   风险提示：${item.risk}`);
    });
    lines.push("");
  }
  lines.push("【AI建议】");
  for (const section of data.advice.sections || []) {
    lines.push(`${section.heading}：${section.content}`);
  }
  lines.push("");
  lines.push(`免责声明：${data.disclaimer}`);
  return lines.join("\n");
}

async function checkHealth() {
  try {
    const response = await fetch("/api/health");
    const data = await response.json();
    healthStatus.textContent = `数据 ${data.programCount} 条`;
    disclaimerEl.textContent = data.disclaimer;
  } catch (error) {
    healthStatus.textContent = "后端未启动";
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (state.subjects.length !== 3) {
    formMessage.textContent = "请正好选择3门选考科目。";
    return;
  }
  if (state.majors.length > 10) {
    formMessage.textContent = "最多选择10个专业。";
    return;
  }
  formMessage.textContent = "正在生成，请稍等...";
  copyButton.disabled = true;
  try {
    const response = await fetch("/api/recommend", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(formToPayload()),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "生成失败，请检查输入。");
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
    copyStatus.textContent = "复制失败，请手动选择结果文本";
  }
});

syncButton.addEventListener("click", async () => {
  syncButton.disabled = true;
  formMessage.textContent = "正在下载浙江省教育考试院官方页面和附件...";
  try {
    const response = await fetch("/api/data/sync", { method: "POST" });
    const data = await response.json();
    const okCount = (data.results || []).filter((item) => item.status === "ok").length;
    formMessage.textContent = `官方数据源下载完成：成功 ${okCount} 个。下载文件需继续核验后才能正式入库。`;
  } catch (error) {
    formMessage.textContent = "官方数据下载失败，请稍后重试或手动导入。";
  } finally {
    syncButton.disabled = false;
  }
});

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
  formData.append("directionType", payload.directionType);
  formData.append("provincePreferences", payload.provincePreferences.join(","));
  formData.append("majorCategories", payload.majorCategories.join(","));
  formData.append("majorPreferences", payload.majorPreferences.join(","));
  formData.append("allowPrivate", String(payload.allowPrivate));
  formData.append("allowCooperation", String(payload.allowCooperation));

  wishlistStatus.textContent = "正在生成表格...";
  try {
    const response = await fetch("/api/wishlist/annotate", { method: "POST", body: formData });
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.error || "导出失败");
    }
    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "filled-wishlist.csv";
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(url);
    wishlistStatus.textContent = "已导出填好的志愿表";
  } catch (error) {
    wishlistStatus.textContent = error.message;
  }
});

renderSubjects();
renderProvinces();
renderCategories();
renderMajors();
checkHealth();
