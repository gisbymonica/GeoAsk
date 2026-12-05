let currentPlan;
const $ = (x) => document.getElementById(x),
  label = (x) =>
    x.replaceAll("_", " ").replace(/\b\w/g, (c) => c.toUpperCase());
document
  .querySelectorAll("[data-q]")
  .forEach((b) => (b.onclick = () => ($("query").value = b.dataset.q)));
async function boot() {
  try {
    const [h, c] = await Promise.all([
      fetch("/api/health").then((r) => r.json()),
      fetch("/api/capabilities").then((r) => r.json()),
    ]);
    $("system").textContent =
      `Backend ${h.status} | Spatial ${h.spatial_engine} | Planner ${c.llm_provider}`;
  } catch {
    $("system").textContent = "Backend unavailable";
  }
}
boot();
function renderPlan(d) {
  const p = d.plan;
  currentPlan = d;
  $("planout").innerHTML =
    `<p><b>${d.metadata.mode === "live" ? "Live planner" : "Deterministic fallback"}</b> | ${d.metadata.actual_provider}${d.metadata.model ? " / " + d.metadata.model : ""}</p><p>${p.objective}</p><ol>${p.tools.map((t) => `<li>${label(t.tool_id)}</li>`).join("")}</ol><p>${p.unsupported_requests.length ? "Unsupported: " + p.unsupported_requests.join(", ") : ""}</p><p>${p.warnings.join(" ")}</p>`;
  $("execute").disabled = !p.tools.length;
  $("status").textContent =
    "3. Plan validated - waiting for human confirmation";
}
$("plan").onclick = async () => {
  const r = await fetch("/api/plan", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query: $("query").value }),
  });
  const d = await r.json();
  if (!r.ok) {
    $("status").textContent = d.detail?.detail || "Planning failed";
    return;
  }
  renderPlan(d);
};
function renderResults(d, cached = false) {
  const s = d.summary || {};
  $("status").textContent = cached
    ? "Cached demonstration outputs"
    : "7. Report generated";
  $("kpis").innerHTML = Object.entries(s)
    .filter(([k]) =>
      [
        "affected_wards",
        "estimated_exposed_population",
        "affected_facilities",
        "critical_facilities",
        "eligible_shelter_candidates",
        "overall_reliability",
      ].includes(k),
    )
    .map(([k, v]) => `<div class="kpi">${label(k)}<b>${v}</b></div>`)
    .join("");
  const dims = d.reliability?.dimensions || [];
  $("reliability").innerHTML =
    `<b>Overall: ${d.reliability?.overall || s.overall_reliability || "N/A"}</b><ul>${dims.map((x) => `<li>${label(x.dimension || x.name)}: ${x.rating}</li>`).join("")}</ul>`;
  $("evidence").innerHTML = (d.evidence_trace || [])
    .map(
      (x) =>
        `<p><b>${label(x.tool_id)}</b><br><small>${x.method?.operation || x.operations || ""}</small></p>`,
    )
    .join("");
  Object.entries(d.artifacts || {})
    .filter(([k]) => !["report", "manifest"].includes(k))
    .forEach(([k, u]) => addLayer(u, k, k));
  if (d.artifacts?.report) {
    $("report").href = d.artifacts.report;
    $("report").textContent = "Open district flood-impact report";
  }
}
$("execute").onclick = async () => {
  $("status").textContent = "5. Spatial analysis executed";
  const r = await fetch("/api/execute", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ plan: currentPlan }),
  });
  const d = await r.json();
  if (!r.ok) {
    $("status").textContent = d.detail?.detail || "Execution failed";
    return;
  }
  renderResults(d);
};
$("demo").onclick = async () => {
  const r = await fetch("/api/demo");
  const d = await r.json();
  if (!r.ok) {
    $("status").textContent = "Cached demo unavailable";
    return;
  }
  renderResults(d, true);
};
