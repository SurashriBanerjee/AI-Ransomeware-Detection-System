// dashboard.js (FINAL)

const circle = document.getElementById("riskCircle");
const text = document.getElementById("riskText");
const score = document.getElementById("riskScore");

let labels = [];
let data = [];

// Chart.js line chart
const chart = new Chart(document.getElementById("activityChart"), {
  type: "line",
  data: {
    labels,
    datasets: [
      {
        data,
        borderColor: "#2bdcff",
        fill: true,
        backgroundColor: "rgba(43,220,255,0.15)",
        pointRadius: 0
      }
    ]
  },
  options: {
    animation: false,
    plugins: { legend: { display: false } },
    scales: {
      x: { display: false },
      y: { beginAtZero: true }
    }
  }
});

// Risk label + color class
function level(r) {
  if (r < 40) return ["SAFE", "safe"];
  if (r < 75) return ["SUSPICIOUS", "suspicious"];
  return ["UNDER ATTACK", "attack"];
}

async function update() {
  try {
    // ✅ getData() comes from api.js
    const d = await getData();

    const riskVal = Number(d.risk) || 0;
    score.innerText = riskVal;

    const [label, cls] = level(riskVal);
    text.innerText = label;

    // Reset class properly (avoid multiple classes stacking)
    circle.classList.remove("safe", "suspicious", "attack");
    circle.classList.add(cls);

    // Activity score for chart (simple weighted sum)
    const modified = Number(d.modified) || 0;
    const renamed = Number(d.renamed) || 0;
    const proc = Number(d.proc) || 0;

    const activity = modified + renamed + (proc * 3);

    labels.push("");
    data.push(activity);

    if (labels.length > 30) {
      labels.shift();
      data.shift();
    }

    chart.update();
  } catch (err) {
    // If anything fails, don't crash UI
    console.error("Dashboard update failed:", err);
  }
}

// Run once immediately, then repeat
update();
setInterval(update, 1000);
