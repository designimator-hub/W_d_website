/*!
 * WRIGHT DESIGN llc — site behaviour
 * No dependencies, no network calls, no cookies, no storage.
 * Loaded with `defer` from an external file so that the CSP can stay at
 * script-src 'self' with no 'unsafe-inline'.
 */
(function () {
  'use strict';

  var root = document.documentElement;
  root.classList.add('js');

  /* ----------------------------------------------------------------------
   * Mobile navigation
   * -------------------------------------------------------------------- */
  function initNav() {
    var toggle = document.querySelector('.nav-toggle');
    var nav = document.getElementById('site-nav');
    if (!toggle || !nav) return;

    function setOpen(open) {
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      nav.classList.toggle('is-open', open);
    }

    toggle.addEventListener('click', function () {
      setOpen(toggle.getAttribute('aria-expanded') !== 'true');
    });

    // Close on navigation, on Escape, and when the layout returns to desktop.
    nav.addEventListener('click', function (e) {
      if (e.target.closest('a')) setOpen(false);
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') {
        setOpen(false);
        toggle.focus();
      }
    });

    var mq = window.matchMedia('(min-width: 861px)');
    var onChange = function (e) { if (e.matches) setOpen(false); };
    if (mq.addEventListener) mq.addEventListener('change', onChange);
    else if (mq.addListener) mq.addListener(onChange);
  }

  /* ----------------------------------------------------------------------
   * Header shadow once the page is scrolled
   * -------------------------------------------------------------------- */
  function initHeader() {
    var header = document.querySelector('.site-header');
    if (!header) return;
    var ticking = false;

    function update() {
      header.classList.toggle('is-stuck', window.scrollY > 8);
      ticking = false;
    }
    window.addEventListener('scroll', function () {
      if (!ticking) { ticking = true; window.requestAnimationFrame(update); }
    }, { passive: true });
    update();
  }

  /* ----------------------------------------------------------------------
   * Image loading state
   * `.media` shows a CSS placeholder until its <img> actually decodes, so the
   * page reads as finished before the photography is dropped in — and the
   * placeholder removes itself the moment a real file exists at that path.
   * -------------------------------------------------------------------- */
  function initMedia() {
    var figures = document.querySelectorAll('.media');
    Array.prototype.forEach.call(figures, function (fig) {
      var img = fig.querySelector('img');
      if (!img) return;
      var done = function () { fig.classList.add('is-loaded'); };
      if (img.complete && img.naturalWidth > 0) done();
      else img.addEventListener('load', done);
      // On error the placeholder simply stays visible.
      img.addEventListener('error', function () { fig.classList.remove('is-loaded'); });
    });
  }

  /* ----------------------------------------------------------------------
   * Scroll reveal
   * -------------------------------------------------------------------- */
  function initReveal() {
    var items = document.querySelectorAll('.reveal');
    if (!items.length) return;

    var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (reduced || !('IntersectionObserver' in window)) {
      Array.prototype.forEach.call(items, function (el) { el.classList.add('is-in'); });
      return;
    }

    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        entry.target.classList.add('is-in');
        io.unobserve(entry.target);
      });
    }, { rootMargin: '0px 0px -12% 0px', threshold: 0.08 });

    Array.prototype.forEach.call(items, function (el, i) {
      el.style.transitionDelay = Math.min(i % 6, 5) * 60 + 'ms';
      io.observe(el);
    });
  }

  /* ----------------------------------------------------------------------
   * Works filter — progressive enhancement over a plain, complete list
   * -------------------------------------------------------------------- */
  function initFilters() {
    var bar = document.querySelector('.filters');
    var grid = document.querySelector('[data-filterable]');
    if (!bar || !grid) return;

    var buttons = bar.querySelectorAll('.filter');
    var cards = grid.querySelectorAll('[data-cat]');
    var live = document.getElementById('filter-status');

    bar.hidden = false;

    bar.addEventListener('click', function (e) {
      var btn = e.target.closest('.filter');
      if (!btn) return;
      var want = btn.getAttribute('data-filter');
      var shown = 0;

      Array.prototype.forEach.call(buttons, function (b) {
        b.setAttribute('aria-pressed', b === btn ? 'true' : 'false');
      });

      Array.prototype.forEach.call(cards, function (card) {
        var match = want === 'all' || card.getAttribute('data-cat') === want;
        card.hidden = !match;
        if (match) shown++;
      });

      if (live) live.textContent = shown + '件の実績を表示しています。';
    });
  }

  /* ----------------------------------------------------------------------
   * Contact form: client-side guard rails only.
   * Real validation and abuse control happen server-side — never trust this.
   * -------------------------------------------------------------------- */
  function initForm() {
    var form = document.querySelector('form[data-guard]');
    if (!form) return;

    // Stamp render time; the server rejects submissions that arrive too fast
    // for a human to have filled the form in.
    var ts = form.querySelector('input[name="form_ts"]');
    if (ts && !ts.value) ts.value = String(Math.floor(Date.now() / 1000));

    form.addEventListener('submit', function () {
      var btn = form.querySelector('button[type="submit"]');
      if (!btn) return;
      // Block double submits without disabling before the value is serialised.
      window.setTimeout(function () {
        btn.disabled = true;
        btn.textContent = btn.getAttribute('data-sending') || '送信中…';
      }, 0);
    });
  }

  function init() {
    initNav();
    initHeader();
    initMedia();
    initReveal();
    initFilters();
    initForm();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
