/* Spec v1.2 frontend: no hardcoded place names / years / values. All from JSON. */
const STYLE = {
  new:          { color: "#d62728", fill: "#fc8d62", label: "new（新規高温）" },
  intensifying: { color: "#a50f15", fill: "#fb6a4a", label: "intensifying（激化）" },
  consecutive:  { color: "#e6550d", fill: "#fdae6b", label: "consecutive（連続高温）" },
  diminishing:  { color: "#636363", fill: "#bdbdbd", label: "diminishing（減退）" },
  coldspot:     { color: "#2171b5", fill: "#6baed6", label: "coldspot（低温）" },
  none:         { color: "#969696", fill: "#e5e5e5", label: "none（その他）" }
};
const PATHS = { summary: "./data/summary.json", hotspots: "./data/hotspots.geojson", vectors: "./data/vectors.json" };

let map, geoLayer, vecLayer, SUMMARY, HOTSPOTS, VECTORS;

function kpiCard(label, value) {
  const d = document.createElement("div");
  d.className = "kpi";
  const b = document.createElement("b");
  b.textContent = value;
  const s = document.createElement("span");
  s.textContent = label;
  d.appendChild(b); d.appendChild(s);
  return d;
}
function styleOf(f) {
  const t = f.properties.trend;
  const s = STYLE[t] || STYLE.none;
  const hz = f.properties.hazard_pct >= SUMMARY.overlap_threshold_pct;
  const bold = document.getElementById("t2").checked && hz;
  return { fillColor: s.fill, color: s.color, weight: bold ? 4 : 1, fillOpacity: 0.65, opacity: 1 };
}
function popupOf(p) {
  const d = p.delta >= 0 ? "+" + p.delta : String(p.delta);
  return `<div class="popup"><b>${p.name}</b><br>` +
    `対象指標: ${p.numerator}（直近増減 ${d}）<br>` +
    `平滑化比率: ${Number(p.ebs_rate).toFixed(2)}%<br>` +
    `分類: ${p.trend}（Gi*_z=${Number(p.gi_z).toFixed(2)}）<br>` +
    `ハザード面積率: ${Number(p.hazard_pct).toFixed(1)}%</div>`;
}
function renderLegend() {
  const el = document.getElementById("legend");
  el.innerHTML = "";
  Object.entries(STYLE).forEach(([k, v]) => {
    const row = document.createElement("div");
    const sw = document.createElement("span");
    sw.style.background = v.fill; sw.style.border = "2px solid " + v.color;
    row.appendChild(sw);
    row.appendChild(document.createTextNode(v.label));
    el.appendChild(row);
  });
  const t = document.createElement("div");
  t.textContent = `太枠基準: ハザード面積率 ${Number(SUMMARY.overlap_threshold_pct).toFixed(1)}% 以上`;
  el.appendChild(t);
}
function drawGeo() {
  if (geoLayer) map.removeLayer(geoLayer);
  const onlyHot = document.getElementById("t1").checked;
  const feats = HOTSPOTS.features.filter(f => !onlyHot || ["new", "intensifying"].includes(f.properties.trend));
  geoLayer = L.geoJSON({ type: "FeatureCollection", features: feats }, {
    style: styleOf,
    onEachFeature: (f, l) => l.bindPopup(popupOf(f.properties))
  }).addTo(map);
  map.fitBounds(geoLayer.getBounds());
}
function drawVec() {
  if (vecLayer) map.removeLayer(vecLayer);
  if (!document.getElementById("t3").checked) return;
  vecLayer = L.layerGroup().addTo(map);
  const maxM = Math.max(...VECTORS.map(v => v.moved_mass), 1);
  VECTORS.forEach(v => {
    const w = 1 + 5 * (v.moved_mass / maxM);
    const line = L.polyline([v.from_latlng, v.to_latlng], { weight: w, opacity: 0.8 });
    line.bindTooltip(`#${v.rank} ${v.from_name}→${v.to_name} 移動量${v.moved_mass.toFixed(1)}・${v.distance_km.toFixed(1)}km`);
    line.addTo(vecLayer);
    // arrowhead
    const tip = L.circleMarker(v.to_latlng, { radius: 4 + 3 * (v.moved_mass / maxM) }).bindTooltip(`→ ${v.to_name}`);
    tip.addTo(vecLayer);
  });
}
async function init() {
  map = L.map("map");
  L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 18, attribution: "&copy; OpenStreetMap contributors"
  }).addTo(map);
  const [s, h, v] = await Promise.all([
    fetch(PATHS.summary).then(r => r.json()),
    fetch(PATHS.hotspots).then(r => r.json()),
    fetch(PATHS.vectors).then(r => r.json())
  ]);
  SUMMARY = s; HOTSPOTS = h; VECTORS = v;
  document.getElementById("title").textContent = `空間統計（${s.period_label}・${s.metric_label}）`;
  document.getElementById("meta").textContent =
    `地区数 ${s.n_districts}・z_crit ${Number(s.z_crit).toFixed(2)}・投影 ${s.proj_crs}`;
  const k = document.getElementById("kpis");
  k.appendChild(kpiCard("期間", s.period_label));
  k.appendChild(kpiCard("指標", s.metric_label));
  k.appendChild(kpiCard("new", s.new_count));
  k.appendChild(kpiCard("intensifying", s.intensifying_count));
  k.appendChild(kpiCard("Wasserstein移動 (km)", Number(s.wasserstein_shift_km).toFixed(3)));
  k.appendChild(kpiCard("重複リスク地区", s.overlap_risk_count));
  renderLegend();
  drawGeo(); drawVec();
  ["t1", "t2", "t3"].forEach(id => document.getElementById(id).addEventListener("change", () => { drawGeo(); drawVec(); }));
}
init();
