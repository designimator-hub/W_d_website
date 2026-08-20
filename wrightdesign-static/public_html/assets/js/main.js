/*!
 * WRIGHT DESIGN llc — site behaviour
 * No dependencies, no network calls, no cookies, no storage.
 * Loaded with `defer` from an external file so the CSP can stay at
 * script-src 'self' with no 'unsafe-inline'.
 */
(function () {
  'use strict';

  document.documentElement.classList.add('js');

  /* ----------------------------------------------------------------------
   * Mobile navigation
   * -------------------------------------------------------------------- */
  function initNav() {
    var toggle = document.querySelector('.nav-toggle');
    var panel = document.getElementById('header-right');
    if (!toggle || !panel) return;

    function setOpen(open) {
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      panel.classList.toggle('is-open', open);
    }

    toggle.addEventListener('click', function () {
      setOpen(toggle.getAttribute('aria-expanded') !== 'true');
    });

    panel.addEventListener('click', function (e) {
      if (e.target.closest('a')) setOpen(false);
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') {
        setOpen(false);
        toggle.focus();
      }
    });

    var mq = window.matchMedia('(min-width: 901px)');
    var onChange = function (e) { if (e.matches) setOpen(false); };
    if (mq.addEventListener) mq.addEventListener('change', onChange);
    else if (mq.addListener) mq.addListener(onChange);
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
      var done = function () {
        if (img.naturalWidth > 0) fig.classList.add('is-loaded');
      };
      if (img.complete) done();
      else img.addEventListener('load', done);
      img.addEventListener('error', function () { fig.classList.remove('is-loaded'); });
    });
  }

  /* ----------------------------------------------------------------------
   * Client logo marquee
   * Each item ships the client's name as text with the logo file layered on
   * top. The text is hidden only once a real logo has decoded, so a missing
   * file leaves a readable wordmark rather than a gap.
   * -------------------------------------------------------------------- */
  function initLogos() {
    var items = document.querySelectorAll('[data-logo]');
    Array.prototype.forEach.call(items, function (li) {
      var img = li.querySelector('img');
      if (!img) return;
      var ok = function () {
        if (img.naturalWidth > 0) li.classList.add('has-logo');
      };
      if (img.complete) ok();
      else img.addEventListener('load', ok);
    });
  }

  /* ----------------------------------------------------------------------
   * Feature panels — arrows scroll the row on narrow screens, where the
   * three panels no longer fit side by side.
   * -------------------------------------------------------------------- */
  function initPanels() {
    var track = document.querySelector('.panels__track');
    if (!track) return;
    var prev = document.querySelector('.panels__arrow--prev');
    var next = document.querySelector('.panels__arrow--next');

    function scrollBy(dir) {
      var panel = track.querySelector('.panel');
      var step = panel ? panel.getBoundingClientRect().width : track.clientWidth / 3;
      track.scrollBy({ left: dir * step, behavior: 'smooth' });
    }
    if (prev) prev.addEventListener('click', function () { scrollBy(-1); });
    if (next) next.addEventListener('click', function () { scrollBy(1); });
  }

  /* ----------------------------------------------------------------------
   * Language dropdown
   * The menu ships in the markup without JS depending on it: CSS reveals it
   * inline when the `js` class is absent, so the other language is always
   * reachable.
   * -------------------------------------------------------------------- */
  function initLang() {
    var btn = document.querySelector('.lang__btn');
    var menu = document.getElementById('lang-menu');
    if (!btn || !menu) return;

    function setOpen(open) {
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      menu.hidden = !open;
    }

    btn.addEventListener('click', function (e) {
      e.stopPropagation();
      setOpen(btn.getAttribute('aria-expanded') !== 'true');
    });

    document.addEventListener('click', function (e) {
      if (!e.target.closest('.lang')) setOpen(false);
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && btn.getAttribute('aria-expanded') === 'true') {
        setOpen(false);
        btn.focus();
      }
    });
  }

  /* ----------------------------------------------------------------------
   * Client portal accordion
   * -------------------------------------------------------------------- */
  function initAccordion() {
    var buttons = document.querySelectorAll('.accordion__btn');
    Array.prototype.forEach.call(buttons, function (btn) {
      btn.addEventListener('click', function () {
        var open = btn.getAttribute('aria-expanded') === 'true';
        var panel = document.getElementById(btn.getAttribute('aria-controls'));
        btn.setAttribute('aria-expanded', open ? 'false' : 'true');
        if (panel) panel.hidden = open;
      });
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
    }, { rootMargin: '0px 0px -10% 0px', threshold: 0.05 });

    Array.prototype.forEach.call(items, function (el) { io.observe(el); });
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
      // Block double submits, but only after the values are serialised.
      window.setTimeout(function () {
        btn.disabled = true;
        var label = btn.querySelector('.btn__label');
        if (label) label.textContent = btn.getAttribute('data-sending') || '...';
      }, 0);
    });
  }

  function init() {
    initNav();
    initMedia();
    initLogos();
    initPanels();
    initLang();
    initAccordion();
    initReveal();
    initForm();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
