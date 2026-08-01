let currentPlan;
const $ = (id) => document.getElementById(id);
const label = (x) =>
  x.replaceAll("_", " ").replace(/\b\w/g, (c) => c.toUpperCase());
document
  .querySelectorAll("[data-example]")
  .forEach((b) => (b.onclick = () => ($("query").value = b.dataset.example)));
async function status() {
  try {
    const [h, c] = await Promise.all([
      fetch("/api/health").then((r) => r.json()),
      fetch("/api/capabilities").then((r) => r.json()),
    ]);
    $("system").textContent =
      `Backend: ${h.status} | Spatial engine: ${h.spatial_engine} | Planning: ${c.llm_provider === "fallback" ? "deterministic offline" : c.llm_provider}`;
  } catch {
    $("system").textContent = "Backend unavailable";
  }
}
status();
function planView(d) {
  return `<div class="flow-objective"><b>Objective</b><br>${d.objective}</div><ol class="flow-steps">${d.steps.map((s, i) => `<li><b>${i + 1}. ${label(s.tool_id)}</b><br><small>Uses: ${s.datasets.length ? s.datasets.map(label).join(", ") : "outputs from previous steps"}</small></li>`).join("")}</ol>`;
}
function notesView(d) {
  const rows = [
    ...(d.assumptions || []).map((x) => `<li><b>Assumption:</b> ${x}</li>`),
    ...(d.missing_information || []).map(
      (x) => `<li><b>Needs confirmation:</b> ${x}</li>`,
    ),
    ...(d.warnings || []).map((x) => `<li><b>Warning:</b> ${x}</li>`),
  ];
  return rows.length
    ? `<ul class="plain-list">${rows.join("")}</ul>`
    : "No additional assumptions or warnings.";
}
$("plan").onclick = async () => {
  let hazardGeojson;
  const raw = $("hazardGeojson").value.trim();
  if (raw) {
    try {
      hazardGeojson = JSON.parse(raw);
    } catch {
      $("status").textContent = "Flood extent must be valid GeoJSON.";
      return;
    }
  }
  $("status").textContent = "2. Generating allowlisted plan...";
  const r = await fetch("/api/plan", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      query: $("query").value,
      incident_id: "sample_flood_extent",
      hazard_geojson: hazardGeojson,
    }),
  });
  const d = await r.json();
  if (!r.ok) {
    $("status").textContent = d.detail || "Plan failed";
    return;
  }
  currentPlan = d;
  $("planout").innerHTML = planView(d);
  $("notes").innerHTML = notesView(d);
  $("execute").disabled = false;
  $("status").textContent =
    "3. Plan validated - waiting for human confirmation";
};
function evidenceView(d) {
  const dimensions = d.reliability.dimensions
    .map(
      (x) =>
        `<li><b>${label(x.name)}</b><span>${x.rating} (${x.score}/100)</span><br><small>${x.reason}</small></li>`,
    )
    .join("");
  const trace = d.evidence_trace
    .map(
      (x) =>
        `<li><b>${label(x.tool_id)}</b><span>${x.output_features} features</span><br><small>${x.operations}</small></li>`,
    )
    .join("");
  return `<div class="evidence-overall">Overall reliability: <b>${d.reliability.overall}</b></div><h3>Reliability dimensions</h3><ul class="evidence-list">${dimensions}</ul><h3>Deterministic evidence</h3><ul class="evidence-list">${trace}</ul>`;
}
$("execute").onclick = async () => {
  $("status").textContent = "5. Deterministic spatial tools executing...";
  const r = await fetch("/api/execute", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ plan: currentPlan }),
  });
  const d = await r.json();
  if (!r.ok) {
    $("status").textContent = `Execution failed: ${d.detail}`;
    return;
  }
  $("status").textContent = "7. Outputs validated and report generated";
  const p = d.summary.population_exposure || {},
    f = d.summary.critical_facilities || {},
    h = d.summary.hospital_proximity || {};
  $("kpis").innerHTML =
    `<div class="kpi">Exposed<b>${p.estimated_exposed_population ?? "N/A"}</b></div><div class="kpi">Facilities<b>${Object.values(f.count_by_priority || {}).reduce((a, b) => a + b, 0)}</b></div><div class="kpi">Hospitals near flood<b>${h.near_flood_zone ?? "N/A"}</b></div><div class="kpi">Reliability<b>${d.reliability.overall}</b></div>`;
  $("reliability").innerHTML = evidenceView(d);
  Object.entries(d.artifacts)
    .filter(([k]) => !["report", "manifest"].includes(k))
    .forEach(([k, u]) => addLayer(u, k, k));
  $("report").href = d.artifacts.report;
  $("report").textContent = "Open HTML situation report";
};
