/* The power a charge drew at each level of the battery, as one filled line.

   mateChargeBySoc(el, {
     points,        // [[level %, kW], …], in order of level (main.py _power_by_soc)
     label,         // what the picture says to a screen reader
     decimalComma,  // numbers written with a comma, as in band-chart.js
     over,          // the element holding the band chart under this one, if any: both plots then start and end at the
                    // same place, whatever room the scales of that chart take
     onRead(text)   // the reading under the pointer, '' when it leaves
   }) */
(function () {
  function node(tag, attrs, text) {
    var n = document.createElementNS('http://www.w3.org/2000/svg', tag);
    Object.keys(attrs).forEach(function (k) { n.setAttribute(k, attrs[k]); });
    if (text != null) n.textContent = text;
    return n;
  }

  window.mateChargeBySoc = function (el, opts) {
    var P = opts.points, H = 236, TOP = 24, BOTTOM = 24, drawn = '';
    var lo = P[0][0], hi = P[P.length - 1][0];
    var max = mateBandChart.niceScale(0, Math.max.apply(null, P.map(function (p) { return p[1]; })), 4)[1];
    function num(v, dec) {
      var s = String(+v.toFixed(dec));
      return opts.decimalComma ? s.replace('.', ',') : s;
    }

    function draw(width, left, right) {
      var x = function (v) { return left + (v - lo) / (hi - lo) * (width - left - right); };
      var y = function (v) { return TOP + (1 - v / max) * (H - TOP - BOTTOM); };
      var svg = node('svg', { viewBox: '0 0 ' + width + ' ' + H, role: 'img', 'aria-label': opts.label,
                              style: 'display:block;width:100%;height:auto;touch-action:pan-y;font-size:11px;fill:var(--muted)' });
      svg.append(node('rect', { x: left, y: 0, width: width - left - right, height: H - BOTTOM, rx: 4, style: 'fill:var(--inset)' }),
                 node('text', { x: left - 6, y: 11, 'text-anchor': 'end' }, 'kW'));
      [0, max / 2, max].forEach(function (v) {
        svg.append(node('line', { x1: left, x2: width - right, y1: y(v), y2: y(v), style: 'stroke:var(--line)' }),
                   node('text', { x: left - 6, y: y(v) + 4, 'text-anchor': 'end' }, num(v, 1)));
      });
      [lo, (lo + hi) / 2, hi].forEach(function (v, i) {
        svg.append(node('text', { x: x(v), y: H - 6, 'text-anchor': ['start', 'middle', 'end'][i] }, num(v, 1) + '%'));
      });
      var line = P.map(function (p, i) { return (i ? 'L' : 'M') + x(p[0]).toFixed(1) + ' ' + y(p[1]).toFixed(1); }).join('');
      var dot = node('circle', { r: 4, visibility: 'hidden', style: 'fill:var(--amber);stroke:var(--surface);stroke-width:2' });
      svg.append(node('path', { d: line + 'L' + x(hi) + ' ' + y(0) + 'L' + x(lo) + ' ' + y(0) + 'Z', style: 'fill:rgb(var(--amber-rgb) / .12)' }),
                 node('path', { d: line, style: 'fill:none;stroke:var(--amber);stroke-width:2;stroke-linejoin:round' }), dot);
      svg.addEventListener('pointermove', function (e) {
        var box = svg.getBoundingClientRect();
        var at = lo + ((e.clientX - box.left) / box.width * width - left) / (width - left - right) * (hi - lo);
        var p = P.reduce(function (a, b) { return Math.abs(b[0] - at) < Math.abs(a[0] - at) ? b : a; });
        dot.setAttribute('cx', x(p[0])); dot.setAttribute('cy', y(p[1])); dot.setAttribute('visibility', 'visible');
        opts.onRead(num(p[0], 1) + '% · ' + num(p[1], 1) + ' kW');
      });
      svg.addEventListener('pointerleave', function () { dot.setAttribute('visibility', 'hidden'); opts.onRead(''); });
      el.replaceChildren(svg);
    }

    function fit() {
      var box = el.getBoundingClientRect(), width = Math.round(box.width);
      if (width < 100) return;
      var plot = opts.over && opts.over.querySelector('.apexcharts-grid'), p = plot && plot.getBoundingClientRect();
      var left = p && p.width ? Math.max(30, Math.round(p.left - box.left)) : 36;
      var right = p && p.width ? Math.max(0, Math.round(box.right - p.right)) : 8;
      var now = [width, left, right].join();
      if (now !== drawn) { drawn = now; draw(width, left, right); }
    }
    fit();
    new ResizeObserver(function () { fit(); setTimeout(fit, 400); }).observe(el);
    if (opts.over) new MutationObserver(fit).observe(opts.over, { childList: true, subtree: true });
  };
})();
