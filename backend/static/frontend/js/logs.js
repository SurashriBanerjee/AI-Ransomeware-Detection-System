// backend/static/frontend/js/logs.js

const LOGS_API = "/api/logs/?limit=50";
const POLL_MS = 3000;

// Escape HTML to avoid XSS / broken table rendering
function esc(s) {
  return String(s ?? "").replace(/[&<>"']/g, (c) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;"
  }[c]));
}

async function fetchLogs() {
  const r = await fetch(LOGS_API, {
    headers: { "Accept": "application/json" }
  });

  if (!r.ok) throw new Error(`Logs API error: HTTP ${r.status}`);
  return await r.json();
}

function renderLogs(logs, total) {
  const body = document.getElementById("logBody");
  const totalEl = document.getElementById("logsTotal");

  if (totalEl) totalEl.textContent = String(total ?? (logs ? logs.length : 0));
  if (!body) return;

  if (!logs || logs.length === 0) {
    body.innerHTML = `<tr><td colspan="4" class="muted">No logs yet.</td></tr>`;
    return;
  }

  body.innerHTML = logs.map((l) => `
    <tr>
      <td>${esc(l.timestamp)}</td>
      <td>${esc(l.filename)}</td>
      <td>${esc(l.event)}</td>
      <td>${esc(l.process)}</td>
    </tr>
  `).join("");
}

async function tick() {
  try {
    const data = await fetchLogs();
    renderLogs(data.logs || [], data.count || 0);
  } catch (e) {
    console.error("Logs fetch failed:", e);
    const body = document.getElementById("logBody");
    if (body) {
      body.innerHTML = `<tr><td colspan="4" class="muted">Backend not reachable / API error.</td></tr>`;
    }
  }
}

document.addEventListener("DOMContentLoaded", () => {
  tick();
  setInterval(tick, POLL_MS);
});
