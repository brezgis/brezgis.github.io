/* Depth for the cave wall: each drawing drifts a little against the scroll according to its data-depth.
   A drawing passing the middle of the screen is always exactly in its place. */
(function () {
  var wall = document.querySelector('.hole-wall');
  if (!wall || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var imgs = [].slice.call(wall.querySelectorAll('img')), items = [], top = 0, height = 0, queued = false;
  function measure() {
    top = wall.getBoundingClientRect().top + window.scrollY;
    height = wall.offsetHeight;
    items = imgs.map(function (el) {
      return { el: el, mid: el.offsetTop + el.offsetHeight / 2, depth: parseFloat(el.dataset.depth) };
    });
    draw();
  }
  function draw() {
    queued = false;
    var vh = window.innerHeight, centre = window.scrollY + vh / 2 - top;
    if (centre < -vh || centre > height + vh) return;
    items.forEach(function (p) {
      var d = Math.max(-vh, Math.min(vh, p.mid - centre));
      p.el.style.transform = 'translate3d(0,' + (d * p.depth * 0.07).toFixed(1) + 'px,0)';
    });
  }
  window.addEventListener('scroll', function () {
    if (!queued) { queued = true; requestAnimationFrame(draw); }
  }, { passive: true });
  if (window.ResizeObserver) new ResizeObserver(measure).observe(document.body);
  window.addEventListener('load', measure);
  measure();
})();

/* Click to enlarge. The drawings' boxes overlap, so open the one whose ink is closest to the click,
   in its big version. Uses the site's lightbox (build_blog.py), which also handles x, backdrop and Esc. */
(function () {
  var groups = document.querySelectorAll('.hole-wall'), STEP = 4;
  function ink(im) {
    if (im._ink) return im._ink;
    var c = document.createElement('canvas');
    c.width = Math.ceil(im.naturalWidth / STEP); c.height = Math.ceil(im.naturalHeight / STEP);
    var g = c.getContext('2d');
    g.drawImage(im, 0, 0, c.width, c.height);
    var px = g.getImageData(0, 0, c.width, c.height).data, pts = [];
    for (var i = 3; i < px.length; i += 4) if (px[i] > 50) pts.push(((i >> 2) % c.width + 0.5) / c.width, (Math.floor((i >> 2) / c.width) + 0.5) / c.height);
    return (im._ink = pts);
  }
  function pick(imgs, x, y) {
    var best = null, least = Infinity;
    [].forEach.call(imgs, function (im) {
      var r = im.getBoundingClientRect();
      if (!im.naturalWidth || x < r.left || x > r.right || y < r.top || y > r.bottom) return;
      var pts = ink(im);
      for (var i = 0; i < pts.length; i += 2) {
        var dx = r.left + pts[i] * r.width - x, dy = r.top + pts[i + 1] * r.height - y, d = dx * dx + dy * dy;
        if (d < least) { least = d; best = im; }
      }
    });
    return best;
  }
  function enlarge(e) {
    var box = document.querySelector('.lightbox'), im = pick(this.querySelectorAll('img'), e.clientX, e.clientY);
    if (!box || !im) return;
    e.stopPropagation();
    var view = box.querySelector('img'), big = new Image();
    view.src = im.src;
    box.classList.add('open');
    document.body.style.overflow = 'hidden';
    big.onload = function () { if (view.getAttribute('src') === im.src) view.src = big.src; };
    big.src = im.src.replace(/\/cave\/(big\/)?/, '/cave/big/');
  }
  [].forEach.call(groups, function (g) { g.addEventListener('click', enlarge, true); });
  document.addEventListener('click', function (e) {
    if (e.target.matches('.lightbox img')) e.target.parentNode.querySelector('.lightbox-close').click();
  });
})();
