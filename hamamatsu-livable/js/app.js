/* Minimal vanilla-JS lightbox for figure zoom; no external libraries. */
(function () {
  var box = document.getElementById('lightbox');
  var img = document.getElementById('lightbox-img');
  var close = document.getElementById('lightbox-close');
  if (!box || !img || !close) return;
  function open(src, alt) {
    img.src = src;
    img.alt = alt;
    box.hidden = false;
    close.focus();
  }
  function hide() {
    box.hidden = true;
    img.src = '';
    img.alt = '';
  }
  document.querySelectorAll('.zoom-trigger').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var target = btn.querySelector('img');
      if (target) open(target.getAttribute('src'), target.getAttribute('alt'));
    });
  });
  close.addEventListener('click', hide);
  box.addEventListener('click', function (e) {
    if (e.target === box) hide();
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && !box.hidden) hide();
  });
})();

/* Interactive SVG + vanilla JS view (no external libraries / CDN) */
(function () {
  var root = document.getElementById('interactive-view');
  var gallery = document.getElementById('gallery');
  if (!root) return;

  var btnInt = document.getElementById('tab-interactive');
  var btnArc = document.getElementById('tab-archive');
  var map = document.getElementById('mesh-map');
  var bars = document.getElementById('coverage-chart');
  var tip = document.getElementById('mesh-tooltip');
  var detail = document.getElementById('mesh-detail');
  var attrSel = document.getElementById('attr-select');
  var wardSel = document.getElementById('ward-select');
  var chkPrio = document.getElementById('chk-prio');
  var chkSecret = document.getElementById('chk-secret');
  var chkDiff = document.getElementById('chk-diff');
  var NS = 'http://www.w3.org/2000/svg';
  var WARD_NAME = { C: '中央区', H: '浜名区', T: '天竜区', X: '境界外（差分76）' };
  var ATTRS = {
    shop: { idx: 4, max: 5000, label: '買い物', unit: 'm' },
    med: { idx: 5, max: 10000, label: '医療機関', unit: 'm' },
    bus: { idx: 6, max: 5000, label: 'バス停', unit: 'm' },
    station: { idx: 7, max: 10000, label: '駅', unit: 'm' },
    public: { idx: 8, max: 5000, label: '公共施設', unit: 'm' },
    park: { idx: 9, max: 10000, label: '都市公園', unit: 'm' }
  };
  var VIRIDIS = ['#440154', '#3b528b', '#21918c', '#5ec962', '#fde725'];
  var data = null;

  function el(tag, attrs) {
    var n = document.createElementNS(NS, tag);
    Object.keys(attrs || {}).forEach(function (k) { n.setAttribute(k, String(attrs[k])); });
    return n;
  }
  function colorFor(t) {
    t = Math.max(0, Math.min(1, t));
    var p = t * (VIRIDIS.length - 1), i = Math.min(VIRIDIS.length - 2, Math.floor(p));
    var f = p - i;
    var a = VIRIDIS[i].match(/\w\w/g).map(function (h) { return parseInt(h, 16); });
    var b = VIRIDIS[i + 1].match(/\w\w/g).map(function (h) { return parseInt(h, 16); });
    return 'rgb(' + a.map(function (v, j) { return Math.round(v + (b[j] - v) * f); }).join(',') + ')';
  }
  function fmt(v) {
    return v === null || v === undefined ? 'No Data' : Number(v).toLocaleString('ja-JP', { maximumFractionDigits: 2 });
  }

  /* EPSG:6676 (JGD2011 plane rectangular zone VIII) -> lat/lon -> Web Mercator pixels.
     Stored path coordinates are easting,northing in metres. */
  var TILE_Z = 11;
  var projectedPaths = null;
  var mapExtent = null;
  function planeToLatLon(E, N) {
    var a = 6378137.0, f = 1 / 298.257222101, e2 = f * (2 - f), ep2 = e2 / (1 - e2);
    var k0 = 0.9999, lat0 = 36 * Math.PI / 180, lon0 = 138.5 * Math.PI / 180;
    function meridional(phi) {
      return a * ((1 - e2 / 4 - 3 * e2 * e2 / 64 - 5 * Math.pow(e2, 3) / 256) * phi
        - (3 * e2 / 8 + 3 * e2 * e2 / 32 + 45 * Math.pow(e2, 3) / 1024) * Math.sin(2 * phi)
        + (15 * e2 * e2 / 256 + 45 * Math.pow(e2, 3) / 1024) * Math.sin(4 * phi)
        - (35 * Math.pow(e2, 3) / 3072) * Math.sin(6 * phi));
    }
    var M = meridional(lat0) + N / k0;
    var mu = M / (a * (1 - e2 / 4 - 3 * e2 * e2 / 64 - 5 * Math.pow(e2, 3) / 256));
    var e1 = (1 - Math.sqrt(1 - e2)) / (1 + Math.sqrt(1 - e2));
    var fp = mu + (3 * e1 / 2 - 27 * Math.pow(e1, 3) / 32) * Math.sin(2 * mu)
      + (21 * e1 * e1 / 16 - 55 * Math.pow(e1, 4) / 32) * Math.sin(4 * mu)
      + (151 * Math.pow(e1, 3) / 96) * Math.sin(6 * mu)
      + (1097 * Math.pow(e1, 4) / 512) * Math.sin(8 * mu);
    var s = Math.sin(fp), c = Math.cos(fp), t = Math.tan(fp);
    var C = ep2 * c * c, T = t * t;
    var Np = a / Math.sqrt(1 - e2 * s * s);
    var R = a * (1 - e2) / Math.pow(1 - e2 * s * s, 1.5);
    var D = E / (Np * k0);
    var lat = fp - (Np * t / R) * (D * D / 2
      - (5 + 3 * T + 10 * C - 4 * C * C - 9 * ep2) * Math.pow(D, 4) / 24
      + (61 + 90 * T + 298 * C + 45 * T * T - 252 * ep2 - 3 * C * C) * Math.pow(D, 6) / 720);
    var lon = lon0 + (D - (1 + 2 * T + C) * Math.pow(D, 3) / 6
      + (5 - 2 * C + 28 * T - 8 * C * C + 8 * ep2 + 24 * T * T) * Math.pow(D, 5) / 120) / c;
    return [lat * 180 / Math.PI, lon * 180 / Math.PI];
  }
  function projectLatLon(lat, lon) {
    var size = 256 * Math.pow(2, TILE_Z);
    var x = (lon + 180) / 360 * size;
    var sinLat = Math.sin(lat * Math.PI / 180);
    var y = (0.5 - Math.log((1 + sinLat) / (1 - sinLat)) / (4 * Math.PI)) * size;
    return [x, y];
  }
  function meshLatLon(code) {
    var s = String(code);
    var lat = Number(s.slice(0, 2)) * 2 / 3 + Number(s[4]) * 5 / 60 + Number(s[6]) * 30 / 3600;
    var lon = Number(s.slice(2, 4)) + 100 + Number(s[5]) * 7.5 / 60 + Number(s[7]) * 45 / 3600;
    var q = Number(s[8]);
    lat += Math.floor((q - 1) / 2) * 15 / 3600;
    lon += ((q - 1) % 2) * 22.5 / 3600;
    return [lat, lon];
  }
  function prepareProjection() {
    if (projectedPaths) return;
    projectedPaths = [];
    var x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity;
    data.features.forEach(function (f) {
      var ll = meshLatLon(f[0]);
      var corners = [[ll[0], ll[1]], [ll[0] + 15 / 3600, ll[1]],
                     [ll[0] + 15 / 3600, ll[1] + 22.5 / 3600], [ll[0], ll[1] + 22.5 / 3600]];
      var pts = corners.map(function (c) {
        var p = projectLatLon(c[0], c[1]);
        if (p[0] < x0) x0 = p[0]; if (p[0] > x1) x1 = p[0];
        if (p[1] < y0) y0 = p[1]; if (p[1] > y1) y1 = p[1];
        return p[0].toFixed(1) + ',' + p[1].toFixed(1);
      });
      projectedPaths.push('M' + pts.join(' L') + 'Z');
    });
    var pad = 24;
    mapExtent = { x0: x0 - pad, y0: y0 - pad, x1: x1 + pad, y1: y1 + pad };
  }
  function showTip(ev, f) {
    // Safe: all values come from the locally generated audited JSON (numeric / mesh ID / ward label).
    tip.textContent = 'メッシュ ' + f[0] + ' ／ ' + (WARD_NAME[f[1]] || '') + '\n' +
      '2020年人口：' + fmt(f[2]) + '人 ／ 65歳以上：' + fmt(f[3] === null ? null : (f[3] * 100)) + '%\n' +
      '買い物：' + fmt(f[4]) + 'm ／ 医療：' + fmt(f[5]) + 'm ／ バス停：' + fmt(f[6]) + 'm';
    tip.hidden = false;
    var box = root.getBoundingClientRect();
    var x = (ev.clientX || 0) - box.left + 12;
    var y = (ev.clientY || 0) - box.top + 12;
    tip.style.left = Math.max(4, Math.min(x, box.width - Math.min(300, box.width) - 8)) + 'px';
    tip.style.top = Math.max(4, y) + 'px';
  }
  function showDetail(f) {
    var lines = [
      'メッシュID：' + f[0], '区名：' + (WARD_NAME[f[1]] || ''),
      '2020年人口：' + fmt(f[2]) + '人',
      '65歳以上割合：' + (f[3] === null ? 'No Data（e-Stat秘匿合算）' : fmt(f[3] * 100) + '%'),
      '買い物：' + fmt(f[4]) + 'm', '医療機関：' + fmt(f[5]) + 'm',
      'バス停：' + fmt(f[6]) + 'm', '駅：' + fmt(f[7]) + 'm',
      '公共施設：' + fmt(f[8]) + 'm', '都市公園：' + fmt(f[9]) + 'm',
      '重点272：' + (f[10] ? '該当' : '非該当'),
      '境界差分76：' + (f[12] ? '該当' : '非該当'),
      '秘匿合算716：' + (f[11] ? '該当（高齢化率No Data）' : '非該当')
    ];
    while (detail.firstChild) detail.removeChild(detail.firstChild);
    var h = document.createElement('h3');
    h.textContent = '選択メッシュの詳細';
    var ul = document.createElement('ul');
    lines.forEach(function (s) {
      var li = document.createElement('li');
      li.textContent = s;
      ul.appendChild(li);
    });
    detail.appendChild(h);
    detail.appendChild(ul);
  }
  function drawChart() {
    if (!data || !bars) return;
    bars.innerHTML = '';
    var items = [['shopping', 500, '買い物 500m'], ['medical_any', 1000, '医療 1,000m'],
                 ['bus_stop', 500, 'バス停 500m'], ['park_city', 500, '公園 500m']];
    var scopes = ['中央区', '浜名区', '天竜区', '市全体'];
    var W = 600, rowH = 26, H = items.length * (scopes.length * rowH + 18) + 20;
    var svg = el('svg', { viewBox: '0 0 ' + W + ' ' + H, role: 'img',
                          'aria-label': '3区と市全体の生活圏カバー人口比率' });
    var y = 10;
    items.forEach(function (it) {
      var sub = data.coverage.filter(function (r) { return r.domain === it[0] && Number(r.radius_m) === it[1]; });
      var vals = scopes.map(function (s) {
        var r = sub.find(function (x) { return x.scope === s; });
        return { scope: s, pct: r ? Number(r.coverage_rate_pct) : 0, pop: r ? Number(r.population_total) : 0 };
      });
      var city = vals[3].pct;
      svg.appendChild(el('text', { x: 4, y: y + 10, 'font-size': 12, 'font-weight': 'bold' })).textContent = it[2];
      y += 16;
      vals.forEach(function (v, i) {
        var col = colorFor(0.15 + i * 0.26);
        svg.appendChild(el('rect', { x: 0, y: y, width: v.pct * 3.8, height: 16, fill: col }));
        svg.appendChild(el('line', { x1: city * 3.8, y1: y - 2, x2: city * 3.8, y2: y + 18,
                                     stroke: '#333', 'stroke-dasharray': '3,2', 'stroke-width': 1 }));
        var t = el('text', { x: 395, y: y + 12, 'font-size': 10 });
        t.textContent = v.scope + ' ' + v.pct.toFixed(1) + '% (分母 ' + v.pop.toLocaleString('ja-JP') + '人)';
        svg.appendChild(t);
        y += rowH;
      });
      y += 14;
    });
    bars.appendChild(svg);
  }
  function drawMap() {
    if (!data || !map) return;
    prepareProjection();
    var attr = ATTRS[attrSel.value];
    var ward = wardSel.value;
    var showPrio = chkPrio.checked, showSecret = chkSecret.checked, showDiff = chkDiff.checked;
    map.setAttribute('viewBox', mapExtent.x0 + ' ' + mapExtent.y0 + ' ' +
      (mapExtent.x1 - mapExtent.x0) + ' ' + (mapExtent.y1 - mapExtent.y0));
    while (map.firstChild) map.removeChild(map.firstChild);
    /* OpenStreetMap raster tiles as the SVG background. */
    var tileLayer = el('g', { 'aria-hidden': 'true' });
    var tx0 = Math.floor(mapExtent.x0 / 256), tx1 = Math.floor(mapExtent.x1 / 256);
    var ty0 = Math.floor(mapExtent.y0 / 256), ty1 = Math.floor(mapExtent.y1 / 256);
    for (var ty = ty0; ty <= ty1; ty++) {
      for (var tx = tx0; tx <= tx1; tx++) {
        tileLayer.appendChild(el('image', {
          x: tx * 256, y: ty * 256, width: 256, height: 256,
          preserveAspectRatio: 'none',
          href: 'https://tile.openstreetmap.org/' + TILE_Z + '/' + tx + '/' + ty + '.png'
        }));
      }
    }
    map.appendChild(tileLayer);
    var g = el('g');
    data.features.forEach(function (f, i) {
      if (ward !== 'all' && f[1] !== ward) return;
      if (f[10] && !showPrio) return;
      if (f[11] && !showSecret) return;
      if (f[12] && !showDiff) return;
      var v = attr ? f[attr.idx] : null;
      var isNoData = (f[1] === 'X' || v === null);
      var fill = isNoData ? '#8a929c' : (attr ? colorFor(v / attr.max) : '#2c4c6e');
      var p = el('path', { d: projectedPaths[i], fill: fill,
                           'fill-opacity': isNoData ? 0.55 : 0.62,
                           stroke: '#ffffff', 'stroke-opacity': 0.65, 'stroke-width': 0.7 });
      p.addEventListener('mousemove', function (e) { showTip(e, f); });
      p.addEventListener('mouseleave', function () { tip.hidden = true; });
      p.addEventListener('click', function (e) { showDetail(f); showTip(e, f); });
      g.appendChild(p);
    });
    map.appendChild(g);
    tip.hidden = true;
  }
  function setMode(mode) {
    root.hidden = mode !== 'interactive';
    if (gallery) gallery.hidden = mode !== 'archive';
    if (btnInt) btnInt.setAttribute('aria-pressed', String(mode === 'interactive'));
    if (btnArc) btnArc.setAttribute('aria-pressed', String(mode === 'archive'));
  }
  if (btnInt) btnInt.addEventListener('click', function () { setMode('interactive'); });
  if (btnArc) btnArc.addEventListener('click', function () { setMode('archive'); });
  [attrSel, wardSel, chkPrio, chkSecret, chkDiff].forEach(function (c) {
    c.addEventListener('change', drawMap);
  });
  fetch('./data/mesh_interactive.json?v=20261228-2').then(function (r) {
    if (!r.ok) throw new Error('HTTP ' + r.status);
    return r.json();
  }).then(function (j) {
    data = j;
    drawMap();
    drawChart();
  }).catch(function (err) {
    detail.textContent = 'データ読み込み失敗：' + err.message;
  });
  setMode('interactive');
})();

