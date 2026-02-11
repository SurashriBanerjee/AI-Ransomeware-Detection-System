// backend/static/frontend/js/alerts.js  (FINAL)

const ALERTS_API = "/api/alerts/";
const CLEAR_API = "/api/alerts/clear/";
const POLL_MS = 3000;

let lastMaxId = 0; // for detecting "new alerts"

// -------------------- SOUND --------------------
function playAlertSound() {
  // WebAudio beep (no external file needed)
  try {
    const ctx = new (window.AudioContext || window.webkitAudioContext)();
    const o = ctx.createOscillator();
    const g = ctx.createGain();

    o.type = "sine";
    o.frequency.value = 880;   // tone
    g.gain.value = 0.08;       // volume

    o.connect(g);
    g.connect(ctx.destination);

    o.start();
    setTimeout(() => {
      o.stop();
      ctx.close();
    }, 200);
  } catch (e) {
    // Some browsers block audio until user interacts – ignore silently
  }
}

// -------------------- UI HELPERS --------------------
function levelClass(level) {
  const L = (level || "SUSPICIOUS").toUpperCase();
  if (L === "SAFE") return "level-SAFE";
  if (L === "CRITICAL") return "level-CRITICAL";
  return "level-SUSPICIOUS";
}

function updateAlertCounter(count) {
  // If you have this badge on dashboard/sidebar, it will update
  const badge = document.getElementById("alertCountBadge");
  if (badge) {
    badge.textContent = String(count ?? 0);
    badge.style.display = "inline-block";
  }
}

// -------------------- RENDER --------------------
function renderAlerts(alerts) {
  const container = document.getElementById("alertsList") || document.getElementById("alerts");
  if (!container) return;

  if (!alerts || alerts.length === 0) {
    container.innerHTML = `<div class="empty">No alerts yet.</div>`;
    return;
  }

  container.innerHTML = alerts
    .map(a => {
      const level = (a.level || "SUSPICIOUS").toUpperCase();
      const msg = a.message || "Alert detected";
      const ts = a.timestamp || "";

      return `
        <div class="alert-item ${levelClass(level)}">
          <div><strong>${level}</strong> — ${msg}</div>
          <div class="alert-meta">${ts}</div>
        </div>
      `;
    })
    .join("");
}

// -------------------- API CALLS --------------------
async function fetchAlerts({ silent = false } = {}) {
  const container = document.getElementById("alertsList") || document.getElementById("alerts");

  try {
    const r = await fetch(ALERTS_API, { headers: { Accept: "application/json" } });
    if (!r.ok) throw new Error("Failed to fetch alerts");

    const data = await r.json();

    const alerts = data.alerts || [];
    const count = data.count ?? alerts.length;

    // Update UI
    renderAlerts(alerts);
    updateAlertCounter(count);

    // Detect if new alert arrived (by max ID)
    const maxId = alerts.reduce((m, x) => Math.max(m, x.id || 0), 0);

    if (!silent && lastMaxId !== 0 && maxId > lastMaxId) {
      playAlertSound();
    }

    // Set initial lastMaxId at first fetch
    if (lastMaxId === 0) lastMaxId = maxId;
    else lastMaxId = Math.max(lastMaxId, maxId);

  } catch (e) {
    console.error("Alert fetch error:", e);
    if (container) {
      container.innerHTML = `<div class="empty">Backend not reachable.</div>`;
    }
  }
}

async function clearAlerts() {
  try {
    const r = await fetch(CLEAR_API, { method: "DELETE" });
    if (!r.ok) throw new Error("Failed to clear alerts");

    lastMaxId = 0; // reset
    await fetchAlerts({ silent: true });
  } catch (e) {
    console.error("Clear alerts error:", e);
    alert("Failed to clear alerts. Check backend /api/alerts/clear/");
  }
}

// -------------------- INIT --------------------
document.addEventListener("DOMContentLoaded", async () => {
  const clearBtn = document.getElementById("clearAlertsBtn");
  if (clearBtn) clearBtn.addEventListener("click", clearAlerts);

  // initial load
  await fetchAlerts({ silent: true });

  // realtime polling
  setInterval(() => fetchAlerts(), POLL_MS);
});
