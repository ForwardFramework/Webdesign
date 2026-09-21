/* Fullers Renovations & Contracting — progressive enhancement only.
   Every page works with JavaScript disabled. */
(function () {
  'use strict';

  /* ---- Mobile navigation ------------------------------------------------ */
  var toggle = document.querySelector('.nav-toggle');
  var nav = document.getElementById('primary-nav');
  var scrim = null;

  function closeNav() {
    if (!toggle || !nav) return;
    toggle.setAttribute('aria-expanded', 'false');
    nav.setAttribute('data-open', 'false');
    document.body.removeAttribute('data-nav-open');
    if (scrim) { scrim.remove(); scrim = null; }
  }

  function openNav() {
    toggle.setAttribute('aria-expanded', 'true');
    nav.setAttribute('data-open', 'true');
    document.body.setAttribute('data-nav-open', 'true');
    scrim = document.createElement('div');
    scrim.className = 'nav-scrim';
    scrim.addEventListener('click', closeNav);
    document.body.appendChild(scrim);
  }

  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      if (toggle.getAttribute('aria-expanded') === 'true') { closeNav(); } else { openNav(); }
    });
    var closeButton = nav.querySelector('.nav-close');
    if (closeButton) closeButton.addEventListener('click', closeNav);
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') closeNav();
    });
    window.addEventListener('resize', function () {
      if (window.innerWidth >= 1140) closeNav();
    });
  }

  /* ---- One FAQ open at a time ------------------------------------------- */
  document.querySelectorAll('.faq').forEach(function (group) {
    var items = group.querySelectorAll('details');
    items.forEach(function (item) {
      item.addEventListener('toggle', function () {
        if (!item.open) return;
        items.forEach(function (other) { if (other !== item) other.open = false; });
      });
    });
  });

  /* ---- Prefill the estimate form from a service link -------------------- */
  var params = new URLSearchParams(window.location.search);
  var wanted = params.get('service');
  if (wanted) {
    document.querySelectorAll('select[name="service"]').forEach(function (select) {
      var match = Array.prototype.find.call(select.options, function (option) {
        return option.value.toLowerCase() === wanted.toLowerCase();
      });
      if (match) select.value = match.value;
    });
  }

  /* ---- Current year in the footer --------------------------------------- */
  document.querySelectorAll('[data-year]').forEach(function (el) {
    el.textContent = String(new Date().getFullYear());
  });
})();
