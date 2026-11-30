# Genera index.html, productos/*.html, sitemap.xml y robots.txt
# Uso:  python3 _build/build.py   (desde la carpeta raíz del sitio)
# Para cambiar precios, textos o colores: editá _build/productos.json y volvé a correr este script.
import json, html, os, datetime
from urllib.parse import quote
from PIL import Image

DOM = 'https://modalisa.com.ar'
WA = '5491128492979'
P = json.load(open('_build/productos.json', encoding='utf-8'))
F = json.load(open('_build/fotos.json', encoding='utf-8'))
COL = json.load(open('_build/colores.json', encoding='utf-8'))  # colores reales leídos de cada carta de colores
BYSLUG = {p['slug']: p for p in P}
# Barra promocional de primera compra: preparada pero DESACTIVADA hasta confirmar condiciones comerciales.
PROMO_ACTIVA = False
PROMO_TEXTO = '¿PRIMERA COMPRA? CONSULTÁ NUESTRA PROMOCIÓN MAYORISTA EXCLUSIVA.'
PROMO_MSG = 'Hola MODALISA. Es mi primera compra y quisiera consultar por la promoción mayorista.'
# Sección 'Tu primera compra tiene beneficios': se usa api.whatsapp.com porque conserva el emoji del mensaje
WA_PROMO = 'https://api.whatsapp.com/send?phone=5491128492979&text=' + quote('¡Hola MODALISA! 👋 Quiero realizar mi primera compra mayorista. ¿Me podrían enviar los combos promocionales vigentes de este mes?')
e = lambda s: html.escape(str(s), quote=True)

def size(path):
    try:
        with Image.open(path) as im: return im.size
    except Exception: return (900, 1350)

def wa(text): return f'https://wa.me/{WA}?text=' + quote(text)

ICON_WA = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M21 12a9 9 0 0 1-13.5 7.8L3 21l1.3-4.4A9 9 0 1 1 21 12z"/></svg>'
ICON_PALETTE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M12 3a9 9 0 0 0 0 18c1.1 0 1.8-.8 1.8-1.7 0-.5-.2-.9-.5-1.2-.3-.3-.5-.7-.5-1.2 0-.9.8-1.7 1.7-1.7H16a5 5 0 0 0 5-5c0-4-4-7.2-9-7.2z"/><circle cx="7.5" cy="11" r="1.2" fill="currentColor"/><circle cx="10" cy="7" r="1.2" fill="currentColor"/><circle cx="14.5" cy="7" r="1.2" fill="currentColor"/><circle cx="17" cy="11" r="1.2" fill="currentColor"/></svg>'
ICON_LINK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M10 14a4.5 4.5 0 0 0 6.4 0l3-3a4.5 4.5 0 0 0-6.4-6.4l-1.2 1.2"/><path d="M14 10a4.5 4.5 0 0 0-6.4 0l-3 3a4.5 4.5 0 0 0 6.4 6.4l1.2-1.2"/></svg>'

def copy_btn(p, root):
    # Un único link por modelo: productos/<slug>.html. La URL completa se arma en el navegador,
    # así funciona igual en GitHub Pages (subcarpeta) y en el dominio oficial.
    return f'<button type="button" class="copy-link" data-copy="{root}productos/{p["slug"]}.html" aria-label="Copiar link de {e(p["nombre"])}">{ICON_LINK}<span>Copiar link</span></button>'

ICON_OK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><path d="M5 12l5 5L20 7"/></svg>'
PIXEL = """<script>
!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');
fbq('init','634291916007370');fbq('track','PageView');
</script>
<noscript><img height="1" width="1" style="display:none" alt="" src="https://www.facebook.com/tr?id=634291916007370&amp;ev=PageView&amp;noscript=1"></noscript>"""

def head(title, desc, path, root, image='img/marca/og-modalisa.jpg', jsonld=None, preload=None):
    ld = ''.join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>\n' for j in (jsonld or []))
    pl = f'<link rel="preload" as="image" href="{root}{preload}" fetchpriority="high">\n' if preload else ''
    return f"""<!doctype html>
<html lang="es-AR" data-root="{root}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{DOM}/{path}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="MODALISA">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{DOM}/{path}">
<meta property="og:image" content="{DOM}/{image}">
<meta property="og:locale" content="es_AR">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#111111">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&amp;display=swap">
<link rel="stylesheet" href="{root}assets/site.css">
{pl}{ld}{PIXEL}
</head>
<body>
<a class="skip" href="#contenido">Saltar al contenido</a>
"""

def header(root, home=True):
    h = '' if home else root  # en las fichas los anchors apuntan a la home
    nav = [('Productos', f'{h}#catalogo', ''), ('Algodón', f'{h}#dtf', 'algodon'), ('Sublimación', f'{h}#spun', 'sublimacion'),
           ('Mayoristas', f'{h}#mayoristas', ''), ('Nosotros', f'{h}#nosotros', ''),
           ('Guía gratis', f'{root}guia.html', ''), ('Contacto', f'{h}#contacto', '')]
    def a(t, href, f, loc):
        df = f' data-filter="{f}"' if (f and home) else ''
        dl = ' data-loc="menu"' if 'guia' in href else ''
        return f'<a href="{href}"{df}{dl}>{t}</a>'
    links = ''.join(a(*n, 'nav') for n in nav)
    w = wa('Hola MODALISA. Quisiera conocer sus productos y precios mayoristas.')
    promo = (f'<div class="promo"><a href="{e(wa(PROMO_MSG))}" data-loc="promo_primera_compra">{e(PROMO_TEXTO)}</a></div>' if PROMO_ACTIVA else
             f'<!-- Barra promocional preparada (desactivada hasta confirmar condiciones): {e(PROMO_TEXTO)} -->')
    return promo + f"""<header class="hdr">
<div class="wrap hdr-in">
<a class="logo" href="{root or './'}" aria-label="MODALISA, ir al inicio"><img src="{root}img/marca/logo-modalisa-negro.png" alt="MODALISA" width="871" height="118"></a>
<nav class="nav" aria-label="Principal">{links}</nav>
<div class="hdr-cta">
<a class="btn btn-wa" href="{w}" data-loc="header"><span class="btn-wa-txt">Consultar por mayor</span><span class="btn-sm-wa" aria-hidden="true">Por mayor</span></a>
<button class="menu-btn" aria-label="Abrir menú" aria-expanded="false" aria-controls="mnav"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>
</div>
</div>
<nav class="mnav" id="mnav" data-open="false" aria-label="Menú móvil">{links}</nav>
</header>
"""

def footer(root, home=True):
    h = '' if home else root
    w = wa('Hola MODALISA. Quisiera conocer sus productos y precios mayoristas.')
    year = datetime.date.today().year
    return f"""<footer class="ftr" id="contacto">
<div class="wrap ftr-in">
<div><img src="{root}img/marca/logo-modalisa-blanco.png" alt="MODALISA" width="871" height="118" loading="lazy"><p style="margin:0;line-height:1.6">Fábrica de prendas lisas sin etiqueta, por mayor. Estuvimos en tu lugar, sabemos lo que necesitás.</p></div>
<div><b>Catálogo</b><br><a href="{h}#dtf">Línea algodón</a><br><a href="{h}#spun">Línea sublimación</a><br><a href="{root}#primera-compra">Promoción primera compra</a></div>
<div><b>Mayoristas</b><br><a href="{h}#como-comprar">Cómo comprar</a><br><a href="{h}#preguntas">Preguntas frecuentes</a><br><a href="{root}guia.html" data-loc="footer">Guía para emprendedores</a></div>
<div><b>Contacto</b><br><a href="{w}" data-loc="footer">WhatsApp 11 2849-2979</a><br><a href="https://www.instagram.com/modalisa.ok/" rel="noopener">Instagram @modalisa.ok</a><br><span>Retiro: Lomas del Mirador (Zona Oeste) · Quilmes (Zona Sur)</span></div>
</div>
<p class="wrap legal">© {year} MODALISA · Buenos Aires, Argentina</p>
</footer>
<a class="fab" href="{w}" data-loc="flotante" aria-label="Consultar por WhatsApp">{ICON_WA}</a>
<button type="button" class="to-top" id="to-top" aria-label="Volver arriba" hidden><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" aria-hidden="true"><path d="M12 19V5M5 12l7-7 7 7"/></svg></button>
<div class="mbar"><a class="btn btn-line" href="{h}#catalogo">Catálogo</a><a class="btn btn-wa" href="{w}" data-loc="barra_movil">WhatsApp</a></div>
<dialog id="lightbox" class="lightbox" aria-label="Imagen ampliada"><button class="x" data-close aria-label="Cerrar">×</button><div class="lb-scroll"><img src="data:," alt=""></div><p class="lb-hint">Tocá la imagen para ampliarla</p></dialog>
"""

def short_q(q):
    # mismo dato, escrito corto para que entre en la tarjeta: "50-199 unidades" -> "50–199 u."
    return q.replace(' unidades', ' u.').replace(' conjuntos', ' conj.').replace('200+ u.', '200+ u.').replace('-', '–')

def tiers_html(p, cls='tiers'):
    esc = p['escalas']; n = len(esc)
    rows = ''.join(f'<div{" class=\"best\"" if i == n - 1 else ""}><span>{e(short_q(q))}</span><b>${e(v)}</b></div>' for i, (q, v) in enumerate(esc))
    conj = p.get('unidad') == 'conjunto'
    q_from = esc[-1][0].split('+')[0].split('-')[0].strip()
    unidad = 'conjuntos' if conj else 'unidades'
    return (f'<div class="{cls}"><p>{"Precio por conjunto" if conj else "Precio por cantidad"}</p>{rows}'
            f'<p class="best-note">Mejor precio: <b>${e(esc[-1][1])}</b>{"" if conj else " c/u"} desde {e(q_from)} {unidad}</p></div>')

def card(p, root, loc='catalogo'):
    f = F[p['slug']]; img = f['photos'][0] if f['photos'] else None
    w, hh = size(img) if img else (900, 1125)
    linea = 'ALGODÓN' if p['linea'] == 'algodon' else 'SUBLIMACIÓN'
    cats = ' '.join([p['linea']] + p['cats'])
    url = f"{root}productos/{p['slug']}.html"
    nov = '<span class="badge badge-n">NOVEDAD</span>' if p.get('novedad') else ''
    w_ = wa(f"Hola MODALISA. Estoy interesado en {p['nombre']} y quisiera consultar por una compra mayorista.")
    return f"""<article class="card" data-cats="{cats}">
<a class="card-media" href="{url}" data-select-item="{e(p['nombre'])}"><img src="{root}{img}" alt="{e(p['nombre'])} MODALISA, foto con modelo" width="{w}" height="{hh}" loading="lazy" decoding="async"><span class="badge">{linea}</span>{nov}</a>
<h3><a href="{url}" data-select-item="{e(p['nombre'])}">{e(p['nombre'])}</a></h3>
{copy_btn(p, root)}
<p class="meta">{e(p['material'])} · Talles {e(p['talles'].replace(' — ', '–') if len(p['talles']) < 20 else p['talles'].split(' — ')[0] + '–' + p['talles'].split(' — ')[-1])}</p>
{tiers_html(p)}
<div class="card-act"><a class="btn btn-line" href="{url}" data-select-item="{e(p['nombre'])}">Ver ficha</a><a class="btn btn-wa" href="{w_}" data-loc="{loc}" data-product="{e(p['nombre'])}" aria-label="Consultar {e(p['nombre'])} por WhatsApp">{ICON_WA}</a></div>
</article>"""

QUOTES = [("Genial atención, responsabilidad y ni hablar de la calidad de las prendas. Por eso se convirtió en mi proveedor hace más de 3 años.", "@noeliabusch"),
          ("Excelente atención y las prendas de primera calidad, se destacan por su prolijidad y terminaciones!", "Marian · @holacarola.ok"),
          ("Siempre que puedo vuelvo a comprar porque la calidad es un 100% y la atención de Robert es un 1000%.", "@hey.mollyjones")]
REV_ORDER = [6, 10, 7, 5, 17, 2, 18, 12, 14, 20, 1, 3, 4, 8, 9, 11, 13, 15, 16, 19, 21]

def build_home():
    root = ''
    org = {"@context": "https://schema.org", "@type": "Organization", "name": "MODALISA", "url": DOM + "/",
           "logo": DOM + "/img/marca/logo-modalisa-negro.png", "sameAs": ["https://www.instagram.com/modalisa.ok/"],
           "contactPoint": {"@type": "ContactPoint", "telephone": "+54 11 2849-2979", "contactType": "sales", "areaServed": "AR", "availableLanguage": "es"},
           "address": {"@type": "PostalAddress", "addressLocality": "Buenos Aires", "addressCountry": "AR"}}
    old = {o: p['slug'] for p in P for o in p['old']}
    out = head('MODALISA · Fábrica de remeras y buzos lisos por mayor sin etiqueta',
               'Fabricamos remeras, buzos y prendas lisas sin etiqueta para emprendedores, estampadores DTF, serigrafistas, sublimadores y marcas. Precios mayoristas por volumen. Consultá por WhatsApp.',
               '', root, jsonld=[org], preload='img/campana/remeras-perchas-perspectiva-800.webp')
    out += f'<script>window.ML_OLD_LINKS={json.dumps(old)};</script>\n'
    out += header(root)
    w_home = wa('Hola MODALISA. Quisiera conocer sus productos y precios mayoristas.')
    cards = '\n'.join(card(p, root) for p in P)
    chips = ''.join(f'<button class="chip" data-cat="{c}" aria-pressed="{str(c == "todos").lower()}">{t}</button>' for c, t in
                    [('todos', 'Todos'), ('remeras', 'Remeras'), ('algodon', 'Algodón · DTF'), ('sublimacion', 'Sublimación'), ('oversize', 'Oversize'), ('buzos', 'Buzos'), ('ninos', 'Niños'), ('conjuntos', 'Conjuntos'), ('sudaderas', 'Sudaderas')])
    quotes = ''.join(f'<figure class="quote"><span class="stars" role="img" aria-label="5 de 5 estrellas">★★★★★</span><blockquote>“{e(q)}”</blockquote><figcaption>{e(a)}</figcaption></figure>' for q, a in QUOTES)
    revs = ''
    for i in REV_ORDER:
        pth = f'img/opiniones/opinion-{i:02d}.webp'; w, hh = size(pth)
        revs += f'<figure data-zoom><img src="{pth}" alt="Opinión real de cliente de MODALISA (captura de Instagram)" width="{w}" height="{hh}" loading="lazy" decoding="async"></figure>'
    def faq(q, a): return f'<details><summary>{q}</summary><p>{a}</p></details>'
    faqs = ''.join([
        faq('¿Cómo hago un pedido?', 'Podés hacer tu pedido por <a href="' + e(w_home) + '" data-loc="faq"><u>WhatsApp</u></a>, <a href="https://www.instagram.com/modalisa.ok/"><u>Instagram</u></a> o Facebook — donde te sea más cómodo lo recepcionamos.'),
        faq('Mínimo de compra', 'El mínimo de compra es de 12 unidades. Podés surtirlas entre todos nuestros productos como más te convenga.'),
        faq('¿Cómo funcionan los precios por volumen?', 'Cada producto tiene su tabla de precios por cantidad: cuantas más unidades sumás en tu pedido, menor es el precio por unidad. Las escalas están en cada producto del catálogo y en su ficha.'),
        faq('¿Puedo combinar talles y colores?', 'Sí. Podés surtir tu pedido entre todos nuestros productos como más te convenga.'),
        faq('¿Las prendas tienen etiqueta?', 'No. Nuestras prendas no tienen etiqueta de marca, para que las personalices con la identidad de tu proyecto.'),
        faq('¿Qué productos sirven para DTF?', 'La línea algodón (algodón PREMIUM 24/1 y friza peinada) es la indicada para DTF, serigrafía, vinilo textil y bordado.'),
        faq('¿Qué productos sirven para sublimación?', 'La línea SPUN, 100% poliéster, ideal para sublimar. Hay talles de adulto y de niño.'),
        faq('¿Cómo consulto los talles?', 'Cada ficha de producto tiene su tabla de talles con ancho y largo. Tocala para verla en grande.'),
        faq('Envíos y retiro', 'Enviamos a todo el país. El envío es a cargo del comprador/a. Trabajamos con Via Cargo, Send Box, Ruta Cargo y otras. También tenemos motomensajería con pago en efectivo. Puntos de retiro: Lomas del Mirador — Zona Oeste · Quilmes — Zona Sur.'),
        faq('Formas de pago', 'Podés abonar en efectivo al retirar o al recibir con nuestra motomensajería. También podés transferir o depositar a nuestra cuenta bancaria.'),
    ])
    def seg(t, d, cta, href, loc):
        return f'<a class="seg" href="{e(href)}" data-loc="{loc}"><b>{t}</b><span>{d}</span><small>{cta} →</small></a>'
    w_marcas = wa('Hola MODALISA. Estoy desarrollando mi marca de indumentaria y quisiera conocer sus productos mayoristas.')
    segs = f"""<div class="seg"><b>ESTAMPADORES</b><span>DTF, serigrafía y sublimación.</span>
<div class="seg-links"><a href="#dtf" data-filter="algodon" data-loc="seg_estampadores">Línea algodón · DTF y serigrafía →</a><a href="#spun" data-filter="sublimacion" data-loc="seg_estampadores">Línea SPUN · sublimación →</a></div></div>
<div class="seg"><b>MARCAS PROPIAS</b><span>Prendas lisas sin etiqueta.</span>
<div class="seg-links"><a href="{e(w_marcas)}" data-loc="seg_marcas">Hablar con un asesor →</a><button type="button" data-form="marca" class="seg-btn">Quiero fabricar mi marca →</button></div></div>
<div class="seg"><b>EMPRENDEDORES</b><span>Empezá y hacé crecer tu negocio.</span>
<div class="seg-links"><a href="#catalogo" data-filter="todos" data-loc="seg_emprendedores">Ver catálogo y precios →</a><a href="guia.html" data-loc="seg_emprendedores">Guía gratuita para emprendedores →</a></div></div>"""
    img = lambda n, alt, cls='', lazy=True: (lambda w_h: f'<img class="{cls}" src="img/campana/{n}-800.webp" srcset="img/campana/{n}-800.webp 800w, img/campana/{n}-1400.webp 1400w" sizes="(max-width:860px) 100vw, 45vw" alt="{alt}" width="{w_h[0]}" height="{w_h[1]}"{" loading=\"lazy\" decoding=\"async\"" if lazy else " fetchpriority=\"high\""}>')(size(f'img/campana/{n}-800.webp'))
    linea_alg = F['remera-rio-unisex']['photos'][0]; linea_sub = F['spun-manga-larga-mujer']['photos'][0]
    out += f"""<main id="contenido">
<section class="hero">
<div class="wrap hero-in">
<div class="hero-text">
<p class="eyebrow"><span class="d-only">MODALISA — </span>Fábrica textil mayorista</p>
<h1>Fabricamos las prendas.<br>Vos creás tu marca.</h1>
<p class="lead lead-d">Remeras y buzos lisos sin etiqueta. Calidad premium y precios mayoristas directo de fábrica.</p>
<p class="lead-m">Remeras y buzos lisos sin etiqueta. Calidad premium y precios mayoristas directo de fábrica.</p>
<div class="ctas"><a class="btn btn-dark" href="#catalogo">Ver catálogo y precios</a><a class="btn btn-line d-only" href="{e(w_home)}" data-loc="hero">Hablar con un asesor</a></div>
<a class="wa-m" href="{e(w_home)}" data-loc="hero_mobile">{ICON_WA}Consultar por WhatsApp</a>
<ul class="checks d-only"><li>{ICON_OK}Fabricantes directos</li><li>{ICON_OK}Prendas sin etiqueta de marca</li><li>{ICON_OK}Precios por volumen</li><li>{ICON_OK}Envíos a todo el país</li></ul>
</div>
<div class="hero-media">{img('remeras-perchas-perspectiva', 'Remeras lisas MODALISA de colores colgadas en perchas', lazy=False)}<span class="tag">Remera Río · 15 colores</span></div>
</div>
</section>

<section class="benef" aria-label="Beneficios">
<div class="wrap benef-in">
<div><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M3 21V10l6 4V10l6 4V6l6 4v11z"/></svg><b>FABRICACIÓN PROPIA</b><span>Comprá directamente al fabricante.</span></div>
<div><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M8 3l-5 4 3 3v11h12V10l3-3-5-4c0 2-2 3-4 3S8 5 8 3z"/></svg><b>PRENDAS SIN ETIQUETA</b><span>Personalizalas con la identidad de tu marca.</span></div>
<div><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M4 20V14M10 20V9M16 20V4M22 20H2"/></svg><b>PRECIOS POR VOLUMEN</b><span>Accedé a mejores precios según la cantidad.</span></div>
<div><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M21 12a9 9 0 0 1-13.5 7.8L3 21l1.3-4.4A9 9 0 1 1 21 12z"/></svg><b>ATENCIÓN PERSONALIZADA</b><span>Te asesoramos para elegir las prendas de tu negocio.</span></div>
<div><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M2 7h12v10H2zM14 10h4l4 4v3h-8z"/></svg><b>ENVÍOS A TODO EL PAÍS</b><span>Por transporte, a cargo del comprador.</span></div>
</div>
</section>

<section class="sec" id="catalogo" aria-labelledby="cat-t">
<span id="dtf"></span><span id="spun"></span>
<div class="wrap">
<div class="sec-head"><div><h2 class="h2" id="cat-t">Encontrá las prendas<br>para tu negocio.</h2><p class="lead" style="margin:12px 0 0">Explorá nuestras líneas de fabricación y conocé los precios mayoristas.</p></div>
<p class="small" style="max-width:300px">{len(P)} productos · Precios por unidad según la cantidad total de tu pedido.</p></div>
<div class="chips" role="group" aria-label="Filtrar por categoría">{chips}</div>
<div class="grid" id="grid">
{cards}
</div>
<div class="more"><button class="btn btn-dark" id="grid-more" hidden>Ver todos los productos</button></div>
<span id="packs"></span>
<div class="promo-sec" id="primera-compra" aria-labelledby="promo-t">
<div class="promo-media">{img('remeras-tonos-tierra-verdes', 'Remeras MODALISA en tonos tierra y verdes')}</div>
<div class="promo-body">
<p class="eyebrow">Beneficio exclusivo para nuevos clientes</p>
<h2 id="promo-t">Tu primera compra tiene beneficios.</h2>
<p class="lead">Todos los meses renovamos nuestros combos promocionales para que empieces a trabajar directo de fábrica con las mejores oportunidades.</p>
<a class="btn btn-wa" href="{e(WA_PROMO)}" data-loc="promo_primera_compra">{ICON_WA}Quiero mi promoción</a>
<p class="small">Consultá los combos vigentes de este mes.</p>
</div>
</div>
<div class="vol" id="mayoristas">
<button data-form="200"><span class="big">+200</span><b>Quiero comprar más de 200 remeras</b><small>Consultar →</small></button>
<button data-form="500"><span class="big">+500</span><b>Quiero comprar más de 500 remeras</b><small>Consultar →</small></button>
<button data-form="marca"><span class="big" aria-hidden="true">✦</span><b>Quiero fabricar mi marca con MODALISA</b><small>Consultar →</small></button>
</div>
</div>
</section>

<section class="sec reviews" id="opiniones" aria-labelledby="rev-t">
<div class="wrap">
<div class="sec-head"><div><p class="eyebrow">Opiniones reales de clientes</p><h2 class="h2" id="rev-t">La confianza no se promete.<br>Se construye.</h2></div>
<p style="display:flex;align-items:center;gap:14px;margin:0"><span aria-hidden="true" style="font-size:26px;letter-spacing:4px">★★★★★</span><span style="max-width:240px">Emprendedores y marcas que eligen fabricar con MODALISA.</span></p></div>
<div class="quotes" id="quotes" data-dots="quotes-dots">{quotes}</div><div class="dots" id="quotes-dots" aria-hidden="true"></div>
<div class="masonry collapsed" id="masonry" data-dots="rev-dots" aria-label="Capturas de opiniones de clientes">{revs}</div><div class="rev-nav"><button type="button" class="rv-btn" data-rv="-1" aria-label="Opinión anterior">‹</button><span id="rev-count" aria-live="polite">1 / {F["_opiniones"]}</span><button type="button" class="rv-btn" data-rv="1" aria-label="Opinión siguiente">›</button></div>
<div class="more" style="gap:12px;flex-wrap:wrap"><button class="btn btn-line rev-more" id="rev-more">Ver las {F['_opiniones']} opiniones</button><a class="btn btn-wa" href="{e(wa('Hola MODALISA. Vi las opiniones de sus clientes y quisiera conocer sus precios mayoristas.'))}" data-loc="opiniones">Sumate a nuestros clientes</a></div>
</div>
</section>

<section class="sec" style="padding-top:0" aria-label="Líneas de producto">
<div class="wrap lines">
<a class="line" href="#dtf" data-filter="algodon"><img src="{linea_alg}" alt="Remera Río de algodón con modelo" loading="lazy" width="{size(linea_alg)[0]}" height="{size(linea_alg)[1]}" style="object-position:center 20%"><div><p class="eyebrow" style="color:#fff">Línea algodón</p><p class="t">DTF · Serigrafía · Vinilo textil · Bordado →</p><p>Prendas en algodón PREMIUM 24/1 y friza peinada</p></div></a>
<a class="line" href="#spun" data-filter="sublimacion"><img src="{linea_sub}" alt="Remera SPUN para sublimación con modelo" loading="lazy" width="{size(linea_sub)[0]}" height="{size(linea_sub)[1]}" style="object-position:center 20%"><div><p class="eyebrow" style="color:#fff">Línea sublimación</p><p class="t">SPUN 100% poliéster →</p><p>Para trabajos de sublimación · Adultos y niños</p></div></a>
</div>
</section>

<section class="sec quality" aria-labelledby="q-t">
<div class="wrap q-grid">
<div class="q-text"><h2 class="h2" id="q-t">La calidad está en los detalles.</h2><p>No te lo contamos: te lo mostramos. Así terminamos cada prenda.</p>
<ul class="q-list"><li>Cuello de rib</li><li>Algodón PREMIUM 24/1 y friza peinada</li><li>Tapa costura y tirillera de hombro a hombro en buzos</li><li>Prendas sin etiqueta de marca</li></ul></div>
{img('detalle-cuello-rib', 'Detalle del cuello de rib en remeras rosa y verde')}
{img('detalle-costuras-rib', 'Detalle de costuras y rib en remeras gris y naranja', 'low')}
</div>
</section>

<section class="sec" aria-labelledby="col-t">
<div class="wrap colors">
{img('composicion-multicolor', 'Composición de remeras MODALISA en muchos colores')}
<div><h2 id="col-t">Tu creatividad no tiene un solo color.</h2>
<p class="lead" style="margin:0;max-width:520px">Explorá nuestra variedad de colores y encontrá las prendas que mejor representan tu proyecto. La Remera Río viene en 15 colores; los colores disponibles varían según cada producto.</p>
<a class="btn btn-dark" href="productos/remera-rio-unisex.html" style="align-self:flex-start">Ver colores de la Remera Río</a>
{img('remeras-superpuestas-colores', 'Remeras de colores superpuestas', 'wide')}</div>
</div>
</section>

<section class="sec" style="background:var(--calido)" aria-labelledby="seg-t">
<div class="wrap"><h2 class="h2" id="seg-t" style="margin-bottom:28px">Tu negocio. Nuestra fabricación.</h2><div class="segs">{segs}</div></div>
</section>

<section class="sec" id="nosotros" aria-labelledby="about-t">
<div class="wrap about">
<div><h2 id="about-t">No somos intermediarios. Somos fabricantes.</h2>
<p class="tagline">“Estuvimos en tu lugar, sabemos lo que necesitás.”</p>
<p class="lead" style="margin:0 0 24px">Fabricamos prendas lisas sin etiqueta para que emprendedores y marcas creen su propia identidad. Atendemos desde Buenos Aires, con puntos de retiro en Lomas del Mirador (Zona Oeste) y Quilmes (Zona Sur), y enviamos a todo el país.</p>
<a class="btn btn-wa" href="{e(w_home)}" data-loc="nosotros">Hablar con MODALISA</a></div>
<div class="about-media" data-fabrica>
<!-- FOTOS DE FABRICACIÓN: reemplazar estas 2 imágenes por fotos reales de corte, confección y producción (img/fabrica/). Admite 2 o 4 fotos. -->
{img('remeras-tonos-tierra-verdes', 'Remeras MODALISA en tonos tierra y verdes')}{img('remeras-superpuestas-colores', 'Remeras de colores apiladas')}
</div>
</div>
</section>

<section class="sec" id="como-comprar" style="border-top:1px solid var(--gris-claro)" aria-labelledby="how-t">
<div class="wrap"><h2 class="h2" id="how-t" style="margin-bottom:36px">Cómo comprar</h2>
<ol class="steps"><li><span class="n">01</span><div><b>ELEGÍ TUS PRENDAS</b><br><span>Explorá nuestro catálogo, modelos, talles y colores.</span></div></li>
<li><span class="n">02</span><div><b>CONSULTANOS POR WHATSAPP</b><br><span>Contanos qué productos y cantidades necesitás.</span></div></li>
<li><span class="n">03</span><div><b>COORDINÁ TU COMPRA</b><br><span>Confirmamos las condiciones comerciales y coordinamos la operación.</span></div></li></ol></div>
</section>

<section class="sec" style="padding-top:0" aria-labelledby="guide-t">
<div class="wrap"><div class="guide"><div style="max-width:640px"><p class="eyebrow">Guía gratuita</p><h2 id="guide-t">¿Querés crear tu propia marca de ropa?</h2><p class="lead" style="margin:0">Aprendé cómo dar tus primeros pasos en el negocio de la indumentaria con nuestra guía gratuita para emprendedores.</p></div>
<a class="btn btn-dark" href="guia.html" data-loc="home_seccion_guia">Acceder a la guía gratuita</a></div></div>
</section>

<section class="sec" id="preguntas" style="background:var(--calido)" aria-labelledby="faq-t">
<div class="wrap faq"><h2 class="h2" id="faq-t" style="margin-bottom:28px">Preguntas frecuentes</h2>{faqs}</div>
</section>

<section class="closing" aria-labelledby="close-t">
<div class="wrap"><p class="eyebrow" style="color:#9A9A9A">MODALISA · Fábrica textil mayorista</p><h2 id="close-t">Tu negocio merece un proveedor a la altura.</h2><p>Comprá directo de fábrica. Prendas premium, precios mayoristas y atención personalizada.</p>
<div class="ctas"><a class="btn btn-light" href="#catalogo">Ver productos y precios</a><a class="btn btn-line-w" href="{e(wa('Hola MODALISA. Quiero trabajar con ustedes: quisiera conocer sus productos y precios mayoristas.'))}" data-loc="cierre">Trabajá con nosotros</a></div></div>
</section>
</main>
"""
    out += footer(root)
    out += """<dialog id="form-dlg" aria-labelledby="form-tipo"><form class="dlg" method="dialog" novalidate>
<button type="button" class="x" data-close aria-label="Cerrar">×</button>
<p class="eyebrow" style="margin:0">Pedido por volumen</p><h2 id="form-tipo">Pedido mayor a 200 unidades</h2>
<p class="small">Completá tus datos y te contactamos por WhatsApp.</p>
<label>Nombre y apellido *<input id="f-nombre" autocomplete="name" required></label>
<label>WhatsApp *<input id="f-wpp" type="tel" autocomplete="tel" inputmode="tel" required></label>
<label>Instagram de tu marca<input id="f-ig"></label>
<label>Mail<input id="f-mail" type="email" autocomplete="email"></label>
<p class="err" id="f-err" role="alert"></p>
<button class="btn btn-wa" type="submit">Enviar por WhatsApp →</button>
</form></dialog>
<script src="assets/site.js" defer></script>
</body></html>
"""
    open('index.html', 'w', encoding='utf-8').write(out)

def build_product(p):
    root = '../'; f = F[p['slug']]
    talles = f['talles'] or (F.get(p.get('talles_de', ''), {}) or {}).get('talles')
    linea = 'Línea algodón' if p['linea'] == 'algodon' else 'Línea sublimación'
    lhash = '#dtf' if p['linea'] == 'algodon' else '#spun'
    uso = 'DTF, serigrafía, vinilo textil y bordado' if p['linea'] == 'algodon' else 'sublimación'
    title = f"{p['nombre']} por mayor · Prenda lisa sin etiqueta · MODALISA"
    desc = f"{p['nombre']} lisa sin etiqueta, ideal para {uso}. {p['material']}. Talles {p['talles'].replace(' — ', ', ')}. Precio mayorista desde ${p['escalas'][-1][1]} según cantidad."
    prices = [int(v.replace('.', '')) for _, v in p['escalas']]
    photos = f['photos'] + ([f['colores']] if f['colores'] else [])
    abs_imgs = [f"{DOM}/{x}" for x in f['photos'][:4]]
    prod = {"@context": "https://schema.org", "@type": "Product", "name": p['nombre'], "image": abs_imgs, "description": p['descripcion'],
            "brand": {"@type": "Brand", "name": "MODALISA"}, "material": p['material'],
            "offers": {"@type": "AggregateOffer", "priceCurrency": "ARS", "lowPrice": min(prices), "highPrice": max(prices), "offerCount": len(prices), "url": f"{DOM}/productos/{p['slug']}.html"}}
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Inicio", "item": DOM + "/"},
        {"@type": "ListItem", "position": 2, "name": linea, "item": DOM + "/" + lhash},
        {"@type": "ListItem", "position": 3, "name": p['nombre'], "item": f"{DOM}/productos/{p['slug']}.html"}]}
    out = head(title, desc, f"productos/{p['slug']}.html", root, image=f['photos'][0] if f['photos'] else 'img/marca/og-modalisa.jpg', jsonld=[prod, bc], preload=f['photos'][0] if f['photos'] else None)
    out += header(root, home=False)
    thumbs = ''
    for i, ph in enumerate(photos):
        is_col = ph == f['colores']
        alt = f"{p['nombre']}: {'colores disponibles' if is_col else 'foto ' + str(i + 1)}"
        thumbs += f'<button type="button" data-src="{root}{ph}" aria-label="Ver {e(alt)}" aria-current="{str(i == 0).lower()}"><img src="{root}{ph}" alt="{e(alt)}" loading="lazy" width="88" height="116"></button>'
    first = photos[0]; w, hh = size(first)
    arrows = '<button class="arrow prev" type="button" aria-label="Foto anterior">‹</button><button class="arrow next" type="button" aria-label="Foto siguiente">›</button>' if len(photos) > 1 else ''
    rows = ''.join(f'<tr><td>{e(q)}</td><td>${e(v)}</td></tr>' for q, v in p['escalas'])
    qty = ''.join(f'<button class="pill" type="button" data-qty="{i}" aria-pressed="false">{e(q)}</button>' for i, (q, _) in enumerate(p['escalas']))
    sizes = ''.join(f'<button class="pill" type="button" data-size="{e(s)}" aria-pressed="false">{e(s)}</button>' for s in p['talles'].replace('·', '—').split('—') for s in [s.strip()] if s)
    un = 'por conjunto' if p.get('unidad') == 'conjunto' else 'por unidad'
    talles_html = (f'<img src="{root}{talles}" alt="Tabla de talles {e(p["nombre"])}: ancho y largo por talle" data-zoom loading="lazy" width="{size(talles)[0]}" height="{size(talles)[1]}"><p class="small" style="margin-top:8px">Tocá la tabla para verla en grande.</p>'
                   if talles else '<p class="small">Consultanos las medidas por WhatsApp: te pasamos la tabla de este producto.</p>')
    colores_html = f'<img src="{root}{f["colores"]}" alt="Colores disponibles {e(p["nombre"])}" data-zoom loading="lazy" style="margin-top:14px">' if f['colores'] else ''

    detalle = f'<p style="margin:0;color:var(--texto)">{e(p["detalle"])}</p>' if p.get('detalle') else ''
    if f['colores'] and p['slug'] in COL:
        sws = ''
        for item in COL[p['slug']]:
            nombre, hexa = item[0], item[1]
            ring = f';--r:{item[2]}' if len(item) > 2 else ''
            sws += f'<button type="button" class="sw" data-color="{e(nombre)}" aria-pressed="false" aria-label="{e(nombre)}" title="{e(nombre)}" style="--c:{hexa}{ring}"></button>'
        colores_sel = (f'<div class="csel"><div class="csel-head"><p class="csel-t">Colores <span>· {e(p["colores"])}</span></p>'
                       f'<button type="button" class="btn-palette" data-zoom="{root}{f["colores"]}" data-zoom-alt="Carta de colores {e(p["nombre"])}">{ICON_PALETTE}VER CARTA DE COLORES</button></div>'
                       f'<div class="swatches" role="group" aria-label="Elegí uno o varios colores para tu consulta (opcional)">{sws}</div>'
                       '<p class="csel-msg" id="csel-msg" aria-live="polite">Tocá uno o varios colores para sumarlos a tu consulta (opcional).</p></div>')
    else:
        colores_sel = f'<div><p style="margin:0 0 8px;font-size:13px;font-weight:700">Colores <span style="font-weight:500;color:var(--gris)">· {e(p["colores"])}</span></p></div>'
    rel = [q for q in P if q['linea'] == p['linea'] and q['slug'] != p['slug']][:4]
    related = '\n'.join(card(q, root, 'ficha_relacionados') for q in rel)
    nov = ' · <b>Novedad</b>' if p.get('novedad') else ''
    out += f"""<main id="contenido">
<div class="wrap">
<nav class="crumbs" aria-label="Ruta"><a href="{root}">Inicio</a> / <a href="{root}{lhash}">{linea}</a> / <span aria-current="page">{e(p['nombre'])}</span></nav>
<div class="pdp" id="pdp" data-name="{e(p['nombre'])}" data-line="{p['linea']}">
<div class="gallery">
<div class="thumbs" aria-label="Fotos del producto">{thumbs}</div>
<div class="stage"><img id="stage-img" src="{root}{first}" alt="{e(p['nombre'])}: foto 1" width="{w}" height="{hh}" fetchpriority="high">{arrows}<span class="count" id="count">1 / {len(photos)}</span></div>
</div>
<div class="info">
<div><p class="eyebrow" style="margin-bottom:8px">{linea}{nov}</p><h1>{e(p['nombre'])}</h1>
{copy_btn(p, root)}
<p style="margin:12px 0 0;color:var(--texto)">{e(p['descripcion'])}</p>
<p class="small" style="margin-top:10px;font-size:14px">{e(p['material'])} · Sin etiqueta de marca · Ideal para {uso}</p></div>
<div class="ptable"><table><caption>PRECIOS MAYORISTAS {un.upper()}</caption><thead><tr><th scope="col">Cantidad total</th><th scope="col">Precio</th></tr></thead><tbody>{rows}</tbody></table>
<p class="note">Podés surtir talles, colores y productos para sumar cantidad.</p></div>
{colores_sel}
<div><p style="margin:0 0 8px;font-size:13px;font-weight:700">Talle (orientativo)</p><div class="pills" role="group" aria-label="Talle">{sizes}</div>
<a href="#talles" style="display:inline-block;margin-top:10px;font-size:13px;text-decoration:underline">Ver guía de talles</a></div>
<div><p style="margin:0 0 8px;font-size:13px;font-weight:700">Cantidad aproximada</p><div class="pills" role="group" aria-label="Cantidad">{qty}</div></div>
<a class="btn btn-wa" id="pdp-wa" href="{e(wa('Hola MODALISA. Estoy interesado en ' + p['nombre'] + ' y quisiera consultar por una compra mayorista.'))}" data-loc="ficha" data-product="{e(p['nombre'])}" style="min-height:60px">{ICON_WA}Consultar por WhatsApp</a>
<p class="msg" id="pdp-msg" aria-live="polite"></p>
<p class="small">La selección solo arma tu consulta: no reserva stock ni confirma disponibilidad.</p>
</div>
</div>
</div>
<section class="extra" id="talles"><div class="wrap extra-in">
<div><h2>Características</h2><ul><li>{e(p['material'])}</li><li>Sin etiqueta de marca</li><li>Talles: {e(p['talles'])}</li><li>Colores: {e(p['colores'])}</li><li>Ideal para {uso}</li></ul>{detalle}{colores_html}</div>
<div><h2>Guía de talles</h2>{talles_html}</div>
</div></section>
<section class="related"><div class="wrap"><h2 class="h2" style="font-size:32px;margin-bottom:24px">También te puede interesar</h2><div class="grid">{related}</div></div></section>
</main>
"""
    out += footer(root, home=False)
    out += f'<script src="{root}assets/site.js" defer></script>\n</body></html>\n'
    os.makedirs('productos', exist_ok=True)
    open(f"productos/{p['slug']}.html", 'w', encoding='utf-8').write(out)

def build_meta():
    today = datetime.date.today().isoformat()
    urls = [DOM + '/', DOM + '/guia.html'] + [f"{DOM}/productos/{p['slug']}.html" for p in P]
    open('sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
                                   ''.join(f'<url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n' for u in urls) + '</urlset>\n')
    open('robots.txt', 'w').write(f'User-agent: *\nAllow: /\nDisallow: /_build/\n\nSitemap: {DOM}/sitemap.xml\n')

build_home()
for p in P: build_product(p)
build_meta()
print('ok', len(P), 'fichas')
