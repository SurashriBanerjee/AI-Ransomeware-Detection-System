// backend/static/frontend/js/system.js

(function () {
  const API_URL = "/api/system-status/"; // IMPORTANT: hyphen + trailing slash

  const elOverallText = document.getElementById("overallText");
  const elOverallBadge = document.getElementById("overallBadge");

  const elDbText = document.getElementById("dbText");
  const elDbBadge = document.getElementById("dbBadge");

  const elDetText = document.getElementById("detText");
  const elDetBadge = document.getElementById("detBadge");

  const elAlertsText = document.getElementById("alertsText");
  const elAlertsBadge = document.getElementById("alertsBadge");

  const elLastActivity = document.getElementById("lastActivity");
  const elServerTime = document.getElementById("serverTime");

  function setBadge(badgeEl, ok, labelOk = "RUNNING", labelBad = "DOWN") {
    if (!badgeEl) return;

    badgeEl.textContent = ok ? labelOk : labelBad;
    badgeEl.classList.remove("badge-ok", "badge-bad", "badge-warn");

    if (ok === null || ok === undefined) {
      badgeEl.classList.add("badge-warn");
      badgeEl.textContent = "N/A";
      return;
    }

    badgeEl.classList.add(ok ? "badge-ok" : "badge-bad");
  }

  function fmtTime(iso) {
    if (!iso) return "—";
    const d = new Date(iso);
    if (Number.isNaN(d.getTime())) return iso;
    return d.toLocaleString();
  }

  async function fetchAndRender() {
    try {
      const res = await fetch(API_URL, { cache: "no-store" });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();

      // Overall
      if (elOverallText) elOverallText.textContent = data.overall || "—";
      if (elOverallBadge) {
        // Overall is OK or DEGRADED
        elOverallBadge.classList.remove("badge-ok", "badge-bad", "badge-warn");
        if (data.overall === "OK") elOverallBadge.classList.add("badge-ok");
        else elOverallBadge.classList.add("badge-warn");
        elOverallBadge.textContent = data.overall === "OK" ? "HEALTHY" : "CHECK";
      }

      // DB
      const dbOk = data?.db?.ok ?? null;
      if (elDbText) elDbText.textContent = dbOk === null ? "—" : (dbOk ? "Connected" : "Error");
      setBadge(elDbBadge, dbOk, "RUNNING", "DOWN");

      // Detection agent
      const detOk = data?.agents?.detection?.ok ?? null;
      if (elDetText) elDetText.textContent = detOk === null ? "—" : (detOk ? "Running" : "Not active");
      setBadge(elDetBadge, detOk, "RUNNING", "DOWN");

      // Alerts system
      const alertsOk = data?.agents?.alerts?.ok ?? null;
      if (elAlertsText) {
        elAlertsText.textContent =
          alertsOk === null ? "Not installed" : (alertsOk ? "Available" : "Error");
      }
      // If not installed, show N/A
      if (alertsOk === null) setBadge(elAlertsBadge, null);
      else setBadge(elAlertsBadge, alertsOk, "RUNNING", "DOWN");

      // Times
      if (elLastActivity) elLastActivity.textContent = fmtTime(data?.agents?.detection?.last_activity);
      if (elServerTime) elServerTime.textContent = fmtTime(data?.server_time);
    } catch (err) {
      // If fetch fails, show degraded and mark services down
      if (elOverallText) elOverallText.textContent = "DEGRADED";
      if (elOverallBadge) {
        elOverallBadge.classList.remove("badge-ok", "badge-warn");
        elOverallBadge.classList.add("badge-bad");
        elOverallBadge.textContent = "DOWN";
      }
      setBadge(elDbBadge, false);
      setBadge(elDetBadge, false);
      setBadge(elAlertsBadge, false);

      if (elDbText) elDbText.textContent = "—";
      if (elDetText) elDetText.textContent = "—";
      if (elAlertsText) elAlertsText.textContent = "—";
      if (elLastActivity) elLastActivity.textContent = "—";
      if (elServerTime) elServerTime.textContent = "—";

      console.error("System status update failed:", err);
    }
  }

  // First paint + poll every 3 seconds
  fetchAndRender();
  setInterval(fetchAndRender, 3000);
})();
