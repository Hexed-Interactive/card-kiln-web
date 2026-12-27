(function () {
  var d = document.getElementById('viewer');
  if (!d || !d.showModal) return;
  var img = document.getElementById('viewer-img');
  var cap = document.getElementById('viewer-cap');
  document.querySelectorAll('button[data-full]').forEach(function (b) {
    b.addEventListener('click', function () {
      img.src = b.dataset.full;
      img.alt = b.dataset.cap;
      cap.textContent = b.dataset.cap;
      d.showModal();
    });
  });
  document.getElementById('viewer-close').addEventListener('click', function () { d.close(); });
  d.addEventListener('click', function (e) { if (e.target === d) d.close(); });
})();

// The trailer plays in its place; nothing comes from YouTube before that.
(function () {
  var link = document.querySelector('a[data-video]');
  if (!link || location.protocol === 'file:') return;
  link.addEventListener('click', function (e) {
    if (e.ctrlKey || e.metaKey || e.shiftKey) return;
    e.preventDefault();
    var box = document.createElement('div');
    box.className = link.className;
    var player = document.createElement('iframe');
    player.src = 'https://www.youtube-nocookie.com/embed/' + link.dataset.video + '?autoplay=1&rel=0';
    player.title = 'Card Kiln trailer';
    player.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
    player.allowFullscreen = true;
    player.referrerPolicy = 'strict-origin-when-cross-origin';
    box.appendChild(player);
    link.replaceWith(box);
    player.focus();
  });
})();
