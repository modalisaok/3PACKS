/* MODALISA 2026 — interacciones del sitio (sin dependencias) */
(function () {
  'use strict';
  var WA = '5491128492979'; // mismo formato que usan guía, packs y combos
  var ROOT = document.documentElement.getAttribute('data-root') || '';

  /* ---------- Analítica: Meta Pixel existente + dataLayer para un futuro GA4 ---------- */
  var utm = {};
  try {
    var q = new URLSearchParams(location.search);
    ['utm_source', 'utm_medium', 'utm_campaign'].forEach(function (k) { if (q.get(k)) sessionStorage.setItem(k, q.get(k)); utm[k] = sessionStorage.getItem(k) || undefined; });
  } catch (e) {}
  function track(name, params) {
    params = params || {};
    if (utm.utm_campaign) params.campaign = utm.utm_campaign;
    if (utm.utm_source) params.traffic_source = utm.utm_source;
    try { if (window.fbq) window.fbq('trackCustom', name, params); } catch (e) {}
    try { (window.dataLayer = window.dataLayer || []).push(Object.assign({ event: name }, params)); } catch (e) {}
  }
  window.mlTrack = track;

  function waLink(text) { return 'https://wa.me/' + WA + '?text=' + encodeURIComponent(text); }

  /* Clics a WhatsApp: se mide el clic (no es un mensaje enviado ni una venta) */
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href*="wa.me/"], a[href*="api.whatsapp.com/"]');
    if (a) {
      track('whatsapp_click', { cta_location: a.getAttribute('data-loc') || 'sin_definir', product: a.getAttribute('data-product') || undefined });
      if (a.getAttribute('data-product')) track('wholesale_inquiry_click', { product: a.getAttribute('data-product'), cta_location: a.getAttribute('data-loc') || '' });
      return;
    }
    var g = e.target.closest && e.target.closest('a[href*="guia.html"]');
    if (g) track('guide_click', { cta_location: g.getAttribute('data-loc') || '' });
    var c = e.target.closest && e.target.closest('a[data-select-item]');
    if (c) track('select_item', { product: c.getAttribute('data-select-item') });
  });

  /* ---------- Links viejos (#catalogo, #spun, #dtf, #card-…, #spun-0N) ---------- */
  var OLD = window.ML_OLD_LINKS || {};
  var h = decodeURIComponent(location.hash.replace('#', ''));
  if (h && OLD[h]) { location.replace(ROOT + 'productos/' + OLD[h] + '.html'); return; }

  /* ---------- Barra inferior móvil: se oculta mientras el CTA del hero está a la vista ---------- */
  var heroCta = document.querySelector('.hero .ctas');
  if (heroCta && 'IntersectionObserver' in window) {
    document.body.classList.add('hero-cta-visible');
    new IntersectionObserver(function (en) { document.body.classList.toggle('hero-cta-visible', en[0].isIntersecting); }).observe(heroCta);
  }

  /* ---------- Menú móvil ---------- */
  var mb = document.querySelector('.menu-btn'), mn = document.getElementById('mnav');
  if (mb && mn) {
    mb.addEventListener('click', function () {
      var open = mn.getAttribute('data-open') !== 'true';
      mn.setAttribute('data-open', open); mb.setAttribute('aria-expanded', open);
    });
    mn.addEventListener('click', function (e) { if (e.target.tagName === 'A') { mn.setAttribute('data-open', 'false'); mb.setAttribute('aria-expanded', 'false'); } });
  }

  /* ---------- Lightbox (tablas de talles, colores, opiniones) ---------- */
  var lb = document.getElementById('lightbox');
  function openLb(src, alt) {
    if (!lb) return;
    var im = lb.querySelector('img'); im.classList.remove('zoomed'); im.src = src; im.alt = alt || '';
    if (lb.showModal) lb.showModal(); else lb.setAttribute('open', '');
  }
  document.addEventListener('click', function (e) {
    var z = e.target.closest && e.target.closest('[data-zoom]');
    if (z) {
      var img = z.tagName === 'IMG' ? z : z.querySelector('img');
      openLb(z.getAttribute('data-zoom') || (img && (img.currentSrc || img.src)), z.getAttribute('data-zoom-alt') || (img && img.alt));
      if (z.classList.contains('btn-palette')) track('view_color_chart', { product: (document.getElementById('pdp') || {}).getAttribute ? document.getElementById('pdp').getAttribute('data-name') : '' });
    }
    var lz = e.target.closest && e.target.closest('.lb-scroll img');
    if (lz) lz.classList.toggle('zoomed');
    if (e.target.matches && e.target.matches('dialog')) e.target.close();
  });
  document.querySelectorAll('[data-close]').forEach(function (b) { b.addEventListener('click', function () { b.closest('dialog').close(); }); });

  /* ---------- Catálogo: filtros y "ver todos" ---------- */
  var grid = document.getElementById('grid');
  if (grid) {
    var cards = [].slice.call(grid.querySelectorAll('.card'));
    var chips = [].slice.call(document.querySelectorAll('.chip'));
    var moreBtn = document.getElementById('grid-more');
    var expanded = false, current = 'todos';
    function render() {
      var n = 0;
      cards.forEach(function (c) {
        var ok = current === 'todos' || (' ' + c.getAttribute('data-cats') + ' ').indexOf(' ' + current + ' ') > -1;
        c.hidden = !ok;
        if (ok) { n++; c.classList.toggle('is-extra', !expanded && n > 8); } else c.classList.remove('is-extra');
      });
      if (moreBtn) { moreBtn.hidden = expanded || n <= 8; moreBtn.textContent = 'Ver los ' + n + ' productos'; }
    }
    function setCat(cat, scroll) {
      current = cat; expanded = cat !== 'todos';
      chips.forEach(function (c) { c.setAttribute('aria-pressed', c.getAttribute('data-cat') === cat); });
      render();
      if (scroll) document.getElementById('catalogo').scrollIntoView();
    }
    chips.forEach(function (c) { c.addEventListener('click', function () { setCat(c.getAttribute('data-cat')); track('select_category', { category: c.getAttribute('data-cat') }); }); });
    if (moreBtn) moreBtn.addEventListener('click', function () { expanded = true; render(); });
    document.querySelectorAll('[data-filter]').forEach(function (a) { a.addEventListener('click', function (e) { e.preventDefault(); setCat(a.getAttribute('data-filter'), true); }); });
    var HASH_CAT = { spun: 'sublimacion', dtf: 'algodon', catalogo: 'todos', 'sec-remeras': 'remeras', 'sec-buzos': 'buzos', 'sec-conjuntos': 'conjuntos', 'sec-sudaderas': 'sudaderas' };
    if (h && HASH_CAT[h]) setCat(HASH_CAT[h], true); else render();
  }

  /* ---------- Opiniones: ver todas ---------- */
  var rm = document.getElementById('rev-more'), ms = document.getElementById('masonry');
  if (rm && ms) rm.addEventListener('click', function () { ms.classList.remove('collapsed'); rm.hidden = true; track('reviews_expand', {}); });


  /* ---------- V2: volver arriba ---------- */
  var tt = document.getElementById('to-top');
  if (tt) {
    tt.hidden = false;
    var onS = function () { tt.classList.toggle('show', window.scrollY > 400); };
    window.addEventListener('scroll', onS, { passive: true }); onS();
    tt.addEventListener('click', function () {
      var rm = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      window.scrollTo({ top: 0, behavior: rm ? 'auto' : 'smooth' });
      var sk = document.querySelector('.logo'); if (sk) sk.focus({ preventScroll: true });
    });
  }

  /* ---------- V2: indicadores de carruseles (opiniones) ---------- */
  function carousel(track, onIdx) {
    if (!track) return;
    var items = [].slice.call(track.children);
    function idx() {
      var r = track.getBoundingClientRect(), c = r.left + r.width / 2, best = 0, bd = 1e9;
      items.forEach(function (it, i) { var b = it.getBoundingClientRect(), d = Math.abs(b.left + b.width / 2 - c); if (d < bd) { bd = d; best = i; } });
      return best;
    }
    var t; track.addEventListener('scroll', function () { clearTimeout(t); t = setTimeout(function () { onIdx(idx(), items.length); }, 60); }, { passive: true });
    onIdx(0, items.length);
    return { go: function (d) { var i = Math.max(0, Math.min(items.length - 1, idx() + d)); var it = items[i]; track.scrollTo({ left: it.offsetLeft - (track.clientWidth - it.clientWidth) / 2, behavior: 'smooth' }); } };
  }
  var qd = document.getElementById('quotes-dots');
  if (qd) {
    var qn = document.getElementById('quotes').children.length;
    for (var k = 0; k < qn; k++) qd.appendChild(document.createElement('i'));
    carousel(document.getElementById('quotes'), function (i) { [].forEach.call(qd.children, function (d, k2) { d.classList.toggle('on', k2 === i); }); });
  }
  var rc = document.getElementById('rev-count');
  if (rc) {
    var car = carousel(document.getElementById('masonry'), function (i, n) { rc.textContent = (i + 1) + ' / ' + n; });
    document.querySelectorAll('[data-rv]').forEach(function (b) { b.addEventListener('click', function () { car.go(+b.getAttribute('data-rv')); }); });
  }


  /* ---------- Copiar link del producto (un link por modelo) ---------- */
  function copyText(t) {
    if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(t);
    return new Promise(function (ok, ko) {
      var ta = document.createElement('textarea'); ta.value = t; ta.setAttribute('readonly', '');
      ta.style.position = 'fixed'; ta.style.opacity = '0'; document.body.appendChild(ta); ta.select();
      try { document.execCommand('copy') ? ok() : ko(); } catch (er) { ko(er); } document.body.removeChild(ta);
    });
  }
  var live = document.createElement('p'); live.className = 'sr-live'; live.setAttribute('aria-live', 'polite');
  live.style.cssText = 'position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)'; document.body.appendChild(live);
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('.copy-link');
    if (!b) return;
    var url = new URL(b.getAttribute('data-copy'), location.href);
    url.search = ''; url.hash = '';
    var label = b.querySelector('span'), prev = 'Copiar link';
    copyText(url.href).then(function () {
      label.textContent = '¡Link copiado!'; b.classList.add('ok'); live.textContent = 'Link copiado';
    }, function () {
      window.prompt('Copiá este link:', url.href);
    });
    clearTimeout(b._t); b._t = setTimeout(function () { label.textContent = prev; b.classList.remove('ok'); live.textContent = ''; }, 2200);
  });

  /* ---------- Formulario +200 / +500 / marca propia (misma lógica que la web anterior) ---------- */
  var fd = document.getElementById('form-dlg');
  if (fd) {
    var tipo = '200';
    document.querySelectorAll('[data-form]').forEach(function (b) {
      b.addEventListener('click', function () {
        tipo = b.getAttribute('data-form');
        document.getElementById('form-tipo').textContent = tipo === '500' ? 'Pedido mayor a 500 unidades' : tipo === 'marca' ? 'Fabricar mi marca con MODALISA' : 'Pedido mayor a 200 unidades';
        fd.showModal(); track('volume_form_open', { form_type: tipo });
      });
    });
    fd.querySelector('form').addEventListener('submit', function (e) {
      e.preventDefault();
      var g = function (id) { return document.getElementById(id).value.trim(); };
      var err = document.getElementById('f-err');
      if (!g('f-nombre') || !g('f-wpp')) { err.textContent = 'Completá nombre y WhatsApp.'; return; }
      err.textContent = '';
      var t = tipo === '500' ? 'MAS DE 500 REMERAS' : tipo === 'marca' ? 'FABRICAR MI MARCA' : 'MAS DE 200 REMERAS';
      var msg = '🧢 *NUEVO CLIENTE MODALISA*\n📦 *Tipo de pedido:* ' + t + '\n\n👤 *Nombre:* ' + g('f-nombre') + '\n📱 *WhatsApp:* ' + g('f-wpp') + '\n📸 *Instagram:* ' + (g('f-ig') || '-') + '\n📧 *Mail:* ' + (g('f-mail') || '-');
      track('whatsapp_click', { cta_location: 'formulario_' + tipo });
      // api.whatsapp.com conserva los emojis del mensaje (wa.me a veces los rompe)
      window.open('https://api.whatsapp.com/send?phone=' + WA + '&text=' + encodeURIComponent(msg), '_blank', 'noopener');
      fd.close();
    });
  }

  /* ---------- Ficha de producto ---------- */
  var pdp = document.getElementById('pdp');
  if (pdp) {
    var name = pdp.getAttribute('data-name');
    track('view_item', { product: name, category: pdp.getAttribute('data-line') });
    track('view_wholesale_prices', { product: name });
    var stage = document.getElementById('stage-img');
    var thumbs = [].slice.call(document.querySelectorAll('.thumbs button'));
    var count = document.getElementById('count'), idx = 0;
    function show(i) {
      if (!thumbs.length) return;
      idx = (i + thumbs.length) % thumbs.length;
      var t = thumbs[idx];
      stage.src = t.getAttribute('data-src'); stage.alt = t.querySelector('img').alt;
      thumbs.forEach(function (b, k) { b.setAttribute('aria-current', k === idx); });
      if (count) count.textContent = (idx + 1) + ' / ' + thumbs.length;
    }
    thumbs.forEach(function (b, k) { b.addEventListener('click', function () { show(k); }); });
    var pv = document.querySelector('.arrow.prev'), nx = document.querySelector('.arrow.next');
    if (pv) pv.addEventListener('click', function () { show(idx - 1); });
    if (nx) nx.addEventListener('click', function () { show(idx + 1); });
    var st = document.querySelector('.stage'), x0 = null;
    if (st) {
      st.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
      st.addEventListener('touchend', function (e) { if (x0 === null) return; var dx = e.changedTouches[0].clientX - x0; x0 = null; if (Math.abs(dx) > 45) show(idx + (dx < 0 ? 1 : -1)); }, { passive: true });
    }
    if (stage) stage.addEventListener('click', function () { openLb(stage.src, stage.alt); });

    var rows = [].slice.call(document.querySelectorAll('.ptable tbody tr'));
    var qBtns = [].slice.call(document.querySelectorAll('[data-qty]'));
    var sBtns = [].slice.call(document.querySelectorAll('[data-size]'));
    var cta = document.getElementById('pdp-wa'), msgEl = document.getElementById('pdp-msg');
    var cBtns = [].slice.call(document.querySelectorAll('.sw'));
    var cMsg = document.getElementById('csel-msg');
    var sel = { qty: null, size: null, colors: [] };
    function upd() {
      var m = 'Hola MODALISA. Estoy interesado en ' + name + ' y quisiera consultar por una compra mayorista.';
      if (sel.colors.length) m += (sel.colors.length > 1 ? ' Colores: ' : ' Color: ') + sel.colors.join(', ') + '.';
      if (sel.size) m += ' Talle: ' + sel.size + '.';
      if (sel.qty !== null) m += ' Cantidad aproximada: ' + rows[sel.qty].cells[0].textContent + '.';
      cta.href = waLink(m); msgEl.textContent = '“' + m + '”';
      rows.forEach(function (r, k) { r.classList.toggle('on', k === sel.qty); });
      qBtns.forEach(function (b) { b.setAttribute('aria-pressed', +b.getAttribute('data-qty') === sel.qty); });
      sBtns.forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-size') === sel.size); });
      cBtns.forEach(function (b) { b.setAttribute('aria-pressed', sel.colors.indexOf(b.getAttribute('data-color')) > -1); });
      if (cMsg) {
        if (sel.colors.length) { cMsg.innerHTML = ''; var t = document.createElement('span'); t.textContent = (sel.colors.length > 1 ? 'Elegiste: ' : 'Elegiste: '); var b2 = document.createElement('b'); b2.textContent = sel.colors.join(', '); cMsg.appendChild(t); cMsg.appendChild(b2); var s2 = document.createElement('span'); s2.textContent = ' · se suma a tu consulta'; cMsg.appendChild(s2); }
        else cMsg.textContent = 'Tocá uno o varios colores para sumarlos a tu consulta (opcional).';
      }
    }
    qBtns.forEach(function (b) { b.addEventListener('click', function () { var v = +b.getAttribute('data-qty'); sel.qty = sel.qty === v ? null : v; upd(); }); });
    sBtns.forEach(function (b) { b.addEventListener('click', function () { var v = b.getAttribute('data-size'); sel.size = sel.size === v ? null : v; upd(); }); });
    cBtns.forEach(function (b) {
      b.addEventListener('click', function () {
        var v = b.getAttribute('data-color'), i = sel.colors.indexOf(v);
        if (i > -1) sel.colors.splice(i, 1); else { sel.colors.push(v); track('select_color', { product: name, color: v }); }
        upd();
      });
    });
    if (cta) upd();
  }
})();
