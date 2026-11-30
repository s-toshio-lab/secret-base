// SILI viewer: Vanilla JS + MapLibre + topojson-client (CDN, no build)
// NOTE(security): CDN scripts pinned (maplibre 4.7.1 / topojson-client 3) without SRI
// to keep single-file static demo portable; versions fixed in index.html.
let map, geoData = null, mode = 'r0';

const COLORS_R = ['#2166ac','#67a9cf','#e0f3f8','#fee08b','#fdae61','#f46d43','#d73027'];
const BREAKS_R = [0.5, 0.8, 1.0, 1.5, 2.5, 5.0];
const COLORS_DR = ['#313695','#74add1','#e0f3f8','#fee08b','#f46d43','#a50026'];
const BREAKS_DR = [-0.3, -0.05, 0.05, 0.3, 1.0];

function fillExpr(prop) {
  if (prop === 'dr') {
    return ['step', ['get','dr'],
      COLORS_DR[0], BREAKS_DR[0], COLORS_DR[1], BREAKS_DR[1], COLORS_DR[2],
      BREAKS_DR[2], COLORS_DR[3], BREAKS_DR[3], COLORS_DR[4], BREAKS_DR[4], COLORS_DR[5]];
  }
  return ['step', ['get', prop],
    COLORS_R[0], BREAKS_R[0], COLORS_R[1], BREAKS_R[1], COLORS_R[2],
    BREAKS_R[2], COLORS_R[3], BREAKS_R[3], COLORS_R[4], BREAKS_R[4], COLORS_R[5], BREAKS_R[5], COLORS_R[6]];
}
const LEGEND = {
  r0: 'r0 現状相対負荷 (R=1.0中央値) — 青緑→白黄→橙赤',
  r1: 'r1 将来相対負荷 — 同上スケール',
  dr: 'dr 悪化差分 (r1-r0) — 青=改善 / 白=横ばい / 赤=悪化'
};

async function load() {
  const res = await fetch('./sili_mesh.topojson');
  const topo = await res.json();
  const objName = Object.keys(topo.objects)[0];
  geoData = topojson.feature(topo, topo.objects[objName]);
  initMap();
}

function initMap() {
  map = new maplibregl.Map({
    container: 'map',
    // 外部タイルに依存しない自立スタイル (demotilesは環境で止まるため不使用)
    style: { version: 8, sources: {}, layers: [
      { id: 'bg', type: 'background', paint: { 'background-color': '#0e1626' } }
    ]},
    center: [137.85, 34.71],
    zoom: 10.5
  });
  map.on('load', () => {
    map.addSource('sili', { type: 'geojson', data: geoData });
    map.addLayer({ id: 'sili-fill', type: 'fill', source: 'sili',
      paint: { 'fill-color': fillExpr(mode), 'fill-opacity': 0.78 } });
    map.addLayer({ id: 'sili-line', type: 'line', source: 'sili',
      paint: { 'line-color': '#0b1220', 'line-width': 0.4, 'line-opacity': 0.5 } });
    const b = new maplibregl.LngLatBounds();
    try {
      const xs = [], ys = [];
      geoData.features.forEach(f => {
        const g = f.geometry;
        const polys = g.type === 'Polygon' ? [g.coordinates] : g.coordinates;
        polys.forEach(rings => {
          rings.forEach(ring => {
            ring.forEach(c => { xs.push(c[0]); ys.push(c[1]); });
          });
        });
      });
      map.fitBounds([[Math.min(...xs), Math.min(...ys)], [Math.max(...xs), Math.max(...ys)]], { padding: 60 });
    } catch(e) { console.warn('fitBounds failed', e); }
    setMode('r0');
    map.on('mousemove', 'sili-fill', showInfo);
    map.on('click', 'sili-fill', showInfo);
  });
}

function showInfo(e) {
  const p = e.features && e.features[0] && e.features[0].properties;
  if (!p) return;
  const el = document.getElementById('info');
  el.innerHTML = `<b>${p.c}</b> R0=${p.r0} / R1=${p.r1} / dR=${p.dr}<br>` +
    `人口 ${p.p0} → ${p.p1}人 / 道路 ${p.l}m<br>` +
    `1人あたり負担倍率: 現状×${p.r0} / 将来×${p.r1}`;
}

function setMode(m) {
  mode = m;
  ['r0','r1','dr'].forEach(k => {
    document.getElementById('b-'+k).classList.toggle('on', k === m);
  });
  var _lg = document.getElementById('legend');
  if (_lg) _lg.textContent = LEGEND[m];
  if (map && map.getLayer('sili-fill')) {
    map.setPaintProperty('sili-fill', 'fill-color', fillExpr(m));
  }
}
['r0','r1','dr'].forEach(k => {
  document.getElementById('b-'+k).addEventListener('click', () => setMode(k));
});
load().catch(err => {
  document.getElementById('info').textContent = '読込失敗: ' + err.message;
});
