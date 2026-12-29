// Counts how often the paid-link box is seen and clicked (promo.py). Totals only:
// sends the offer, layout and page path, never the calculator numbers in the address.
(function () {
  var box = document.querySelector('[data-paid]');
  if (!box) return;
  // State pages: show the box only while self-employed mode is on.
  var gate = box.closest('[data-self-employed-only]');
  var sw = document.getElementById('is_1099');
  if (gate && sw) {
    var sync = function () { gate.hidden = !sw.checked; };
    sw.addEventListener('change', sync);
    sync();
  }
  if (/[?&]layout=/.test(location.search)) return; // preview: show, don't count
  var sent = {};
  function send(event) {
    if (sent[event] || !navigator.sendBeacon) return;
    sent[event] = true;
    var d = new FormData();
    d.append('offer', box.dataset.paid);
    d.append('layout', box.dataset.layout);
    d.append('page', location.pathname);
    d.append('event', event);
    navigator.sendBeacon('/promo-count', d);
  }
  function clicked(e) { if (e.button < 2 && e.target.closest('a')) { send('view'); send('click'); } }
  box.addEventListener('click', clicked);
  box.addEventListener('auxclick', clicked);
  if (window.IntersectionObserver) {
    var io = new IntersectionObserver(function (es) {
      if (es.some(function (x) { return x.isIntersecting; })) { send('view'); io.disconnect(); }
    }, { threshold: 0.5 });
    io.observe(box);
  }
})();
