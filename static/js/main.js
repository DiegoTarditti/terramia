// Nav scroll — en páginas sin hero el fondo aparece siempre
const nav = document.getElementById('siteNav');
if (nav && window.location.pathname !== '/') nav.classList.add('scrolled');
window.addEventListener('scroll', () => nav?.classList.toggle('scrolled', window.scrollY > 40 || window.location.pathname !== '/'));

// Mobile menu
const burger = document.getElementById('burgerBtn');
const navLinks = document.getElementById('navLinks');
const mobileNav = document.getElementById('mobileNav');
burger?.addEventListener('click', () => {
  navLinks?.classList.toggle('open');
  mobileNav?.classList.toggle('open');
});
document.querySelectorAll('.mobile-nav a, .nav-links a').forEach(a =>
  a.addEventListener('click', () => {
    navLinks?.classList.remove('open');
    mobileNav?.classList.remove('open');
  })
);

// Buscador del menú: la lupa abre el campo; Enter busca; Esc o clic afuera lo cierra
const navSearch = document.getElementById('navSearch');
const searchBtn = document.getElementById('searchBtn');
const searchInput = document.getElementById('searchInput');
function setSearch(open) {
  navSearch?.classList.toggle('open', open);
  searchBtn?.setAttribute('aria-expanded', open ? 'true' : 'false');
  if (open) searchInput?.focus(); else searchInput?.blur();
}
searchBtn?.addEventListener('click', () => {
  if (!navSearch.classList.contains('open')) setSearch(true);
  else if (searchInput.value.trim()) navSearch.submit();
  else setSearch(false);
});
navSearch?.addEventListener('submit', e => { if (!searchInput.value.trim()) { e.preventDefault(); setSearch(false); } });
document.addEventListener('keydown', e => { if (e.key === 'Escape') setSearch(false); });
document.addEventListener('click', e => { if (navSearch && !navSearch.contains(e.target)) setSearch(false); });

// Reveal on scroll
const io = new IntersectionObserver(es => {
  es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target) } })
}, { threshold: .13 });
document.querySelectorAll('[data-rv]').forEach(el => io.observe(el));

// Flash auto-close
function cerrarFlashes(ms) {
  setTimeout(() => {
    document.querySelectorAll('.flash').forEach(el => {
      el.style.transition = 'opacity .4s';
      el.style.opacity = '0';
      setTimeout(() => { const c = el.parentElement; el.remove(); if (c && !c.children.length) c.remove(); }, 400);
    });
  }, ms);
}
cerrarFlashes(4500);

// Aviso al agregar al carrito (compras sin recargar la página)
function mostrarAviso(texto, categoria, url) {
  let cont = document.querySelector('.flash-container');
  if (!cont) { cont = document.createElement('div'); cont.className = 'flash-container'; document.body.appendChild(cont); }
  const el = document.createElement('div');
  el.className = 'flash flash--' + categoria;
  el.appendChild(document.createTextNode(texto));
  if (categoria === 'ok' && url) {
    const a = document.createElement('a'); a.href = url; a.textContent = 'Ver carrito';
    el.appendChild(document.createTextNode(' ')); el.appendChild(a);
  }
  cont.appendChild(el);
  cerrarFlashes(4500);
}

// AJAX add to cart
document.querySelectorAll('.add-form').forEach(form => {
  form.addEventListener('submit', function(e) {
    e.preventDefault();
    const btn = this.querySelector('.btn-add');
    btn.style.transform = 'scale(1.3)';
    setTimeout(() => btn.style.transform = '', 250);
    fetch(this.action, {
      method: 'POST',
      body: new FormData(this),
      headers: { 'X-Requested-With': 'XMLHttpRequest' }
    })
    .then(r => r.json())
    .then(data => {
      if (data.ok) {
        mostrarAviso(data.mensaje, data.agregado ? 'ok' : 'error', data.carrito_url);
        const badge = document.querySelector('.cart-badge');
        if (badge) {
          badge.textContent = data.cantidad_total;
        } else {
          const cartBtn = document.querySelector('.cart-btn');
          if (cartBtn) {
            const b = document.createElement('span');
            b.className = 'cart-badge';
            b.textContent = data.cantidad_total;
            cartBtn.appendChild(b);
          }
        }
      }
    })
    .catch(() => form.submit());
  });
});

// Fondo del hero: las fotos se desvanecen una a otra cada 6,5 s. Se pausa con la pestaña oculta
// y no cambia sola si el usuario prefiere menos movimiento.
(function () {
  const slides = [...document.querySelectorAll('.hero-bg-slide')];
  if (slides.length < 2 || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  let actual = 0, timer = null;
  const siguiente = () => {
    slides[actual].classList.remove('is-active');
    actual = (actual + 1) % slides.length;
    slides[actual].classList.add('is-active');
  };
  const arrancar = () => { if (!timer) timer = setInterval(siguiente, 6500); };
  const parar = () => { clearInterval(timer); timer = null; };
  document.addEventListener('visibilitychange', () => document.hidden ? parar() : arrancar());
  arrancar();
})();

// Fondo del cartel "¿Buscás una pieza única?": mismas fotos que rotan solas, un poco más lento.
(function () {
  const slides = [...document.querySelectorAll('.cta-bg-slide')];
  if (slides.length < 2 || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  let actual = 0, timer = null;
  const siguiente = () => {
    slides[actual].classList.remove('is-active');
    actual = (actual + 1) % slides.length;
    slides[actual].classList.add('is-active');
  };
  const arrancar = () => { if (!timer) timer = setInterval(siguiente, 5500); };
  const parar = () => { clearInterval(timer); timer = null; };
  document.addEventListener('visibilitychange', () => document.hidden ? parar() : arrancar());
  arrancar();
})();
