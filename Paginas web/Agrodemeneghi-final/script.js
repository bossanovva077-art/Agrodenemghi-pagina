(function () {
  'use strict';

  var nav = document.getElementById('nav');
  var navToggle = document.querySelector('.nav-toggle');
  var navMenu = document.querySelector('.nav-menu');

  /* Menú hamburguesa */
  if (navToggle && navMenu) {
    navToggle.addEventListener('click', function () {
      navMenu.classList.toggle('open');
      navToggle.classList.toggle('open');
      document.body.style.overflow = navMenu.classList.contains('open') ? 'hidden' : '';
    });
    navMenu.querySelectorAll('a').forEach(function (link) {
      link.addEventListener('click', function () {
        navMenu.classList.remove('open');
        navToggle.classList.remove('open');
        document.body.style.overflow = '';
      });
    });
  }

  /* Nav scroll */
  if (nav) {
    window.addEventListener('scroll', function () {
      nav.classList.toggle('scrolled', window.scrollY > 40);
    }, { passive: true });
    nav.classList.toggle('scrolled', window.scrollY > 40);
  }

  /* Reveal */
  var obs = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) e.target.classList.add('in');
    });
  }, { threshold: 0.1 });
  document.querySelectorAll('.rv').forEach(function (el) { obs.observe(el); });

  /* Formulario: feedback al enviar (Formspree redirige o responde) */
  var form = document.getElementById('contact-form');
  var sbtn = document.getElementById('sbtn');
  if (form && sbtn) {
    form.addEventListener('submit', function () {
      sbtn.textContent = 'Enviando...';
      sbtn.disabled = true;
    });
    form.addEventListener('formspree', function (e) {
      if (e.detail && e.detail.success) {
        sbtn.textContent = '✓ Enviado';
        sbtn.style.background = '#3d8a26';
        form.reset();
      } else {
        sbtn.textContent = 'Enviar solicitud';
        sbtn.disabled = false;
      }
    });
    /* Si Formspree redirige a página de gracias, no vemos esto; si queda en la misma página, mostrar éxito */
    window.addEventListener('pageshow', function (e) {
      if (e.persisted && sbtn) {
        sbtn.textContent = 'Enviar solicitud';
        sbtn.disabled = false;
      }
    });
  }
})();
