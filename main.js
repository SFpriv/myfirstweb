/* Hobbies — theme, scroll-driven motion, progressive images.
   No dependencies. One scroll listener, one rAF loop, no layout
   reads inside it (offsets are cached and re-measured on resize). */

(function () {
  'use strict';

  var root  = document.documentElement;
  var calm  = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var MAX_SHIFT = 0.06;   /* keep parallax inside .shot__par's -7% inset */

  /* ── Theme ─────────────────────────────────────────── */

  var toggle = document.getElementById('theme-toggle');
  var systemDark = window.matchMedia('(prefers-color-scheme: dark)');

  function activeTheme() {
    return root.getAttribute('data-theme') || (systemDark.matches ? 'dark' : 'light');
  }

  function syncToggle() {
    if (toggle) toggle.setAttribute('aria-pressed', String(activeTheme() === 'dark'));
  }

  if (toggle) {
    toggle.addEventListener('click', function () {
      var next = activeTheme() === 'dark' ? 'light' : 'dark';
      root.setAttribute('data-theme', next);
      try { localStorage.setItem('theme', next); } catch (e) {}
      syncToggle();
    });
  }

  /* Follow the system only while the user hasn't chosen for themselves. */
  systemDark.addEventListener('change', function () {
    if (!root.getAttribute('data-theme')) syncToggle();
  });
  syncToggle();

  /* ── Progressive images ────────────────────────────── */
  /* Each <img> fades in over its blurred base64 placeholder.
     On error we still reveal, so nothing stays invisible.   */

  Array.prototype.forEach.call(document.querySelectorAll('.shot img'), function (img) {
    var shot = img.closest('.shot');
    if (!shot) return;
    var ready = function () { shot.classList.add('is-ready'); };
    if (img.complete && img.naturalWidth) ready();
    else {
      img.addEventListener('load', ready, { once: true });
      img.addEventListener('error', ready, { once: true });
    }
  });

  /* ── Reveals ───────────────────────────────────────── */

  var targets = document.querySelectorAll('.reveal, .shot');

  if (calm || !('IntersectionObserver' in window)) {
    Array.prototype.forEach.call(targets, function (el) { el.classList.add('is-in'); });
  } else {
    var watcher = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        entry.target.classList.add('is-in');
        watcher.unobserve(entry.target);
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -6% 0px' });

    Array.prototype.forEach.call(targets, function (el) { watcher.observe(el); });
  }

  /* ── Travelling specular highlight ─────────────────── */
  /* A highlight that never moves is what gives away painted-on glass.
     Pointer position drives it where there's a pointer; otherwise scroll
     does, so it still lives on a phone. Only a CSS variable feeding
     background-position changes — no layout, no backdrop re-sample. */

  var specFromPointer = false;
  var pendingSpec = null;
  var specQueued = false;

  function flushSpec() {
    specQueued = false;
    if (pendingSpec === null) return;
    root.style.setProperty('--spec', pendingSpec.toFixed(3));
    pendingSpec = null;
  }

  if (!calm) {
    window.addEventListener('pointermove', function (e) {
      specFromPointer = true;
      pendingSpec = Math.max(0, Math.min(1, e.clientX / window.innerWidth));
      if (!specQueued) { specQueued = true; requestAnimationFrame(flushSpec); }
    }, { passive: true });
  }

  /* ── True lensing, Chromium only ───────────────────── */
  /* Opt in from JS rather than @supports: Safari reports url() as a
     supported backdrop-filter value but won't apply the SVG filter to a
     backdrop, so an @supports block would replace the working blur with
     nothing. Verified capability + Chromium engine, or we leave it be. */

  try {
    var canLens = window.CSS && CSS.supports('backdrop-filter', 'url(#glass-lens)');
    var brands = (navigator.userAgentData && navigator.userAgentData.brands) || [];
    var isChromium = brands.some(function (b) { return b.brand === 'Chromium'; })
                     || (!!window.chrome && !/apple/i.test(navigator.vendor || ''));
    if (canLens && isChromium && !calm) root.classList.add('lensing');
  } catch (e) { /* enhancement only — never block the page for it */ }

  /* ── Scroll: progress bar, nav state, parallax ─────── */

  var bar  = document.getElementById('progress-bar');
  var nav  = document.querySelector('.nav');
  var pars = [];

  /* Scoped to main: if this ever matched an ancestor of the nav, the nav
     would sample its own tone and latch. */
  var toneZones = [];
  Array.prototype.forEach.call(document.querySelectorAll('main [data-tone]'), function (el) {
    toneZones.push({ el: el, tone: el.getAttribute('data-tone'), top: 0, bottom: 0 });
  });

  if (!calm) {
    pars = Array.prototype.map.call(
      document.querySelectorAll('.shot__par'),
      function (el) {
        return {
          el: el,
          box: el.parentElement,
          amt: MAX_SHIFT * (parseFloat(el.getAttribute('data-par')) || 0.5),
          top: 0,
          h: 0
        };
      }
    );
  }

  function measure() {
    var y = window.scrollY || window.pageYOffset;
    pars.forEach(function (o) {
      var r = o.box.getBoundingClientRect();
      o.top = r.top + y;
      o.h = r.height;
    });
    toneZones.forEach(function (z) {
      var r = z.el.getBoundingClientRect();
      z.top = r.top + y;
      z.bottom = z.top + r.height;
    });
  }

  var ticking = false;

  function frame() {
    ticking = false;
    var y = window.scrollY || window.pageYOffset;
    var vh = window.innerHeight;

    if (bar) {
      var span = document.body.scrollHeight - vh;
      bar.style.transform = 'scaleX(' + (span > 0 ? Math.min(y / span, 1) : 0) + ')';
    }

    if (nav) {
      nav.classList.toggle('is-solid', y > vh * 0.7);

      /* Which zone sits under the bar's middle right now. */
      var probe = y + 30;
      var tone = '';
      for (var i = 0; i < toneZones.length; i++) {
        if (probe >= toneZones[i].top && probe <= toneZones[i].bottom) {
          tone = toneZones[i].tone;
          break;
        }
      }
      nav.classList.toggle('tone-bright', tone === 'bright');
    }

    /* No pointer (touch, or nothing moved yet) — let scrolling carry it. */
    if (!specFromPointer && !calm) {
      var reach = document.body.scrollHeight - vh;
      root.style.setProperty('--spec', (reach > 0 ? Math.min(y / reach, 1) : 0).toFixed(3));
    }

    var mid = y + vh / 2;
    pars.forEach(function (o) {
      if (!o.h) return;
      var d = (mid - (o.top + o.h / 2)) / vh;         /* -1 above, +1 below */
      if (d < -1) d = -1; else if (d > 1) d = 1;
      o.el.style.transform = 'translate3d(0,' + (d * o.h * o.amt).toFixed(2) + 'px,0)';
    });
  }

  function onScroll() {
    if (!ticking) { ticking = true; requestAnimationFrame(frame); }
  }

  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', function () { measure(); onScroll(); });
  window.addEventListener('load', function () { measure(); onScroll(); });

  measure();
  frame();

  /* ── Arrow keys step between hobby pages ───────────── */
  /* The guider's own links are the source of truth, so the page order
     lives in one place and this can't drift out of sync with it. */

  document.addEventListener('keydown', function (e) {
    if (e.metaKey || e.ctrlKey || e.altKey || e.shiftKey) return;

    var t = e.target;
    if (t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))) return;

    var dir = e.key === 'ArrowRight' ? 'next'
            : e.key === 'ArrowLeft'  ? 'prev' : null;
    if (!dir) return;

    var link = document.querySelector('[data-guide="' + dir + '"]');
    if (link) window.location.href = link.href;
  });

  /* ── Footer year ───────────────────────────────────── */

  var year = document.getElementById('year');
  if (year) year.textContent = new Date().getFullYear();
})();
