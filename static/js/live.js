// Live results for the GET calculators (overtime, tips, senior, car loan, Trump account,
// Social Security). The server stays the only place the math runs: on input we fetch the
// same page with the form's query string and swap in its result card (#results, or any
// element with an id and data-live-swap, as on the paycheck pages), its
// math table ([data-live-steps]) and the phone mini-bar text. Without JS the form's
// Calculate button and the server-rendered example still work as before.
(function () {
  var form = document.querySelector('form[data-live]');
  if (!form || !window.fetch || !window.DOMParser || !window.URLSearchParams) return;
  document.documentElement.classList.add('live-calc');
  // Results update on their own, so the Calculate / Update buttons go away.
  form.querySelectorAll('[type=submit]').forEach(function (b) { b.hidden = true; });
  var bar = document.querySelector('[data-minibar]');
  if (bar) {
    bar.querySelectorAll('button, .calc-minibar-hint').forEach(function (el) { el.remove(); });
  }
  var results = document.getElementById('results') || document.querySelector('[data-live-swap]');
  if (results) results.setAttribute('aria-live', 'polite');
  var timer = null, seq = 0;

  function swap(doc, sel) {
    var cur = document.querySelector(sel), next = doc.querySelector(sel);
    if (cur && next) cur.innerHTML = next.innerHTML;
  }

  function run() {
    if (!form.checkValidity()) return;
    var qs = new URLSearchParams(new FormData(form)).toString();
    var url = form.getAttribute('action') + '?' + qs;
    var mine = ++seq;
    if (results) results.classList.add('is-updating');
    fetch(url, { headers: { 'X-Requested-With': 'live' } })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.text(); })
      .then(function (html) {
        if (mine !== seq) return; // a newer request is on its way
        var doc = new DOMParser().parseFromString(html, 'text/html');
        swap(doc, '#results');
        swap(doc, '[data-live-steps]');
        document.querySelectorAll('[data-live-swap][id]').forEach(function (el) {
          swap(doc, '#' + el.id);
        });
        swap(doc, '.calc-minibar-label');
        swap(doc, '.calc-minibar-value');
        try { history.replaceState(null, '', url); } catch (e) { /* ignore */ }
      })
      .catch(function () { /* keep the last good numbers */ })
      .then(function () { if (mine === seq && results) results.classList.remove('is-updating'); });
  }

  function schedule() { clearTimeout(timer); timer = setTimeout(run, 400); }
  form.addEventListener('input', schedule);
  form.addEventListener('change', schedule);
  form.addEventListener('submit', function (e) { e.preventDefault(); clearTimeout(timer); run(); });
})();
