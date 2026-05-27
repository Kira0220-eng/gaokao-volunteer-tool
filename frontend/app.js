const form = document.querySelector("#profileForm");
const formMessage = document.querySelector("#formMessage");
const healthStatus = document.querySelector("#healthStatus");
const resultsEl = document.querySelector("#results");
const adviceEl = document.querySelector("#aiAdvice");
const dataNotice = document.querySelector("#dataNotice");
const rankNotice = document.querySelector("#rankNotice");
const disclaimerEl = document.querySelector("#disclaimer");
const copyButton = document.querySelector("#copyButton");
const copyStatus = document.querySelector("#copyStatus");
const syncButton = document.querySelector("#syncButton");

let latestResult = null;

const tierMeta = {
  aspire: { title: "冲刺志愿", tag: "冲刺", className: "aspire" },
  stable: { title: "稳妥志愿", tag: "稳妥", className: "stable" },
  safe: { title: "保底志愿", tag: "保底", className: "safe" },
};

function formToPayload() {
  const data = new FormData(form);
  return {
    score: data.get("score"),
    rank: data.get("rank"),
    subject: data.get("subject"),
    gender: data.get("gender"),
    cityPreference: data.get("cityPreference"),
    majorPreference: data.get("majorPreference"),
    budget: data.get("budget"),
    riskPreference: data.get("riskPreference"),
    allowPrivate: data.get("allowPrivate") === "on",
    allowCooperation: data.get("allowCooperation") === "on",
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

function renderTier(key, items) {
  const meta = tierMeta[key];
  if (!items.length) {
    return `
      <section class="tier-section">
        <div class="tier-title"><span class="tag ${meta.className}">${meta.tag}</span><h3>${meta.title}</h3></div>
        <p class="results-empty">当前条件下暂无匹配项，可适当放宽城市、专业或院校类型。</p>
      </section>
    `;
  }

  const rows = items
    .map(
      (item, index) => `
        <tr>
          <td>${index + 1}</td>
          <td><strong>${escapeHtml(item.university)}</strong><br>${escapeHtml(item.city)}</td>
          <td>${escapeHtml(item.major)}</td>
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
              <th>院校/城市</th>
              <th>专业</th>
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
  lines.push(`选科：${data.profile.subject}；专业偏好：${data.profile.majorPreference}；城市偏好：${data.profile.cityPreference || "不限"}`);
  lines.push("");
  for (const key of ["aspire", "stable", "safe"]) {
    const meta = tierMeta[key];
    lines.push(`【${meta.title}】`);
    const items = data.recommendations[key] || [];
    if (!items.length) {
      lines.push("暂无匹配项");
    }
    items.forEach((item, index) => {
      lines.push(`${index + 1}. ${item.university} - ${item.major}（${item.city}），往年最低分 ${item.min_score}，最低位次 ${item.min_rank}`);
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
  formMessage.textContent = "正在生成，请稍等...";
  copyButton.disabled = true;
  try {
    const response = await fetch("/api/recommend", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(formToPayload()),
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || "生成失败，请检查输入。");
    }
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

checkHealth();
