/* Burleson Welding And Fabrication — progressive enhancement only.
   Every page works with JavaScript disabled; this file adds the mobile nav,
   the gallery lightbox and inline form validation messaging. */
(function () {
  "use strict";

  /* ---------------------------------------------------------- mobile nav */
  var burger = document.querySelector("[data-nav-burger]");
  var nav = document.getElementById("primary-nav");

  if (burger && nav) {
    burger.addEventListener("click", function () {
      var open = nav.getAttribute("data-open") === "true";
      nav.setAttribute("data-open", String(!open));
      burger.setAttribute("aria-expanded", String(!open));
    });
  }

  /* Submenu toggles: hover opens them on desktop, click everywhere else. */
  Array.prototype.forEach.call(document.querySelectorAll("[data-submenu-toggle]"), function (btn) {
    btn.addEventListener("click", function () {
      var open = btn.getAttribute("aria-expanded") === "true";
      Array.prototype.forEach.call(document.querySelectorAll("[data-submenu-toggle]"), function (other) {
        if (other !== btn) other.setAttribute("aria-expanded", "false");
      });
      btn.setAttribute("aria-expanded", String(!open));
    });
  });

  document.addEventListener("click", function (e) {
    if (!e.target.closest(".nav__item--has-menu")) {
      Array.prototype.forEach.call(document.querySelectorAll("[data-submenu-toggle]"), function (btn) {
        btn.setAttribute("aria-expanded", "false");
      });
    }
  });

  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape") return;
    Array.prototype.forEach.call(document.querySelectorAll("[data-submenu-toggle]"), function (btn) {
      btn.setAttribute("aria-expanded", "false");
    });
    if (nav && nav.getAttribute("data-open") === "true") {
      nav.setAttribute("data-open", "false");
      if (burger) { burger.setAttribute("aria-expanded", "false"); burger.focus(); }
    }
  });

  /* ------------------------------------------------------------ gallery */
  var items = Array.prototype.slice.call(document.querySelectorAll("[data-lightbox]"));
  if (items.length) {
    var box = document.createElement("div");
    box.className = "lightbox";
    box.setAttribute("role", "dialog");
    box.setAttribute("aria-modal", "true");
    box.setAttribute("aria-label", "Project photo viewer");
    box.innerHTML =
      '<button class="lightbox__close" type="button" aria-label="Close photo viewer">' +
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12"/></svg></button>' +
      '<button class="lightbox__nav lightbox__nav--prev" type="button" aria-label="Previous photo">' +
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="m15 18-6-6 6-6"/></svg></button>' +
      '<button class="lightbox__nav lightbox__nav--next" type="button" aria-label="Next photo">' +
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="m9 18 6-6-6-6"/></svg></button>' +
      '<figure class="lightbox__fig"><img alt=""><figcaption class="lightbox__cap"></figcaption></figure>';
    document.body.appendChild(box);

    var bImg = box.querySelector("img");
    var bCap = box.querySelector(".lightbox__cap");
    var index = 0;
    var showToken = 0;
    var lastFocused = null;

    function fullSrc(el) {
      return el.getAttribute("data-full") || el.querySelector("img").src;
    }

    function show(i) {
      index = (i + items.length) % items.length;
      var el = items[index];
      var full = fullSrc(el);
      var cap = el.getAttribute("data-caption") || el.querySelector("img").alt || "";

      /* Decode before swapping, otherwise the previous photo stays on screen
         under the new caption while the next one downloads. */
      var next = new Image();
      var token = ++showToken;
      bImg.style.opacity = ".35";
      next.onload = next.onerror = function () {
        if (token !== showToken) return;   /* a newer click won the race */
        bImg.src = full;
        bImg.alt = cap;
        bCap.textContent = cap;
        bImg.style.opacity = "1";
        /* warm the neighbours so the next click is instant */
        [items[(index + 1) % items.length], items[(index - 1 + items.length) % items.length]]
          .forEach(function (n) { new Image().src = fullSrc(n); });
      };
      next.src = full;
    }

    function open(i) {
      lastFocused = document.activeElement;
      show(i);
      box.classList.add("is-open");
      document.documentElement.style.overflow = "hidden";
      box.querySelector(".lightbox__close").focus();
    }

    function close() {
      box.classList.remove("is-open");
      document.documentElement.style.overflow = "";
      if (lastFocused) lastFocused.focus();
    }

    items.forEach(function (el, i) {
      el.addEventListener("click", function (e) { e.preventDefault(); open(i); });
    });
    box.querySelector(".lightbox__close").addEventListener("click", close);
    box.querySelector(".lightbox__nav--prev").addEventListener("click", function () { show(index - 1); });
    box.querySelector(".lightbox__nav--next").addEventListener("click", function () { show(index + 1); });
    box.addEventListener("click", function (e) { if (e.target === box) close(); });

    document.addEventListener("keydown", function (e) {
      if (!box.classList.contains("is-open")) return;
      if (e.key === "Escape") close();
      if (e.key === "ArrowLeft") show(index - 1);
      if (e.key === "ArrowRight") show(index + 1);
      if (e.key === "Tab") {
        /* keep focus inside the dialog */
        var focusables = box.querySelectorAll("button");
        var first = focusables[0];
        var last = focusables[focusables.length - 1];
        if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
      }
    });
  }

  /* ----------------------------------------- quote form: prefill service */
  var serviceField = document.querySelector('select[name="service"]');
  if (serviceField) {
    var want = new URLSearchParams(window.location.search).get("service");
    if (want) {
      Array.prototype.forEach.call(serviceField.options, function (opt) {
        if (opt.value.toLowerCase() === want.toLowerCase()) serviceField.value = opt.value;
      });
    }
  }

  /* --------------------------------------------- current year in footer */
  Array.prototype.forEach.call(document.querySelectorAll("[data-year]"), function (el) {
    el.textContent = String(new Date().getFullYear());
  });
})();
