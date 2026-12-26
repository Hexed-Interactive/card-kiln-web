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
