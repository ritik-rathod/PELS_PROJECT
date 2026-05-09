const API_BASE = "";

const $ = (id) => document.getElementById(id);

const promptInput = $("promptInput");
const evalBtn     = $("evalBtn");
const clearBtn    = $("clearBtn");
const charCount   = $("charCount");
const loaderWrap  = $("loaderWrap");
const resultsWrap = $("resultsWrap");
const modePill    = $("modePill");

const scoreNumber   = $("scoreNumber");
const scoreGrade    = $("scoreGrade");
const scoreDesc     = $("scoreDesc");
const evalModeBadge = $("evalModeBadge");
const donutFill     = $("donutFill");
const dimList       = $("dimList");
const feedbackText  = $("feedbackText");
const improvedText  = $("improvedText");
const copyBtn       = $("copyBtn");

const CIRCUMFERENCE = 2 * Math.PI * 50; // r=50

const DIMENSION_LABELS = {
  clarity:             "Clarity",
  specificity:         "Specificity",
  context_depth:       "Context Depth",
  task_definition:     "Task Definition",
  constraints_quality: "Constraints Quality",
  structure:           "Structure",
};

// ─── Char counter ────────────────────────────────────────
promptInput.addEventListener("input", () => {
  const len = promptInput.value.length;
  charCount.textContent = `${len.toLocaleString()} character${len !== 1 ? "s" : ""}`;
});

// ─── Clear ───────────────────────────────────────────────
clearBtn.addEventListener("click", () => {
  promptInput.value = "";
  charCount.textContent = "0 characters";
  resultsWrap.hidden = true;
  loaderWrap.hidden  = true;
  promptInput.focus();
});

// ─── Evaluate ────────────────────────────────────────────
evalBtn.addEventListener("click", runEvaluation);
promptInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) runEvaluation();
});

async function runEvaluation() {
  const prompt = promptInput.value.trim();
  if (!prompt) {
    shake(promptInput);
    return;
  }

  setLoading(true);

  try {
    const res = await fetch(`${API_BASE}/api/evaluate`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ prompt }),
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || `Server error ${res.status}`);
    }

    const data = await res.json();
    renderResults(data);
  } catch (e) {
    renderError(e.message);
  } finally {
    setLoading(false);
  }
}

// ─── Render ───────────────────────────────────────────────
function renderResults(data) {
  const score     = data.final_score ?? 0;
  const scores    = data.scores ?? {};
  const reasoning = data.reasoning ?? {};
  const mode      = data.mode ?? "FALLBACK";

  // Mode pill
  const isApi = mode === "API";
  modePill.textContent = `● ${mode}`;
  modePill.className = "mode-pill" + (isApi ? " api" : "");

  // Donut
  const pct    = score / 10;
  const offset = CIRCUMFERENCE - pct * CIRCUMFERENCE;
  donutFill.style.strokeDashoffset = String(offset);
  donutFill.style.stroke = scoreColor(score);

  scoreNumber.textContent = score.toFixed(1);
  scoreNumber.style.color = scoreColor(score);

  const { grade, desc } = gradeInfo(score);
  scoreGrade.textContent = grade;
  scoreGrade.style.color = scoreColor(score);
  scoreDesc.textContent  = desc;
  evalModeBadge.textContent = `${mode} MODE`;

  // Dimensions
  dimList.innerHTML = "";
  for (const [key, label] of Object.entries(DIMENSION_LABELS)) {
    const val    = scores[key] ?? 0;
    const reason = reasoning[key] ?? "";
    dimList.appendChild(buildDimRow(label, val, reason));
  }

  // Feedback
  feedbackText.textContent = data.feedback ?? "";

  // Improved prompt
  improvedText.textContent = data.improved_prompt ?? "";

  resultsWrap.hidden = false;
  resultsWrap.scrollIntoView({ behavior: "smooth", block: "start" });

  // Trigger bar animations after paint
  requestAnimationFrame(() => {
    document.querySelectorAll(".dim-bar-fill[data-target]").forEach((el) => {
      el.style.width = el.dataset.target + "%";
    });
  });
}

function buildDimRow(label, val, reason) {
  const pct   = (val / 10) * 100;
  const color = scoreColor(val);

  const row = document.createElement("div");
  row.className = "dim-row";
  row.innerHTML = `
    <div class="dim-header">
      <span class="dim-name">${label}</span>
      <span class="dim-val" style="color:${color}">${val.toFixed(1)}</span>
    </div>
    <div class="dim-bar-track">
      <div class="dim-bar-fill" style="background:${color}; width:0%" data-target="${pct.toFixed(1)}"></div>
    </div>
    ${reason ? `<span class="dim-reason">${escapeHtml(reason)}</span>` : ""}
  `;
  return row;
}

function renderError(msg) {
  resultsWrap.hidden = false;
  dimList.innerHTML       = "";
  feedbackText.textContent  = `⚠ ${msg}`;
  improvedText.textContent  = "";
  scoreNumber.textContent   = "—";
  scoreGrade.textContent    = "Error";
  scoreGrade.style.color    = "var(--poor)";
  scoreDesc.textContent     = "Could not complete evaluation.";
  evalModeBadge.textContent = "ERROR";
}

// ─── Copy button ──────────────────────────────────────────
copyBtn.addEventListener("click", () => {
  const text = improvedText.textContent;
  if (!text) return;
  navigator.clipboard.writeText(text).then(() => {
    copyBtn.textContent = "✓ Copied";
    copyBtn.classList.add("copied");
    setTimeout(() => {
      copyBtn.innerHTML = `
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="9" y="9" width="13" height="13" rx="2" ry="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>
        Copy`;
      copyBtn.classList.remove("copied");
    }, 2000);
  });
});

// ─── Helpers ──────────────────────────────────────────────
function setLoading(on) {
  evalBtn.disabled  = on;
  loaderWrap.hidden  = !on;
  if (on) resultsWrap.hidden = true;
}

function scoreColor(v) {
  if (v >= 7.5) return "var(--good)";
  if (v >= 5.0) return "var(--mid)";
  return "var(--poor)";
}

function gradeInfo(score) {
  if (score >= 9)   return { grade: "Excellent",    desc: "Highly refined. Near-perfect prompt quality." };
  if (score >= 7.5) return { grade: "Good",         desc: "Above average. Minor areas to strengthen." };
  if (score >= 6)   return { grade: "Average",      desc: "Functional but lacking precision and depth." };
  if (score >= 4.5) return { grade: "Weak",         desc: "Needs substantial improvement." };
  return              { grade: "Poor",         desc: "Too vague or incomplete to be reliably useful." };
}

function shake(el) {
  el.style.animation = "none";
  el.getBoundingClientRect();
  el.style.animation = "shake 0.4s ease";
  el.addEventListener("animationend", () => (el.style.animation = ""), { once: true });
}

function escapeHtml(str) {
  return str.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
}

// Check health on load
(async () => {
  try {
    const res = await fetch(`${API_BASE}/api/health`);
    const data = await res.json();
    if (data.mode === "API") {
      modePill.textContent = "● API";
      modePill.classList.add("api");
    }
  } catch (_) { /* noop */ }
})();
