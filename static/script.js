const analyzeBtn = document.getElementById("analyze-btn");
const jobDescriptionEl = document.getElementById("job-description");
const resumeTextEl = document.getElementById("resume-text");
const errorMessageEl = document.getElementById("error-message");
const resultsEl = document.getElementById("results");

const scoreNumberEl = document.getElementById("score-number");
const stampVerdictEl = document.getElementById("stamp-verdict");
const scoreStampEl = document.getElementById("score-stamp");
const summaryTextEl = document.getElementById("summary-text");
const matchedListEl = document.getElementById("matched-list");
const missingListEl = document.getElementById("missing-list");
const gapsListEl = document.getElementById("gaps-list");
const strengthsListEl = document.getElementById("strengths-list");

function verdictLabel(score) {
  if (score >= 80) return "STRONG MATCH";
  if (score >= 60) return "WORTH A SHOT";
  if (score >= 40) return "NEEDS WORK";
  return "WEAK MATCH";
}

function verdictColor(score) {
  if (score >= 80) return "#3D6B4F";
  if (score >= 60) return "#C89B3C";
  return "#B3432B";
}

function clearChildren(el) {
  while (el.firstChild) el.removeChild(el.firstChild);
}

function renderChipList(el, items) {
  clearChildren(el);
  (items || []).forEach((item) => {
    const li = document.createElement("li");
    li.textContent = item;
    el.appendChild(li);
  });
}

function renderGaps(items) {
  clearChildren(gapsListEl);
  (items || []).forEach((gap) => {
    const li = document.createElement("li");

    const issue = document.createElement("p");
    issue.className = "note-issue";
    issue.textContent = gap.issue || "";

    const suggestion = document.createElement("p");
    suggestion.className = "note-suggestion";
    suggestion.textContent = gap.suggestion || "";

    li.appendChild(issue);
    li.appendChild(suggestion);
    gapsListEl.appendChild(li);
  });
}

function renderStrengths(items) {
  clearChildren(strengthsListEl);
  (items || []).forEach((item) => {
    const li = document.createElement("li");
    li.textContent = item;
    strengthsListEl.appendChild(li);
  });
}

function showError(message) {
  errorMessageEl.textContent = message;
  errorMessageEl.hidden = false;
}

function hideError() {
  errorMessageEl.hidden = true;
}

async function runAnalysis() {
  const job_description = jobDescriptionEl.value.trim();
  const resume_text = resumeTextEl.value.trim();

  hideError();

  if (!job_description || !resume_text) {
    showError("Paste both a job description and your resume text before running the markup.");
    return;
  }

  analyzeBtn.disabled = true;
  analyzeBtn.querySelector(".pen-button-label").textContent = "Marking up…";

  try {
    const res = await fetch("/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ job_description, resume_text }),
    });

    const data = await res.json();

    if (!res.ok) {
      throw new Error(data.error || "Something went wrong.");
    }

    const score = Math.max(0, Math.min(100, Math.round(data.match_score ?? 0)));
    scoreNumberEl.textContent = score;
    stampVerdictEl.textContent = verdictLabel(score);
    const color = verdictColor(score);
    scoreStampEl.style.borderColor = color;
    scoreStampEl.style.color = color;

    summaryTextEl.textContent = data.summary || "—";
    renderChipList(matchedListEl, data.matched_keywords);
    renderChipList(missingListEl, data.missing_keywords);
    renderGaps(data.gaps);
    renderStrengths(data.strengths);

    resultsEl.hidden = false;
    resultsEl.scrollIntoView({ behavior: "smooth", block: "start" });
  } catch (err) {
    showError(err.message || "Something went wrong. Check the server logs.");
  } finally {
    analyzeBtn.disabled = false;
    analyzeBtn.querySelector(".pen-button-label").textContent = "Mark it up";
  }
}

analyzeBtn.addEventListener("click", runAnalysis);