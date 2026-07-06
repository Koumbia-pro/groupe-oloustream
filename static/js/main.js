/* ================================================
   GROUPE OLOUSTREAM - JAVASCRIPT PRINCIPAL
   ================================================ */

'use strict';

/* ---- LOADER DE PAGE ---- */
window.addEventListener('load', function () {
  const loader = document.querySelector('.page-loader');
  if (loader) {
    setTimeout(function () {
      loader.classList.add('cache');
    }, 1500);
  }
});

/* ---- NAVBAR AU SCROLL ---- */
(function () {
  const navbar = document.querySelector('.navbar-oloustream');
  if (!navbar) return;

  function gererScroll() {
    if (window.scrollY > 50) {
      navbar.classList.add('scrolled');
    } else {
      navbar.classList.remove('scrolled');
    }
  }

  window.addEventListener('scroll', gererScroll, { passive: true });
  gererScroll();
})();

/* ---- BOUTON RETOUR EN HAUT ---- */
(function () {
  const btn = document.getElementById('btn-retour-haut');
  if (!btn) return;

  window.addEventListener('scroll', function () {
    if (window.scrollY > 400) {
      btn.classList.add('visible');
    } else {
      btn.classList.remove('visible');
    }
  }, { passive: true });

  btn.addEventListener('click', function () {
    window.scrollTo({ top: 0, behavior: 'smooth' });
  });
})();

/* ---- ANIMATIONS AU SCROLL ---- */
(function () {
  const elementsAnimes = document.querySelectorAll(
    '.animer-entree, .animer-gauche, .animer-droite'
  );

  if (!elementsAnimes.length) return;

  const observateur = new IntersectionObserver(
    function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('visible');
          observateur.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.1, rootMargin: '0px 0px -50px 0px' }
  );

  elementsAnimes.forEach(function (el) {
    observateur.observe(el);
  });
})();

/* ---- COMPTEUR CHIFFRES CLÉS ---- */
(function () {
  const compteurs = document.querySelectorAll('.compteur-nombre');
  if (!compteurs.length) return;

  function animer(element) {
    const texte = element.textContent;
    const suffixe = texte.replace(/[0-9]/g, '');
    const cible = parseInt(texte.replace(/\D/g, ''), 10);

    if (isNaN(cible)) return;

    const duree = 2000;
    const pas = duree / 60;
    const increment = cible / (duree / pas);
    let actuel = 0;

    const intervalle = setInterval(function () {
      actuel += increment;
      if (actuel >= cible) {
        actuel = cible;
        clearInterval(intervalle);
      }
      element.textContent = Math.floor(actuel) + suffixe;
    }, pas);
  }

  const observateur = new IntersectionObserver(
    function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          animer(entry.target);
          observateur.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.5 }
  );

  compteurs.forEach(function (el) {
    observateur.observe(el);
  });
})();

/* ---- MESSAGES FLASH AUTO-FERMETURE ---- */
(function () {
  const alertes = document.querySelectorAll('.alerte-auto');
  alertes.forEach(function (alerte) {
    setTimeout(function () {
      alerte.style.opacity = '0';
      alerte.style.transform = 'translateX(30px)';
      setTimeout(function () {
        alerte.remove();
      }, 300);
    }, 5000);
  });
})();

/* ---- NAVBAR LIEN ACTIF ---- */
(function () {
  const urlActuelle = window.location.pathname;
  const liens = document.querySelectorAll('.nav-link-oloustream');

  liens.forEach(function (lien) {
    const href = lien.getAttribute('href');
    if (href && urlActuelle.startsWith(href) && href !== '/') {
      lien.classList.add('active');
    } else if (href === '/' && urlActuelle === '/') {
      lien.classList.add('active');
    }
  });
})();

/* ---- SMOOTH SCROLL LIENS ANCRES ---- */
(function () {
  document.querySelectorAll('a[href^="#"]').forEach(function (lien) {
    lien.addEventListener('click', function (e) {
      const cibleId = this.getAttribute('href');
      if (cibleId === '#') return;

      const cible = document.querySelector(cibleId);
      if (cible) {
        e.preventDefault();
        const offset = 90;
        const top = cible.getBoundingClientRect().top
          + window.pageYOffset - offset;

        window.scrollTo({ top: top, behavior: 'smooth' });
      }
    });
  });
})();

/* ---- TOGGLE MOBILE MENU ANIMATION ---- */
(function () {
  const toggler = document.querySelector('.navbar-toggler-oloustream');
  if (!toggler) return;

  toggler.addEventListener('click', function () {
    this.classList.toggle('ouvert');
  });
})();

/* ---- TOOLTIPS BOOTSTRAP ---- */
(function () {
  const tooltips = document.querySelectorAll('[data-bs-toggle="tooltip"]');
  tooltips.forEach(function (el) {
    new bootstrap.Tooltip(el);
  });
})();

/* ---- FERMER NAVBAR AU CLIC LIEN (mobile) ---- */
(function () {
  const navLinks = document.querySelectorAll('.nav-link-oloustream');
  const navbarCollapse = document.querySelector('.navbar-collapse');

  navLinks.forEach(function (lien) {
    lien.addEventListener('click', function () {
      if (navbarCollapse && navbarCollapse.classList.contains('show')) {
        const bsCollapse = bootstrap.Collapse.getInstance(navbarCollapse);
        if (bsCollapse) bsCollapse.hide();
      }
    });
  });
})();

/* ---- VALIDATION FORMULAIRE ---- */
window.validerFormulaire = function (formulaire) {
  let valide = true;

  formulaire.querySelectorAll('[required]').forEach(function (champ) {
    if (!champ.value.trim()) {
      champ.classList.add('is-invalid');
      valide = false;
    } else {
      champ.classList.remove('is-invalid');
      champ.classList.add('is-valid');
    }
  });

  const email = formulaire.querySelector('[type="email"]');
  if (email && email.value) {
    const regex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!regex.test(email.value)) {
      email.classList.add('is-invalid');
      valide = false;
    }
  }

  return valide;
};

/* ---- LECTEUR VIDEO MODAL ---- */
window.ouvrirVideo = function (url) {
  const modal = document.getElementById('modal-video');
  if (!modal) return;

  const iframe = modal.querySelector('iframe');
  if (iframe) {
    iframe.src = url + '?autoplay=1&rel=0';
  }

  const bsModal = new bootstrap.Modal(modal);
  bsModal.show();

  modal.addEventListener('hidden.bs.modal', function () {
    if (iframe) iframe.src = '';
  });
};