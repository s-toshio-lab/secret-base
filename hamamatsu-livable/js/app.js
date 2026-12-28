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
  function flipPath(s) {
    return s.replace(/(-?\d+),(-?\d+)/g, function (m, x, y) { return x + ',' + (-Number(y)); });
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
    var attr = ATTRS[attrSel.value];
    var ward = wardSel.value;
    var showPrio = chkPrio.checked, showSecret = chkSecret.checked, showDiff = chkDiff.checked;
    var xs = [], ys = [];
    data.features.forEach(function (f) {
      var pairs = f[13].match(/-?\d+,-?\d+/g) || [];
      pairs.forEach(function (p) { var q = p.split(','); xs.push(Number(q[0])); ys.push(-Number(q[1])); });
    });
    var x0 = Math.min.apply(null, xs), x1 = Math.max.apply(null, xs);
    var y0 = Math.min.apply(null, ys), y1 = Math.max.apply(null, ys);
    map.setAttribute('viewBox', (x0 - 2000) + ' ' + (y0 - 2000) + ' ' + (x1 - x0 + 4000) + ' ' + (y1 - y0 + 4000));
    while (map.firstChild) map.removeChild(map.firstChild);
    var defs = el('defs');
    var pat = el('pattern', { id: 'nodata-hatch', width: 8, height: 8, patternUnits: 'userSpaceOnUse',
                              patternTransform: 'rotate(45)' });
    pat.appendChild(el('rect', { width: 8, height: 8, fill: '#e4e7ea' }));
    pat.appendChild(el('line', { x1: 0, y1: 0, x2: 0, y2: 8, stroke: '#9aa3ad', 'stroke-width': 2 }));
    defs.appendChild(pat);
    map.appendChild(defs);
    var g = el('g');
    data.features.forEach(function (f) {
      if (ward !== 'all' && f[1] !== ward) return;
      if (f[10] && !showPrio) return;
      if (f[11] && !showSecret) return;
      if (f[12] && !showDiff) return;
      var v = attr ? f[attr.idx] : null;
      var fill = (f[1] === 'X' || v === null) ? 'url(#nodata-hatch)'
               : (attr ? colorFor(v / attr.max) : '#2c4c6e');
      var p = el('path', { d: flipPath(f[13]), fill: fill, stroke: '#ffffff', 'stroke-width': 12 });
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

