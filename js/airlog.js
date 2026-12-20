/* Flight figure for "Chasing Coincidence": a latency chart and a route map,
   drawn from window.AIRLOG_POST (js/airlog-data.js, built by scripts/make_airlog_data.py). */
(function () {
  var root = document.getElementById("airlog"), D = window.AIRLOG_POST;
  if (!root || !D) return;
  var NS = "http://www.w3.org/2000/svg";
  var BLUE = "#2F6DB0", GREY = "#8A8A8A", GRID = "#E9E7E2", AXIS = "#CFCCC5", LAND = "#E4E2DB", SEA = "#F6F8F9";
  function el(tag, attrs, parent, text) {
    var n = document.createElementNS(NS, tag);
    for (var k in attrs) n.setAttribute(k, attrs[k]);
    if (text != null) n.textContent = text;
    if (parent) parent.appendChild(n);
    return n;
  }
  function pad(n) { return (n < 10 ? "0" : "") + n; }
  function utc(t) { var d = new Date(t * 1000); return pad(d.getUTCHours()) + ":" + pad(d.getUTCMinutes()); }
  function pos(lat, lon) {
    return Math.abs(lat).toFixed(1) + "°" + (lat >= 0 ? "N" : "S") + ", " + Math.abs(lon).toFixed(1) + "°" + (lon < 0 ? "W" : "E");
  }
  var rows = D.rows.map(function (r) { return { t: r[0], s: r[1], lat: r[2], lon: r[3], alt: r[4] }; });
  var chartSvg = root.querySelector(".airlog-chart"), mapSvg = root.querySelector(".airlog-map");
  var tip = root.querySelector(".airlog-tip"), chartPanel = chartSvg.parentNode;
  var mapMark = null, project = null;

  function drawChart() {
    var W = Math.max(280, chartSvg.clientWidth || 700), H = 230, m = { l: 34, r: 10, t: 22, b: 26 };
    chartSvg.innerHTML = "";
    chartSvg.setAttribute("viewBox", "0 0 " + W + " " + H);
    var t0 = rows[0].t, t1 = rows[rows.length - 1].t, ymax = 20;
    var x = function (t) { return m.l + (t - t0) / (t1 - t0) * (W - m.l - m.r); };
    var y = function (v) { return H - m.b - v / ymax * (H - m.t - m.b); };
    [0, 5, 10, 15, 20].forEach(function (v) {
      el("line", { x1: m.l, x2: W - m.r, y1: y(v), y2: y(v), stroke: v ? GRID : AXIS, "stroke-width": 1 }, chartSvg);
      el("text", { x: m.l - 7, y: y(v) + 4, "text-anchor": "end" }, chartSvg, v + (v === 20 ? " s" : ""));
    });
    var step = W < 460 ? 3600 : 1800;
    for (var t = Math.ceil(t0 / step) * step; t <= t1; t += step) {
      el("line", { x1: x(t), x2: x(t), y1: H - m.b, y2: H - m.b + 4, stroke: AXIS }, chartSvg);
      el("text", { x: x(t), y: H - 7, "text-anchor": "middle" }, chartSvg, utc(t) + " UTC");
    }
    // equator marker
    var ex = x(D.equator.t);
    el("line", { x1: ex, x2: ex, y1: m.t - 4, y2: H - m.b, stroke: GREY, "stroke-width": 1, "stroke-dasharray": "3 3" }, chartSvg);
    el("text", { x: ex - 6, y: m.t + 6, "text-anchor": "end", "class": "al-strong" }, chartSvg, "Equator, " + utc(D.equator.t) + " UTC");
    // when the load times fall and stay low (first sample of the sustained drop)
    var SLEEP_T = 1796369368, sx = x(SLEEP_T), sy = m.t + 24;
    el("line", { x1: sx, x2: sx, y1: m.t - 4, y2: H - m.b, stroke: GREY, "stroke-width": 1, "stroke-dasharray": "3 3" }, chartSvg);
    var st = el("text", { x: sx + 6, y: sy, "text-anchor": "start", "class": "al-halo" }, chartSvg);
    (W < 560 ? ["People begin to sleep", "and stop streaming Netflix"]
             : ["People begin to sleep and stop streaming Netflix"]).forEach(function (line, i) {
      el("tspan", { x: sx + 6, dy: i ? "1.2em" : 0 }, st, line);
    });
    // the series; break the line where samples are missing
    var d = "", prev = null;
    rows.forEach(function (r) {
      if (r.s == null) { prev = null; return; }
      d += (prev && r.t - prev.t <= 90 ? "L" : "M") + x(r.t).toFixed(1) + "," + y(Math.min(r.s, ymax)).toFixed(1);
      prev = r;
    });
    el("path", { d: d, fill: "none", stroke: BLUE, "stroke-width": 2, "stroke-linejoin": "round", "stroke-linecap": "round" }, chartSvg);
    // hover layer
    var cross = el("line", { y1: m.t - 4, y2: H - m.b, stroke: "#5C5C5C", "stroke-width": 1, visibility: "hidden" }, chartSvg);
    var dot = el("circle", { r: 4.5, fill: BLUE, stroke: "#fff", "stroke-width": 2, visibility: "hidden" }, chartSvg);
    var hit = el("rect", { x: m.l, y: 0, width: W - m.l - m.r, height: H, fill: "transparent" }, chartSvg);
    function show(ev) {
      var box = chartSvg.getBoundingClientRect(), px = (ev.clientX - box.left) * W / box.width;
      var tt = t0 + (px - m.l) / (W - m.l - m.r) * (t1 - t0), best = rows[0];
      rows.forEach(function (r) { if (Math.abs(r.t - tt) < Math.abs(best.t - tt)) best = r; });
      cross.setAttribute("x1", x(best.t)); cross.setAttribute("x2", x(best.t)); cross.setAttribute("visibility", "visible");
      if (best.s != null) { dot.setAttribute("cx", x(best.t)); dot.setAttribute("cy", y(Math.min(best.s, ymax))); dot.setAttribute("visibility", "visible"); }
      else dot.setAttribute("visibility", "hidden");
      tip.innerHTML = "<b>" + (best.s != null ? best.s.toFixed(1) + " s" : "no answer") + "</b> at " + utc(best.t) + " UTC<br>" +
        pos(best.lat, best.lon) + " · " + best.alt.toLocaleString("en-US") + " ft";
      tip.style.visibility = "visible";
      var pb = chartPanel.getBoundingClientRect(), tw = tip.offsetWidth;
      var left = ev.clientX - pb.left + 14; if (left + tw > pb.width - 6) left = ev.clientX - pb.left - tw - 14;
      tip.style.left = Math.max(6, left) + "px"; tip.style.top = (box.top - pb.top + m.t + 18) + "px";
      if (mapMark && project) { var p = project(best.lon < 0 ? best.lon + 360 : best.lon, best.lat); mapMark.setAttribute("cx", p[0]); mapMark.setAttribute("cy", p[1]); mapMark.setAttribute("visibility", "visible"); }
    }
    function hide() { cross.setAttribute("visibility", "hidden"); dot.setAttribute("visibility", "hidden"); tip.style.visibility = "hidden"; if (mapMark) mapMark.setAttribute("visibility", "hidden"); }
    hit.addEventListener("pointermove", show); hit.addEventListener("pointerdown", show); hit.addEventListener("pointerleave", hide);
  }

  function drawMap() {
    var w = D.window, W = Math.max(280, mapSvg.clientWidth || 700), H = Math.round(W * (w[3] - w[2]) / (w[1] - w[0]));
    mapSvg.innerHTML = "";
    mapSvg.setAttribute("viewBox", "0 0 " + W + " " + H);
    var small = W < 480;
    project = function (lon, lat) { return [(lon - w[0]) / (w[1] - w[0]) * W, (w[3] - lat) / (w[3] - w[2]) * H]; };
    var P = project, line = function (pts) { return pts.map(function (p, i) { var q = P(p[0], p[1]); return (i ? "L" : "M") + q[0].toFixed(1) + "," + q[1].toFixed(1); }).join(""); };
    var id = "airlog-clip";
    var cp = el("clipPath", { id: id }, el("defs", {}, mapSvg)); el("rect", { x: 0, y: 0, width: W, height: H, rx: 6 }, cp);
    var g = el("g", { "clip-path": "url(#" + id + ")" }, mapSvg);
    el("rect", { x: 0, y: 0, width: W, height: H, fill: SEA }, g);
    el("path", { d: D.land.map(function (r) { return line(r) + "Z"; }).join(""), fill: LAND }, g);
    // reference lines
    var eqY = P(0, 0)[1];
    el("line", { x1: 0, x2: W, y1: eqY, y2: eqY, stroke: AXIS, "stroke-width": 1 }, g);
    el("text", { x: 6, y: eqY - 5, "class": "al-faint al-halo" }, g, "Equator");
    D.idl.forEach(function (l) { el("path", { d: line(l), fill: "none", stroke: AXIS, "stroke-width": 1 }, g); });
    var il = P(180, 30);
    el("text", { x: il[0] + 5, y: il[1], "class": "al-faint al-halo" }, g, small ? "Date Line" : "International Date Line");
    // legs that were not logged
    D.est.forEach(function (leg) { el("path", { d: line(leg), fill: "none", stroke: GREY, "stroke-width": 1.5, "stroke-dasharray": "1.5 4.5", "stroke-linecap": "round" }, g); });
    // the logged stretch
    el("path", { d: line(rows.map(function (r) { return [r.lon < 0 ? r.lon + 360 : r.lon, r.lat]; })), fill: "none", stroke: "#fff", "stroke-width": 6, "stroke-linecap": "round" }, g);
    el("path", { d: line(rows.map(function (r) { return [r.lon < 0 ? r.lon + 360 : r.lon, r.lat]; })), fill: "none", stroke: BLUE, "stroke-width": 3, "stroke-linecap": "round" }, g);
    // crossings
    var e = P(D.equator.lon + 360, 0);
    el("circle", { cx: e[0], cy: e[1], r: 5, fill: "#fff", stroke: BLUE, "stroke-width": 2 }, g);
    el("text", { x: e[0] + 9, y: e[1] - 8, "class": "al-strong al-halo" }, g, small ? "Equator, " + utc(D.equator.t) : "Crossed the equator, " + utc(D.equator.t) + " UTC");
    if (D.dateline) {
      var dl = P(D.dateline.lon, D.dateline.lat);
      el("circle", { cx: dl[0], cy: dl[1], r: 5, fill: "#fff", stroke: GREY, "stroke-width": 2 }, g);
      el("text", { x: dl[0] + 9, y: dl[1] - 7, "class": "al-halo" }, g, small ? "Date line (est.)" : "Date line crossing (estimated)");
    }
    // cities
    D.cities.forEach(function (c) {
      var p = P(c.lon, c.lat), below = c.name === "Auckland" || c.name === "Sydney";
      el("circle", { cx: p[0], cy: p[1], r: 3.5, fill: "#2D2D2D", stroke: "#fff", "stroke-width": 1.5 }, g);
      el("text", { x: below ? p[0] : p[0] + (c.side === "l" ? -7 : 7), y: below ? p[1] + 16 : p[1] + (c.name === "Boston" ? -6 : 4),
        "text-anchor": below ? "middle" : c.side === "l" ? "end" : (c.name === "Boston" ? "end" : "start"), "class": "al-strong al-halo" }, g, c.name);
    });
    mapMark = el("circle", { r: 6, fill: BLUE, stroke: "#fff", "stroke-width": 2, visibility: "hidden" }, g);
    el("rect", { x: 0.5, y: 0.5, width: W - 1, height: H - 1, rx: 6, fill: "none", stroke: "#E2E0DB" }, mapSvg);
  }

  function draw() { drawMap(); drawChart(); }
  draw();
  var lastW = root.clientWidth;
  if (window.ResizeObserver) new ResizeObserver(function () { if (root.clientWidth !== lastW) { lastW = root.clientWidth; draw(); } }).observe(root);
})();
