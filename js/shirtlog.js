/* "Did anyone go to brezgis.com?" figure for "Chasing Coincidence": every visit
   from Sydney during NeurIPS week, from a Google Analytics export (hour buckets,
   converted from the property's US Eastern time to Sydney time, AEDT = UTC+11). */
(function () {
  var root = document.getElementById("shirtlog");
  if (!root) return;
  var NS = "http://www.w3.org/2000/svg";
  var BLUE = "#2F6DB0", AMBER = "#C47A2C", GRID = "#E9E7E2", AXIS = "#CFCCC5", BAND = "#F3E3B0";
  function el(tag, attrs, parent, text) {
    var n = document.createElementNS(NS, tag);
    for (var k in attrs) n.setAttribute(k, attrs[k]);
    if (text != null) n.textContent = text;
    if (parent) parent.appendChild(n);
    return n;
  }
  // hours since Wed Dec 9, 18:00 Sydney time
  // Wed Dec 9, 10 pm (just before the first visit) to the end of Fri Dec 18
  var T0 = 4, T1 = (19 - 9) * 24 - 18;
  function h(day, hour) { return (day - 9) * 24 + hour - 18; }
  var HOME = "Home page", ACC = "Accepted to NeurReps 2026",
      PAPER = "Language Organizes Color Geometry…", PIL = "Pilgrimage and Precipitation";
  // me: from Sydney, Safari on an iPhone. somebody: from elsewhere, on a desktop
  // (the Singapore desktop-Chrome visits are crawler traffic and left out)
  var ME = { tag: "probably me", col: BLUE }, SB = { tag: "maybe somebody?", col: AMBER };
  var visits = [
    { t: h(10, 1),  who: ME, when: "Thu Dec 10, 1–2 am",        where: "Sydney · Safari, iPhone",   pages: [HOME] },
    { t: h(10, 19), who: ME, when: "Thu Dec 10, 7–8 pm",        where: "Sydney · Safari, iPhone",   pages: [HOME] },
    { t: h(10, 22), who: ME, when: "Thu Dec 10, 10–11 pm",      where: "Sydney · Safari, iPhone",   pages: [HOME, ACC, PAPER, PIL] },
    { t: h(12, 0),  who: ME, when: "Sat Dec 12, midnight–1 am", where: "Sydney · Safari, iPhone",   pages: [HOME, ACC] },
    { t: h(12, 13), who: SB, when: "Sat Dec 12, 1–2 pm",        where: "Singapore · Safari, Mac",   pages: [HOME], side: "right" },
    { t: h(14, 6),  who: SB, when: "Mon Dec 14, 6–7 am",        where: "Troy, USA · Chrome, desktop", pages: [HOME, PAPER] }
  ];
  var poster = { a: h(11, 12.5), b: h(11, 13.5) };
  var svg = root.querySelector("svg"), tip = root.querySelector(".airlog-tip"), panel = svg.parentNode;

  function draw() {
    var W = Math.max(280, svg.clientWidth || 700), H = 250, m = { l: 26, r: 12, t: 14, b: 40 };
    var narrow = W < 560;
    svg.innerHTML = "";
    svg.setAttribute("viewBox", "0 0 " + W + " " + H);
    var YMAX = 4.8;
    var x = function (t) { return m.l + (t - T0) / (T1 - T0) * (W - m.l - m.r); };
    var y = function (v) { return H - m.b - v / YMAX * (H - m.t - m.b); };
    [0, 1, 2, 3, 4].forEach(function (v) {
      el("line", { x1: m.l, x2: W - m.r, y1: y(v), y2: y(v), stroke: v ? GRID : AXIS, "stroke-width": 1 }, svg);
      el("text", { x: m.l - 8, y: y(v) + 4, "text-anchor": "end" }, svg, v);
    });
    // a tick at each midnight, the day's name at noon
    var DAYS = ["Thu", "Fri", "Sat", "Sun", "Mon", "Tue", "Wed", "Thu", "Fri"];
    for (var dd = 10; dd <= 19; dd++) {
      var mx = x(h(dd, 0));
      el("line", { x1: mx, x2: mx, y1: H - m.b, y2: H - m.b + 5, stroke: AXIS }, svg);
      if (dd <= 18) {
        var lab = narrow ? String(dd) : DAYS[dd - 10] + " " + dd;
        el("text", { x: x(h(dd, 12)), y: H - m.b + 18, "text-anchor": "middle" }, svg, lab);
      }
    }
    el("text", { x: W - m.r, y: H - 4, "text-anchor": "end", "class": "al-faint" }, svg, "December, Sydney time");
    el("text", { x: (x(h(15, 0)) + x(h(19, 0))) / 2, y: y(1.2), "text-anchor": "middle", "class": "al-strong" }, svg, "Nobody.");
    // the poster session
    var pa = x(poster.a), pb = x(poster.b);
    el("rect", { x: pa, y: m.t, width: Math.max(4, pb - pa), height: y(0) - m.t, fill: BAND, rx: 2 }, svg);
    var lx = pb + 6, anchor = "start";
    el("text", { x: lx, y: y(4.3), "text-anchor": anchor, "class": "al-strong al-halo" }, svg, "Poster session,");
    el("text", { x: lx, y: y(4.3) + 15, "text-anchor": anchor, "class": "al-strong al-halo" }, svg, "wearing the shirt:");
    el("text", { x: lx, y: y(4.3) + 30, "text-anchor": anchor, "class": "al-strong al-halo" }, svg, "0 visits");
    // visits: one lollipop per hour, height = pages viewed
    var hits = [], tags = [];
    visits.forEach(function (v, i) {
      var cx = x(v.t + 0.5), cy = y(v.pages.length);
      el("line", { x1: cx, x2: cx, y1: y(0), y2: cy, stroke: v.who.col, "stroke-width": 2 }, svg);
      el("circle", { cx: cx, cy: cy, r: 5, fill: v.who.col, stroke: "#fff", "stroke-width": 2 }, svg);
      // tag goes to the left when the next lollipop is close (or for the tall
      // one, which sits next to the poster label)
      var next = visits[i + 1];
      hits.push({ v: v, cx: cx, cy: cy });
      if (next && x(next.t + 0.5) - cx < 20) return;   // shares the next one's tag
      var TW = v.who === ME ? 68 : 98;
      if (v.side === "right") {
        el("text", { x: cx + 9, y: cy + 4, "text-anchor": "start", "class": "al-halo" }, svg, v.who.tag);
        return;
      }
      var left = (v.pages.length >= 4 || (next && next.who === v.who && x(next.t + 0.5) - cx < 75)) && cx - 9 - TW >= m.l + 4;
      var tx0 = left ? cx - 9 - TW : cx - TW / 2, ty = left ? cy + 4 : cy - 10;
      // if this tag would run into the previous one, lift the previous one clear
      var prev = tags[tags.length - 1];
      if (prev && tx0 < prev.x1 + 4 && Math.abs(ty - prev.y) < 22) {
        prev.node.setAttribute("y", prev.y - 20);
      }
      var node = el("text", { x: left ? cx - 9 : cx, y: ty, "text-anchor": left ? "end" : "middle", "class": "al-halo" }, svg, v.who.tag);
      tags.push({ node: node, x1: tx0 + TW, y: ty });
    });
    var ring = el("circle", { r: 8, fill: "none", stroke: BLUE, "stroke-width": 2, visibility: "hidden" }, svg);
    var hit = el("rect", { x: 0, y: 0, width: W, height: H, fill: "transparent" }, svg);
    function show(ev) {
      var box = svg.getBoundingClientRect(), px = (ev.clientX - box.left) * W / box.width;
      var best = null, bd = 1e9;
      hits.forEach(function (o) { var d = Math.abs(o.cx - px); if (d < bd) { bd = d; best = o; } });
      var inBand = px >= pa - 8 && px <= pb + 8;
      if (inBand) {
        ring.setAttribute("visibility", "hidden");
        tip.innerHTML = "<b>Fri Dec 11, 12:30–1:30 pm</b><br>Poster session. Nobody.";
      } else if (best && bd < 22) {
        ring.setAttribute("cx", best.cx); ring.setAttribute("cy", best.cy); ring.setAttribute("stroke", best.v.who.col); ring.setAttribute("visibility", "visible");
        tip.innerHTML = "<b>" + best.v.when + "</b><br>" + best.v.where + "<br>" + best.v.pages.join("<br>");
      } else { hide(); return; }
      tip.style.visibility = "visible";
      var pbx = panel.getBoundingClientRect(), tw = tip.offsetWidth;
      var left = ev.clientX - pbx.left + 14; if (left + tw > pbx.width - 6) left = ev.clientX - pbx.left - tw - 14;
      tip.style.left = Math.max(6, left) + "px"; tip.style.top = (box.top - pbx.top + 16) + "px";
    }
    function hide() { ring.setAttribute("visibility", "hidden"); tip.style.visibility = "hidden"; }
    hit.addEventListener("pointermove", show);
    hit.addEventListener("pointerdown", show);
    hit.addEventListener("pointerleave", hide);
  }
  draw();
  var rt; window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(draw, 120); });
})();
