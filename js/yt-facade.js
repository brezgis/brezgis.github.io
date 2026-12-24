// Click-to-load YouTube: the page shows a thumbnail and play button, and only on click swaps in
// an autoplaying player. Nothing loads from YouTube until then, and the embed starts straight in
// "playing" (in Firefox-based browsers a cued embed can keep its big play button up while playing).
(function () {
  document.querySelectorAll('.yt-facade').forEach(function (a) {
    a.addEventListener('click', function (e) {
      e.preventDefault();
      var f = document.createElement('iframe');
      f.src = 'https://www.youtube-nocookie.com/embed/' + a.dataset.yt + '?autoplay=1&playsinline=1&rel=0';
      f.title = a.dataset.title || 'YouTube video';
      f.allow = 'autoplay; accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share';
      f.referrerPolicy = 'strict-origin-when-cross-origin';
      f.allowFullscreen = true;
      a.replaceWith(f);
      f.focus();
    });
  });
})();
