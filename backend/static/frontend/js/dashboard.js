// backend/static/frontend/js/dashboard.js (FINAL)

const STATUS_API = "/api/status/";
const ALERTS_API = "/api/alerts/";
const POLL_MS = 3000;

// DOM
const circle = document.getElementById("riskCircle");
const text = document.getElementById("riskText");
const score = document.getElementById("riskScore");

const badge =
  document.getElementById("alertCountBadge") ||
  document.getElementById("alertCount");

let labels = [];
let series = [];

let lastMaxAlertId = 0;
let initializedAlerts = false;

// -------------------- SOUND --------------------
function playAlertSound() {
  try {
    const ctx = new (window.AudioContext || window.webkitAudioContext)();
    const o = ctx.createOscillator();
    const g = ctx.createGain();
    o.type = "sine";
    o.frequency.value = 880;
    g.gain.value = 0.08;
    o.connect(g);
    g.connect(ctx.destination);
    o.start();
    setTimeout(() => {
      o.stop();
      ctx.close();
    }, 200);
  } catch (e) {}
}

// -------------------- RISK UI --------------------
function levelFromRisk(r) {
  if (r >= 80) return ["CRITICAL", "attack"];
  if (r >= 40) return ["SUSPICIOUS", "suspicious"];
  return ["SAFE", "safe"];
}

function applyRiskUI(riskValue) {
  if (!score || !text || !circle) return;

  score.innerText = String(riskValue);

  const [label, cls] = levelFromRisk(riskValue);
  text.innerText = label;

  circle.classList.remove("safe", "suspicious", "attack");
  circle.classList.add(cls);
}

// -------------------- CHART --------------------
let chart = null;

function ensureChart() {
  if (chart) return chart;
  if (typeof Chart === "undefined") return null;

  const canvas = document.getElementById("activityChart");
  if (!canvas) return null;

  chart = new Chart(canvas, {
    type: "line",
    data: {
      labels,
      datasets: [{ data: series, fill: true, pointRadius: 0 }]
    },
    options: {
      responsive: true,
      animation: false,
      plugins: { legend: { display: false } },
      scales: { x: { display: false }, y: { beginAtZero: true } }
    }
  });

  return chart;
}

function pushChartPoint(value) {
  const ch = ensureChart();
  if (!ch) return;

  labels.push("");
  series.push(value);

  if (labels.length > 30) {
    labels.shift();
    series.shift();
  }

  ch.update();
}

// -------------------- FETCH --------------------
async function fetchJSON(url) {
  const r = await fetch(url, { headers: { Accept: "application/json" } });
  if (!r.ok) throw new Error(`HTTP ${r.status} - ${url}`);
  return r.json();
}

// -------------------- STATUS --------------------
async function refreshStatus() {
  const d = await fetchJSON(STATUS_API);

  const risk = Number(d?.risk ?? 0);
  const modified = Number(d?.modified ?? 0);
  const renamed = Number(d?.renamed ?? 0);
  const proc = Number(d?.proc ?? 0);

  applyRiskUI(risk);

  const activity = modified + renamed + (proc * 3);
  pushChartPoint(activity);
}

// -------------------- ALERTS COUNT + SOUND --------------------
async function refreshAlertsCountAndSound() {
  const d = await fetchJSON(ALERTS_API);

  const count = Number(d?.count ?? 0);
  const alerts = d?.alerts ?? [];

  if (badge) {
    badge.innerText = String(count);
    badge.style.display = "inline-block";
  }

  const maxId = alerts.reduce((m, a) => Math.max(m, a.id || 0), 0);

  if (!initializedAlerts) {
    lastMaxAlertId = maxId;
    initializedAlerts = true;
    return;
  }

  if (maxId > lastMaxAlertId) {
    playAlertSound();
    lastMaxAlertId = maxId;
  }
}

// -------------------- LOOP --------------------
async function tick() {
  try {
    await Promise.all([refreshStatus(), refreshAlertsCountAndSound()]);
  } catch (e) {
    console.error("Dashboard update failed:", e);
  }
}

document.addEventListener("DOMContentLoaded", () => {
  tick();
  setInterval(tick, POLL_MS);
});
