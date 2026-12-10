// Phone-only sticky mini-result bar. Shows the main result while the inputs are on screen
// and the result card has scrolled away. Mirrors live text when data-minibar-source is set;
// otherwise (GET forms) it flags that the number is from the last Update.
(function () {
  var bar = document.querySelector('[data-minibar]');
  var hero = document.querySelector('[data-minibar-hero]');
  if (!bar || !hero || !('IntersectionObserver' in window)) return;
  var form = document.getElementById('calcForm') || document.getElementById('taxForm');
  var heroVisible = true, formVisible = false;
  function update() {
    var show = !heroVisible && formVisible;
    bar.classList.toggle('is-visible', show);
    bar.setAttribute('aria-hidden', show ? 'false' : 'true');
    var btn = bar.querySelector('button');
    if (btn) btn.tabIndex = show ? 0 : -1;
  }
  new IntersectionObserver(function (e) { heroVisible = e[0].isIntersecting; update(); }).observe(hero);
  if (form) {
    new IntersectionObserver(function (e) { formVisible = e[0].isIntersecting; update(); }).observe(form);
  }
  var srcId = bar.getAttribute('data-minibar-source');
  var value = bar.querySelector('.calc-minibar-value');
  if (srcId) {
    var src = document.getElementById(srcId);
    if (src && value) {
      new MutationObserver(function () { value.textContent = src.textContent; })
        .observe(src, { childList: true, characterData: true, subtree: true });
    }
  } else if (form && !form.hasAttribute('data-live')) {
    var hint = bar.querySelector('.calc-minibar-hint');
    form.addEventListener('input', function () {
      if (hint) hint.hidden = false;
      bar.classList.add('is-stale');
    }, { once: true });
  }
})();
