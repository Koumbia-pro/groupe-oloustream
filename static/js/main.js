/* =====================================================================
   GROUPE OLOUSTREAM — Interactions du site (sans dépendance)
   ===================================================================== */
(function () {
  'use strict';

  var doc = document;
  var body = doc.body;
  var $ = function (sel, ctx) { return (ctx || doc).querySelector(sel); };
  var $$ = function (sel, ctx) { return Array.prototype.slice.call((ctx || doc).querySelectorAll(sel)); };

  /* ---- En-tête opaque au défilement + bouton « haut de page » ---- */
  var header = $('.site-header');
  var toTop = $('.to-top');
  function onScroll() {
    var y = window.scrollY || window.pageYOffset;
    if (header) header.classList.toggle('is-solid', y > 40);
    if (toTop) toTop.classList.toggle('is-visible', y > 700);
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();
  if (toTop) {
    toTop.addEventListener('click', function () { window.scrollTo({ top: 0 }); });
  }

  /* ---- Menu mobile ---- */
  var toggle = $('.nav-toggle');
  var nav = $('#navigation');
  function setMenu(open) {
    body.classList.toggle('menu-open', open);
    if (toggle) {
      toggle.setAttribute('aria-expanded', String(open));
      toggle.setAttribute('aria-label', open ? 'Fermer le menu' : 'Ouvrir le menu');
      var icon = $('i', toggle);
      if (icon) icon.className = open ? 'bi bi-x-lg' : 'bi bi-list';
    }
  }
  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      setMenu(!body.classList.contains('menu-open'));
    });
    $$('a', nav).forEach(function (a) {
      a.addEventListener('click', function () { setMenu(false); });
    });
    window.addEventListener('resize', function () {
      if (window.innerWidth > 1100) setMenu(false);
    });
  }

  /* ---- Sous-menu « Nos pôles » ---- */
  var dropdowns = $$('.nav__item--dropdown');
  function closeDropdowns(except) {
    dropdowns.forEach(function (item) {
      if (item === except) return;
      item.classList.remove('is-open');
      var b = $('[aria-expanded]', item);
      if (b) b.setAttribute('aria-expanded', 'false');
    });
  }
  dropdowns.forEach(function (item) {
    var button = $('button', item);
    if (!button) return;
    button.addEventListener('click', function (e) {
      e.stopPropagation();
      var open = !item.classList.contains('is-open');
      closeDropdowns(item);
      item.classList.toggle('is-open', open);
      button.setAttribute('aria-expanded', String(open));
    });
  });
  doc.addEventListener('click', function (e) {
    if (!e.target.closest('.nav__item--dropdown')) closeDropdowns();
  });
  doc.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    var open = $('.nav__item--dropdown.is-open');
    closeDropdowns();
    if (open) { var b = $('button', open); if (b) b.focus(); }
    if (body.classList.contains('menu-open')) { setMenu(false); if (toggle) toggle.focus(); }
  });

  /* ---- Apparition progressive des sections ---- */
  var reveals = $$('.reveal');
  if ('IntersectionObserver' in window && reveals.length) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-visible');
          io.unobserve(entry.target);
        }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    reveals.forEach(function (el) { io.observe(el); });
  } else {
    reveals.forEach(function (el) { el.classList.add('is-visible'); });
  }

  /* ---- Messages (alertes) ---- */
  function dismiss(alert) {
    alert.classList.add('is-leaving');
    setTimeout(function () { alert.remove(); }, 300);
  }
  $$('.alert').forEach(function (alert) {
    var close = $('.alert__close', alert);
    if (close) close.addEventListener('click', function () { dismiss(alert); });
    if (!alert.classList.contains('alert--error')) {
      setTimeout(function () { if (alert.isConnected) dismiss(alert); }, 7000);
    }
  });

  /* ---- Formulaires : anti double envoi ---- */
  $$('form[data-submit-lock]').forEach(function (form) {
    form.addEventListener('submit', function () {
      var btn = $('button[type="submit"]', form);
      if (!btn) return;
      if (btn.getAttribute('aria-busy') === 'true') return;
      btn.setAttribute('aria-busy', 'true');
      var icon = $('i', btn);
      if (icon) icon.className = 'bi bi-arrow-repeat';
    });
  });
  // Après un envoi refusé : placer le curseur sur le premier champ à corriger.
  var premiereErreur = $('.field.has-error .form-control, .field.has-error .form-select, .field.has-error .form-check-input');
  if (premiereErreur) {
    premiereErreur.scrollIntoView({ block: 'center' });
    premiereErreur.focus({ preventScroll: true });
  }
  $$('[data-autosubmit]').forEach(function (field) {
    field.addEventListener('change', function () {
      if (field.form) field.form.submit();
    });
  });

  /* ---- Lecteur vidéo en fenêtre modale ---- */
  var videoModal = $('#video-modal');
  if (videoModal && typeof videoModal.showModal === 'function') {
    var frame = $('iframe', videoModal);
    var title = $('.modal__title', videoModal);
    $$('[data-video-embed]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        frame.src = btn.getAttribute('data-video-embed');
        frame.title = btn.getAttribute('data-video-title') || 'Vidéo';
        if (title) title.textContent = btn.getAttribute('data-video-title') || '';
        videoModal.showModal();
      });
    });
    videoModal.addEventListener('close', function () { frame.src = 'about:blank'; });
    videoModal.addEventListener('click', function (e) { if (e.target === videoModal) videoModal.close(); });
    $('.modal__close', videoModal).addEventListener('click', function () { videoModal.close(); });
  } else {
    // Navigateurs sans <dialog> : ouverture de la vidéo dans un nouvel onglet.
    $$('[data-video-embed]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        window.open(btn.getAttribute('data-video-url') || btn.getAttribute('data-video-embed'), '_blank', 'noopener');
      });
    });
  }

  /* ---- Galerie d'images (visionneuse) ---- */
  var lightbox = $('#lightbox');
  var items = $$('[data-lightbox]');
  if (lightbox && items.length && typeof lightbox.showModal === 'function') {
    var img = $('img', lightbox);
    var caption = $('figcaption', lightbox);
    var index = 0;
    var show = function (i) {
      index = (i + items.length) % items.length;
      img.src = items[index].getAttribute('data-lightbox');
      img.alt = items[index].getAttribute('data-caption') || '';
      caption.textContent = items[index].getAttribute('data-caption') || '';
    };
    items.forEach(function (item, i) {
      item.addEventListener('click', function () { show(i); lightbox.showModal(); });
    });
    $('.modal__nav--prev', lightbox).addEventListener('click', function () { show(index - 1); });
    $('.modal__nav--next', lightbox).addEventListener('click', function () { show(index + 1); });
    $('.modal__close', lightbox).addEventListener('click', function () { lightbox.close(); });
    lightbox.addEventListener('click', function (e) { if (e.target === lightbox) lightbox.close(); });
    lightbox.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowLeft') show(index - 1);
      if (e.key === 'ArrowRight') show(index + 1);
    });
    if (items.length < 2) $$('.modal__nav', lightbox).forEach(function (b) { b.hidden = true; });
  }

  /* ---- Diaporama du héros d'accueil ---- */
  var slides = $$('.hero-slides img');
  var texts = $$('.hero-slide-text');
  var dots = $$('.hero-dots button');
  if (slides.length > 1) {
    var current = 0;
    var timer;
    var go = function (i) {
      current = (i + slides.length) % slides.length;
      slides.forEach(function (s, k) { s.classList.toggle('is-active', k === current); });
      texts.forEach(function (t, k) { t.hidden = k !== current; });
      dots.forEach(function (d, k) { d.setAttribute('aria-current', String(k === current)); });
    };
    var start = function () {
      if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
      clearInterval(timer);
      timer = setInterval(function () { go(current + 1); }, 7000);
    };
    dots.forEach(function (d, k) { d.addEventListener('click', function () { go(k); start(); }); });
    start();
  }

  /* ---- Copier le lien (partage) ---- */
  $$('[data-copy-link]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var url = btn.getAttribute('data-copy-link');
      var done = function () {
        var icon = $('i', btn);
        if (icon) { icon.className = 'bi bi-check2'; setTimeout(function () { icon.className = 'bi bi-link-45deg'; }, 2000); }
      };
      if (navigator.clipboard) navigator.clipboard.writeText(url).then(done);
    });
  });
})();
