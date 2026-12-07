#!/usr/bin/env python3
"""Genera el blog de Visibla a partir de _agencia/articulos/*.html.

Cada artículo fuente empieza con un comentario JSON (cabecera) y sigue el cuerpo en HTML:

<!--
{"titulo": "...", "meta": "...", "fecha": "2026-10-02", "modificado": "2026-10-02",
 "categoria": "SEO local", "lectura": 7, "resumen": "...", "keyword": "...",
 "faq": [{"q": "...", "a": "..."}], "fuentes": [{"t": "...", "u": "https://..."}]}
-->
Opcional en la cabecera: "cta": {"titulo": "...", "texto": "...", "boton": "...", "wa": "..."} cambia la caja del medio de
esa guía (todas las llaves son opcionales; lo que falte sale del valor por defecto de su categoría, ver CTA_CATEGORIA).
El botón lleva a /diagnostico/ (que mide la web: no prometer ahí que revisa la ficha) y "wa" es el texto del enlace a WhatsApp.
<p>Cuerpo con <h2>, <p>, <ul>, <ol>, <table>, <blockquote> ...</p>

Salida (no editar a mano, se regenera):
  blog/<slug>/index.html   una página por artículo (URL limpia /blog/<slug>/)
  blog/index.html          listado con filtro por categoría
  404.html                 página de "no encontrada" (GitHub Pages la sirve desde la raíz)
  index.html               bloque "Guías" entre <!--BLOG:INICIO--> y <!--BLOG:FIN-->
  sitemap.xml, robots.txt (con los robots de buscadores e IA), llms.txt y llms-full.txt
  blog/tema/<tema>/index.html   página madre de cada tema (sale de _agencia/temas-madre.json; ver cargar_madres)
  /<slug>/index.html       estudios propios (_agencia/estudios/<slug>.html, misma cabecera que una guía; ver cargar_estudios)

Uso: python3 _agencia/build.py
"""
import html, json, re, sys, urllib.parse
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FUENTES = RAIZ / "_agencia" / "articulos"
ESTUDIOS = RAIZ / "_agencia" / "estudios"
MADRES_JSON = RAIZ / "_agencia" / "temas-madre.json"
INSTITUCIONAL = RAIZ / "_agencia" / "institucional"
DOMINIO = "https://posicion-seo.com"
ORG_ID = DOMINIO + "/#org"
# La organización tal como la ve Google en cada página (misma @id que el inicio)
ORG = {"@type": "Organization", "@id": ORG_ID, "name": "Visibla", "alternateName": "posicion-seo.com",
       "url": DOMINIO + "/", "logo": {"@type": "ImageObject", "url": DOMINIO + "/logo-512.png", "width": 512, "height": 512}}


def cargar_autora():
    """Si existe _agencia/autora.json, las guías van firmadas por esa persona (si no, por el equipo)."""
    p = RAIZ / "_agencia" / "autora.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


AUTORA = cargar_autora()

# Página de venta a la que lleva cada guía al final (si existe); el resto lleva al inicio
VENTA = {
    "seo-clinicas-esteticas": "/agencia-seo-clinicas-esteticas/",
    "fotos-antes-despues-clinica": "/seo-cirujanos-plasticos/",
    "publicidad-servicios-salud-colombia": "/seo-cirujanos-plasticos/",
    "directorios-medicos-seo": "/seo-medicos/",
    "seo-fisioterapia": "/seo-traumatologos/",
    "cuanto-tarda-el-seo": "/plan-seo/",
    "seo-vs-google-ads-clinicas": "/plan-seo/",
    "valor-de-un-paciente": "/plan-seo/",
    "como-elegir-agencia-seo-clinica": "/plan-seo/",
    # 29-nov-2026 (noche IA): cada guía lleva a la página que vende su tema
    "aparecer-en-chatgpt-clinica": "/posicionamiento-chatgpt-clinicas/",
    "geo-para-clinicas": "/posicionamiento-chatgpt-clinicas/",
    "contenido-ia-google": "/posicionamiento-chatgpt-clinicas/",
    "schema-clinica-medica": "/posicionamiento-chatgpt-clinicas/",
    "agencia-seo-clinicas-medellin": "/agencia-seo-clinicas-medellin/",
    "seo-oftalmologos": "/seo-medicos/",
    "seo-nutricionista": "/seo-medicos/",
    "seo-clinica-vascular": "/seo-medicos/",
    "turismo-medico-seo": "/seo-cirujanos-plasticos/",
    "perfil-empresa-google-clinica": "/seo-medicos/",
    # 30-nov-2026 (ronda 2): estudio propio
    "indice-visibilidad-ia-clinicas-colombia": "/posicionamiento-chatgpt-clinicas/",
}
PILAR = "seo-para-clinicas"


def portada(ruta_rel, titulo, kicker):
    """URL de la portada propia (1200×630), o la genérica og.png si no se pudo crear."""
    try:
        import portadas
        if portadas.asegurar(RAIZ, ruta_rel, titulo, kicker):
            return f"{DOMINIO}/{ruta_rel}"
    except Exception as err:
        print(f"aviso: sin portada para {ruta_rel} ({err})")
    return f"{DOMINIO}/og.png"
WA = "573153811567"
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]
CAMPOS = ["titulo", "meta", "fecha", "categoria", "lectura", "resumen"]

# Fuentes Geist servidas desde la propia web (/fuentes/, licencia OFL; las genera _agencia/fuentes.py).
# 'Geist Fallback' es Arial ajustada para que ocupe lo mismo que Geist: si la letra llega tarde, el texto no salta.
FUENTES_CSS = ("@font-face{font-family:'Geist';src:url(/fuentes/geist.woff2) format('woff2');font-weight:300 700;font-style:normal;font-display:swap}"
               "@font-face{font-family:'Geist Mono';src:url(/fuentes/geist-mono.woff2) format('woff2');font-weight:400 500;font-style:normal;font-display:swap}"
               "@font-face{font-family:'Geist Fallback';src:local('Arial'),local('ArialMT');font-weight:100 450;size-adjust:101.6%;ascent-override:98.92%;descent-override:29.04%;line-gap-override:0%}"
               "@font-face{font-family:'Geist Fallback';src:local('Arial'),local('ArialMT');font-weight:451 550;size-adjust:103.61%;ascent-override:97%;descent-override:28.47%;line-gap-override:0%}"
               "@font-face{font-family:'Geist Fallback';src:local('Arial Bold'),local('Arial-BoldMT');font-weight:551 900;size-adjust:99.05%;ascent-override:101.47%;descent-override:29.78%;line-gap-override:0%}"
               "@font-face{font-family:'Geist Mono Fallback';src:local('Courier New'),local('CourierNewPSMT'),local('Menlo');size-adjust:100%;ascent-override:100.5%;descent-override:29.5%;line-gap-override:0%}")
FONTS = ('<link rel="preload" href="/fuentes/geist.woff2" as="font" type="font/woff2" crossorigin>\n'
         '<link rel="preload" href="/fuentes/geist-mono.woff2" as="font" type="font/woff2" crossorigin>\n'
         f'<style>{FUENTES_CSS}</style>')
# Iconos propios (los genera _agencia/iconos.py)
ICONOS = ('<link rel="icon" href="/favicon.ico" sizes="48x48">\n'
          '<link rel="icon" href="/favicon.svg" type="image/svg+xml">\n'
          '<link rel="icon" href="/icon-192.png" type="image/png" sizes="192x192">\n'
          '<link rel="apple-touch-icon" href="/apple-touch-icon.png">')


def wa(texto):
    return f"https://wa.me/{WA}?text=" + urllib.parse.quote(texto)


def fecha_larga(f):
    a, m, d = map(int, f.split("-"))
    return f"{d} de {MESES[m - 1]} de {a}"


def e(t):
    return html.escape(str(t), quote=True)


def cargar(carpeta=FUENTES):
    arts = []
    for p in sorted(carpeta.glob("*.html")) if carpeta.exists() else []:
        txt = p.read_text(encoding="utf-8")
        m = re.match(r"\s*<!--(.*?)-->(.*)", txt, re.S)
        if not m:
            sys.exit(f"ERROR {p.name}: falta la cabecera JSON")
        try:
            cab = json.loads(m.group(1))
        except json.JSONDecodeError as err:
            sys.exit(f"ERROR {p.name}: cabecera JSON inválida ({err})")
        faltan = [c for c in CAMPOS if not cab.get(c)]
        if faltan:
            sys.exit(f"ERROR {p.name}: faltan campos {faltan}")
        cab["slug"] = p.stem
        if carpeta != FUENTES:
            cab["ruta"] = f"/{p.stem}/"  # estudios: URL en la raíz, no en /blog/
        cab.setdefault("modificado", cab["fecha"])
        cab["cuerpo"] = m.group(2).strip()
        if cab["fecha"] > date.today().isoformat():
            continue  # programado para el futuro
        arts.append(cab)
    arts.sort(key=lambda a: (a["fecha"], a["slug"]), reverse=True)
    return arts


NAV = """<div class="progress" id="progress"></div>
<nav id="nav" class="solid">
  <div class="wrap">
    <a href="/" class="logo"><i></i>Visibla</a>
    <div class="links">
      <a href="/#como">Cómo funciona</a>
      <a href="/plan-seo/">Planes</a>
      <a href="/blog/">Guías</a>
    </div>
    <a href="{wa}" target="_blank" rel="noopener" class="btn">Escribir por WhatsApp</a>
  </div>
</nav>"""

FOOTER = """<footer>
  <div class="wrap">
    <a href="/" class="logo" style="font-size:15px;color:var(--ink)"><i style="width:18px;height:18px"></i>Visibla</a>
    <div><a href="/">SEO para clínicas</a> con agentes de IA · Colombia · © {anio} · <a href="/blog/">Guías</a> · <a href="/diagnostico/">Diagnóstico gratis</a></div>
  </div>
  {{links}}
</footer>"""

JS = """<script>
const nav=document.getElementById('nav'),bar=document.getElementById('progress');
addEventListener('scroll',()=>{const h=document.documentElement;bar.style.transform='scaleX('+(h.scrollTop/(h.scrollHeight-h.clientHeight||1))+')'},{passive:true});
</script>"""


# Microsoft Clarity (proyecto "Visibla", 7-dic-2026): ver qué hacen las visitas (grabaciones y mapas de calor).
CLARITY_ID = "zpfos9e39g"
CLARITY = ('<script>(function(c,l,a,r,i,t,y){c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};'
           't=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;y=l.getElementsByTagName(r)[0];'
           'y.parentNode.insertBefore(t,y);})(window,document,"clarity","script","' + CLARITY_ID + '");</script>')


def cabeza(titulo, meta, url, extra="", imagen=None, tipo="article"):
    if titulo.endswith(" | Visibla") and len(titulo) > 60:
        titulo = titulo[:-len(" | Visibla")]  # Google corta los títulos de más de ~60 caracteres
    imagen = imagen or f"{DOMINIO}/og.png"
    return f"""<!DOCTYPE html>
<html lang="es-CO">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titulo)}</title>
<meta name="description" content="{e(meta)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="{tipo}">
<meta property="og:title" content="{e(titulo)}">
<meta property="og:description" content="{e(meta)}">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="Visibla">
<meta property="og:locale" content="es_CO">
<meta property="og:image" content="{imagen}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(titulo)}">
<meta name="twitter:card" content="summary_large_image">
{ICONOS}
{FONTS}
<link rel="stylesheet" href="/blog/blog.css">
{CLARITY}
{extra}
</head>
<body>
"""


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + "</script>"


def cta_box(a, titulo, texto, boton, nota=""):
    nota = f'\n  <p class="cta-nota">{e(nota)}</p>' if nota else ""
    return f"""<aside class="cta-in">
  <div class="mono">Visibla · diagnóstico gratis</div>
  <h3>{titulo}</h3>
  <p>{texto}</p>
  <a class="btn" href="{wa(f"Hola Visibla, leí la guía «{a['titulo']}» y quiero mi diagnóstico SEO gratis")}" target="_blank" rel="noopener">{boton} <span class="ar">→</span></a>{nota}
</aside>"""


# Caja del medio de cada guía: título según la categoría (una guía puede cambiarlo con "cta" en su cabecera).
CTA_TEXTO = ("Escribe la dirección de tu web y en menos de un minuto ves su velocidad en celular, su SEO técnico "
             "y cuántas oportunidades de mejora tiene. Gratis y sin registro.")
CTA_BOTON = "Hacer el diagnóstico gratis"
CTA_WA = "Prefiero que lo revisen conmigo por WhatsApp"
CTA_DEFECTO = "¿Tu clínica ya aparece cuando la buscan?"
CTA_CATEGORIA = {
    "SEO local": "¿Tu clínica aparece cuando la buscan en tu ciudad?",
    "SEO por ciudad": "¿Tu clínica aparece cuando la buscan en tu ciudad?",
    "SEO por especialidad": "¿Los pacientes de tu especialidad encuentran tu web?",
    "Google Maps y reseñas": "¿Tu ficha de Google y tu web están al día?",
    "Contenido y blog": "¿Google puede leer bien la web de tu clínica?",
    "Medición y resultados": "¿Sabes cómo está hoy la web de tu clínica?",
    "IA y buscadores": "¿Google y la IA pueden leer la web de tu clínica?",
}


def cta_medio(a):
    """Caja del medio con dos acciones: botón al diagnóstico de la web y enlace a WhatsApp que nombra la guía."""
    c = a.get("cta") or {}
    titulo = c.get("titulo") or CTA_CATEGORIA.get(a["categoria"], CTA_DEFECTO)
    link = wa(f"Hola Visibla, leí la guía «{a['titulo']}» y quiero mi diagnóstico SEO gratis")
    return f"""<aside class="cta-in cta-2">
  <div class="mono">Visibla · diagnóstico gratis</div>
  <h3>{e(titulo)}</h3>
  <p>{e(c.get("texto") or CTA_TEXTO)}</p>
  <div class="cta-acc">
    <a class="btn" href="/diagnostico/">{e(c.get("boton") or CTA_BOTON)} <span class="ar">→</span></a>
    <a class="cta-wa" href="{link}" target="_blank" rel="noopener">{e(c.get("wa") or CTA_WA)}</a>
  </div>
</aside>"""


# Barra fija de abajo, solo en celular (guías y páginas de venta). El espaciador evita que tape el pie.
BARRA = """<div class="barra-esp"></div>
<div class="barra-m" role="navigation" aria-label="Siguiente paso">
  <a class="btn" href="/diagnostico/">Diagnóstico gratis</a>
  <a class="btn ghost" href="/plan-seo/">Ver plan y precios</a>
</div>"""


def insertar_cta(cuerpo, a):
    """CTA suave después del 2.º <h2> (o al 40 % si hay pocos)."""
    caja = cta_medio(a)
    pos = [m.start() for m in re.finditer(r"<h2", cuerpo)]
    if len(pos) >= 3:
        i = pos[2]
        return cuerpo[:i] + caja + "\n" + cuerpo[i:]
    return cuerpo + "\n" + caja


def toc(cuerpo):
    items, n = [], 0

    def ancla(m):
        nonlocal n
        n += 1
        texto = re.sub(r"<[^>]+>", "", m.group(2))
        slug = re.sub(r"[^a-z0-9]+", "-", texto.lower().translate(str.maketrans("áéíóúñü", "aeiounu"))).strip("-")[:60] or f"s{n}"
        items.append((slug, texto))
        return f'<h2{m.group(1)} id="{slug}">{m.group(2)}</h2>'

    cuerpo = re.sub(r"<h2([^>]*)>(.*?)</h2>", ancla, cuerpo, flags=re.S)
    lista = "".join(f'<li><a href="#{s}">{e(t)}</a></li>' for s, t in items)
    return cuerpo, (f'<div class="toc" role="navigation" aria-label="En esta guía"><div class="mono">En esta guía</div><ol>{lista}</ol></div>' if len(items) >= 3 else "")


RUTAS_VENTA = {}  # ruta -> nombre corto de las páginas de venta que existen (lo llena main)


def siguiente_paso(a):
    """Enlace al final de cada guía hacia la página que vende ese servicio (o al inicio)."""
    ruta = VENTA.get(a["slug"])
    partes = []
    if ruta and ruta in RUTAS_VENTA and ruta != "/plan-seo/":
        partes.append(f'nuestro servicio de <a href="{ruta}">{e(RUTAS_VENTA[ruta])}</a>')
    partes.append('cómo trabajamos como <a href="/">agencia SEO para clínicas</a>')
    partes.append('el <a href="/plan-seo/">plan SEO de 90 días con precio fijo</a>')
    return ('<p class="siguiente">¿Prefieres que lo hagamos por ti? Mira ' + ", ".join(partes[:-1]) +
            " o " + partes[-1] + ".</p>")


# Quién contesta el WhatsApp (va junto al botón en Quiénes somos y Contacto)
RESPONDE = f"Te responde {AUTORA['nombre']}, fundadora." if AUTORA else ""


def caja_autora():
    if not AUTORA:
        return ""
    return f"""<aside class="autora">
  <div class="mono">Sobre la autora</div>
  <p><a href="/quienes-somos/"><strong>{e(AUTORA['nombre'])}</strong></a> · {e(AUTORA['cargo'])}. {e(AUTORA['bio_corta'])}</p>
  <p class="autora-dx">¿Quieres saber cómo está la web de tu clínica? <a href="/diagnostico/">Haz el diagnóstico gratis</a>.</p>
</aside>"""


def ruta_de(a):
    return a.get("ruta") or f"/blog/{a['slug']}/"


MADRES = {}  # categoría -> página madre (la llena main desde temas-madre.json)


def pagina_articulo(a, todos):
    ruta = ruta_de(a)
    url = DOMINIO + ruta
    estudio = "ruta" in a
    madre = MADRES.get(a["categoria"]) if not estudio else None
    cuerpo, indice = toc(a["cuerpo"])
    cuerpo = insertar_cta(cuerpo, a)
    faq = a.get("faq") or []
    fuentes = a.get("fuentes") or []
    pilar = [b for b in todos if b["slug"] == PILAR and a["slug"] != PILAR]
    rel = pilar + [b for b in todos if b["slug"] not in (a["slug"], PILAR) and b["categoria"] == a["categoria"]]
    rel += [b for b in todos if b["slug"] != a["slug"] and b not in rel]
    rel = rel[:3]
    img = portada(ruta.strip("/") + "/portada.jpg", a["titulo"], a.get("kicker") or a["categoria"])
    if AUTORA:
        autor = {"@type": "Person", "@id": DOMINIO + "/quienes-somos/#" + AUTORA["id"], "name": AUTORA["nombre"],
                 "url": DOMINIO + "/quienes-somos/", "jobTitle": AUTORA["cargo"], "worksFor": {"@id": ORG_ID}}
        firma = f'Por <a href="/quienes-somos/">{e(AUTORA["nombre"])}</a>'
    else:
        autor, firma = {"@type": "Organization", "name": "Equipo Visibla", "url": DOMINIO + "/"}, "Equipo Visibla"

    if estudio:
        migas = [("Inicio", DOMINIO + "/"), (a["titulo"], url)]
    else:
        migas = [("Inicio", DOMINIO + "/"), ("Guías", DOMINIO + "/blog/")]
        if madre:
            migas.append((madre["nombre"], DOMINIO + madre["ruta"]))
        migas.append((a["titulo"], url))
    esquemas = [
        {"@context": "https://schema.org", "@type": a.get("schema_tipo", "BlogPosting"), "headline": a["titulo"],
         "description": a["meta"], "datePublished": a["fecha"], "dateModified": a["modificado"],
         "inLanguage": "es-CO", "mainEntityOfPage": url,
         "author": autor, "publisher": ORG,
         "image": {"@type": "ImageObject", "url": img, "width": 1200, "height": 630},
         "about": a.get("keyword", a["categoria"])},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": n, "item": u} for i, (n, u) in enumerate(migas, 1)]},
    ]
    if madre:
        esquemas[0]["isPartOf"] = {"@type": "CollectionPage", "@id": DOMINIO + madre["ruta"], "name": madre["nombre"]}
    if a.get("dataset"):
        ds = dict(a["dataset"])
        ds.update({"@context": "https://schema.org", "@type": "Dataset", "url": url, "creator": ORG, "publisher": ORG,
                   "inLanguage": "es-CO", "isAccessibleForFree": True, "dateModified": a["modificado"],
                   "distribution": [{"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": DOMINIO + d["u"],
                                     "name": d["t"]} for d in ds.pop("archivos", [])]})
        esquemas[0]["mainEntity"] = {"@id": url + "#datos"}
        ds["@id"] = url + "#datos"
        esquemas.append(ds)
    if faq:
        esquemas.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}} for f in faq]})

    extra = "\n".join(ld(s) for s in esquemas) + f'\n<meta property="article:published_time" content="{a["fecha"]}">' \
        f'\n<meta property="article:modified_time" content="{a["modificado"]}">'

    act = f' · Actualizado el {fecha_larga(a["modificado"])}' if a["modificado"] != a["fecha"] else ""
    faq_html = ""
    if faq:
        faq_html = '<section class="faq"><h2 id="preguntas">Preguntas frecuentes</h2>' + "".join(
            f"<details><summary>{e(f['q'])}</summary><p>{e(f['a'])}</p></details>" for f in faq) + "</section>"
    fuentes_html = ""
    if fuentes:
        fuentes_html = '<section class="fuentes"><div class="mono">Fuentes</div><ol>' + "".join(
            f'<li><a href="{e(f["u"])}" target="_blank" rel="noopener nofollow">{e(f["t"])}</a></li>' for f in fuentes) + "</ol></section>"
    rel_html = ""
    if rel:
        rel_html = '<section class="rel wrap"><div class="mono">Sigue leyendo</div><div class="grid">' + "".join(tarjeta(b) for b in rel) + "</div></section>"

    if estudio:
        migas_html = f'<a href="/">Inicio</a> / {e(a.get("kicker") or "Estudio Visibla")}'
    else:
        migas_html = '<a href="/">Inicio</a> / <a href="/blog/">Guías</a> / ' + (
            f'<a href="{madre["ruta"]}">{e(a["categoria"])}</a>' if madre else e(a["categoria"]))
    parte = (f'<p class="siguiente">Esta guía es parte de <a href="{madre["ruta"]}">{e(madre["nombre"])}</a>, '
             f'la página que reúne todas las guías del tema con su lista de chequeo.</p>') if madre else ""
    return cabeza(a["titulo"] + " | Visibla", a["meta"], url, extra, img) + NAV.format(
        wa=wa(f"Hola Visibla, estoy leyendo la guía «{a['titulo']}» y quiero hablar con ustedes")) + f"""
<header class="art-head grain">
  <div class="blob b1"></div><div class="blob b2"></div><div class="frost"></div>
  <div class="art-head-in">
    <div class="crumbs mono">{migas_html}</div>
    <h1>{e(a['titulo'])}</h1>
    <p class="lead">{e(a['resumen'])}</p>
    <div class="meta mono">{firma} · {fecha_larga(a['fecha'])}{act} · {a['lectura']} min de lectura</div>
  </div>
</header>
<main class="art">
  {indice}
  <article class="prosa">
{cuerpo}
  </article>
  {faq_html}
  {caja_autora()}
  {parte}
  {siguiente_paso(a)}
  {cta_box(a, "Hagamos visible tu clínica.", "Una conversación corta por WhatsApp: revisamos tu web, tu ficha de Google y tus reseñas, y te decimos por dónde empezar.", "Escribir por WhatsApp")}
  {fuentes_html}
</main>
{rel_html}
{FOOTER.format(anio=date.today().year)}
{BARRA}
{JS}
</body>
</html>
"""


def tarjeta(a):
    return f"""<a class="post" href="{ruta_de(a)}" data-cat="{e(a['categoria'])}">
  <span class="chip">{e(a['categoria'])}</span>
  <h3>{e(a['titulo'])}</h3>
  <p>{e(a['resumen'])}</p>
  <span class="mono when">{fecha_larga(a['fecha'])} · {a['lectura']} min</span>
</a>"""


def pagina_listado(arts):
    url = f"{DOMINIO}/blog/"
    cats = sorted({a["categoria"] for a in arts})
    chips = '<button class="tab on" data-c="">Todas</button>' + "".join(f'<button class="tab" data-c="{e(c)}">{e(c)}</button>' for c in cats)
    esquema = {"@context": "https://schema.org", "@type": "Blog", "name": "Guías de SEO para clínicas · Visibla",
               "url": url, "inLanguage": "es-CO",
               "blogPost": [{"@type": "BlogPosting", "headline": a["titulo"], "url": f"{DOMINIO}/blog/{a['slug']}/",
                             "datePublished": a["fecha"]} for a in arts[:30]]}
    temas_html = ""
    if MADRES:
        temas_html = ('<h2 class="lp-k mono" style="margin-bottom:14px">Guías por tema</h2>\n  <div class="tabs">' + "".join(
            f'<a class="tab" href="{m["ruta"]}">{e(m["nombre"])}</a>' for m in MADRES.values()) + "</div>")
    titulo = "Guías de SEO para clínicas en Colombia | Visibla"
    meta = "Guías prácticas para que tu clínica aparezca en Google: ficha de Google, reseñas, contenido médico, medición y más. Escritas para dueños de clínicas."
    return cabeza(titulo, meta, url, ld(esquema)) + NAV.format(wa=wa("Hola Visibla, vengo de las guías de SEO para clínicas y quiero hablar con ustedes")) + f"""
<header class="art-head grain list-head">
  <div class="blob b1"></div><div class="blob b2"></div><div class="frost"></div>
  <div class="art-head-in">
    <div class="mono crumbs">Guías Visibla</div>
    <h1>Que Google encuentre tu clínica, paso a paso.</h1>
    <p class="lead">Guías prácticas para dueños y directores de clínicas en Colombia. Sin tecnicismos, con lo que de verdad trae pacientes.</p>
  </div>
</header>
<main class="wrap listado">
  <a class="franja" href="/diagnostico/">
    <span><b>¿Cómo está la web de tu clínica?</b> Mídela en menos de un minuto: velocidad en celular y SEO técnico, con datos de Google.</span>
    <span class="btn">Hacer el diagnóstico gratis <span class="ar">→</span></span>
  </a>
  {temas_html}
  <h2 class="lp-k mono" style="margin-bottom:14px">Todas las guías de SEO para clínicas</h2>
  <div class="tabs" id="tabs">{chips}</div>
  <div class="grid" id="posts">
{chr(10).join(tarjeta(a) for a in arts)}
  </div>
</main>
{FOOTER.format(anio=date.today().year)}
{JS}
<script>
document.getElementById('tabs').addEventListener('click',ev=>{{
  const b=ev.target.closest('.tab');if(!b)return;
  document.querySelectorAll('#tabs .tab').forEach(t=>t.classList.toggle('on',t===b));
  document.querySelectorAll('#posts .post').forEach(p=>p.style.display=(!b.dataset.c||p.dataset.cat===b.dataset.c)?'':'none');
}});
</script>
</body>
</html>
"""


def cargar_madres():
    """Páginas madre por tema: _agencia/temas-madre.json, una por categoría de guía.
    Cada una: {"slug", "categoria" (igual a la de las guías), "nombre", "titulo", "meta", "h1", "sub", "encorto",
    "fecha", "modificado", "chequeo": [{"slug": guía, "accion": "qué revisar, en una frase"}], "estudios": [slugs]}.
    Todas las guías de esa categoría salen solas en la madre; cada guía enlaza de vuelta a su madre (migas y al final)."""
    if not MADRES_JSON.exists():
        return []
    out = json.loads(MADRES_JSON.read_text(encoding="utf-8"))
    for m in out:
        faltan = [c for c in ("slug", "categoria", "nombre", "titulo", "meta", "h1", "encorto", "fecha") if not m.get(c)]
        if faltan:
            sys.exit(f"ERROR temas-madre.json ({m.get('slug')}): faltan campos {faltan}")
        m["ruta"] = f"/blog/tema/{m['slug']}/"
        m.setdefault("modificado", m["fecha"])
    return out


def pagina_madre(m, arts, estudios):
    url = DOMINIO + m["ruta"]
    hijas = [a for a in arts if a["categoria"] == m["categoria"]]
    por_slug = {a["slug"]: a for a in hijas}
    est = [x for x in estudios if x["slug"] in (m.get("estudios") or [])]
    items = [c for c in m.get("chequeo") or [] if c["slug"] in por_slug]
    img = portada(m["ruta"].strip("/") + "/portada.jpg", m["h1"], "Guías por tema")
    esquemas = [
        {"@context": "https://schema.org", "@type": "CollectionPage", "@id": url, "name": m["h1"], "url": url,
         "description": m["encorto"], "inLanguage": "es-CO", "dateModified": m["modificado"], "publisher": ORG,
         "isPartOf": {"@type": "Blog", "@id": DOMINIO + "/blog/", "name": "Guías de SEO para clínicas · Visibla"},
         "mainEntity": {"@type": "ItemList", "numberOfItems": len(hijas) + len(est), "itemListElement": [
             {"@type": "ListItem", "position": i, "url": DOMINIO + ruta_de(a), "name": a["titulo"]}
             for i, a in enumerate(est + hijas, 1)]}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Inicio", "item": DOMINIO + "/"},
            {"@type": "ListItem", "position": 2, "name": "Guías", "item": DOMINIO + "/blog/"},
            {"@type": "ListItem", "position": 3, "name": m["nombre"], "item": url}]}]
    chequeo = ""
    if items:
        chequeo = (f'<h2>Lista de chequeo: {e(m["nombre"])}</h2>\n<p>Una tarea por guía, en el orden en que conviene revisarlas. '
                   'Si ya la tienes resuelta, pasa a la siguiente; si no, la guía explica cómo hacerla.</p>\n<ol>' + "".join(
                       f'<li>{e(c["accion"])} <a href="{ruta_de(por_slug[c["slug"]])}">{e(por_slug[c["slug"]]["titulo"])}</a>.</li>'
                       for c in items) + "</ol>")
    est_html = ""
    if est:
        est_html = ("<h2>Datos propios de Visibla sobre este tema</h2>\n" + "".join(
            f'<p><a href="{ruta_de(x)}"><strong>{e(x["titulo"])}</strong></a>. {e(x["resumen"])}</p>' for x in est))
    otras = [x for x in MADRES.values() if x["slug"] != m["slug"]]
    otras_html = ('<h2>Otros temas</h2>\n<p>' + " · ".join(f'<a href="{x["ruta"]}">{e(x["nombre"])}</a>' for x in otras) + "</p>") if otras else ""
    sub = f'<p class="lead">{e(m["sub"])}</p>' if m.get("sub") else ""
    tarjetas = "".join(tarjeta(a) for a in est + hijas)
    return cabeza(m["titulo"], m["meta"], url, "\n".join(ld(x) for x in esquemas), img, "website") + NAV.format(
        wa=wa(f"Hola Visibla, estoy leyendo las guías de «{m['nombre']}» y quiero hablar con ustedes")) + f"""
<header class="art-head grain">
  <div class="blob b1"></div><div class="blob b2"></div><div class="frost"></div>
  <div class="art-head-in">
    <div class="crumbs mono"><a href="/">Inicio</a> / <a href="/blog/">Guías</a> / {e(m['nombre'])}</div>
    <h1>{e(m['h1'])}</h1>
    {sub}
    <div class="meta mono">Visibla · {len(hijas)} guías · Actualizado el {fecha_larga(m['modificado'])}</div>
  </div>
</header>
<main class="art">
  <article class="prosa">
<p class="nota"><strong>En corto:</strong> {e(m['encorto'])}</p>
{chequeo}
{est_html}
{otras_html}
  </article>
</main>
<section class="rel wrap"><div class="mono">Todas las guías de este tema</div><div class="grid">{tarjetas}</div></section>
{FOOTER.format(anio=date.today().year)}
{BARRA}
{JS}
</body>
</html>
"""


def bloque_home(arts):
    if not arts:
        return ""
    return f"""<!--BLOG:INICIO-->
<section class="guias" id="guias">
  <div class="wrap">
    <div class="mono" style="color:var(--steel-deep)">Guías para clínicas</div>
    <h2 class="guias-h">Guías de SEO para clínicas: lo que aprendemos posicionándolas.</h2>
    <div class="guias-grid">
{chr(10).join(tarjeta(a) for a in arts[:3])}
    </div>
    <a class="btn ghost" href="/blog/">Ver todas las guías <span class="ar">→</span></a>
  </div>
</section>
<!--BLOG:FIN-->"""


# Landing /plan-seo/ (HTML a mano, con precios): ruta, texto del enlace, fecha de su última edición (cambiarla al editarla)
PLAN_SEO = ("/plan-seo/", "Plan SEO de 90 días", "2026-11-09")


def cargar_institucional():
    """Páginas fijas de la marca (quiénes somos, contacto, privacidad): _agencia/institucional/<slug>.html
    con cabecera JSON {titulo, meta, h1, sub, corto, tipo (AboutPage|ContactPage|WebPage), orden, fecha, modificado}."""
    out = []
    for p in sorted(INSTITUCIONAL.glob("*.html")) if INSTITUCIONAL.exists() else []:
        m = re.match(r"\s*<!--(.*?)-->(.*)", p.read_text(encoding="utf-8"), re.S)
        if not m:
            sys.exit(f"ERROR institucional/{p.name}: falta la cabecera JSON")
        d = json.loads(m.group(1))
        faltan = [c for c in ("titulo", "meta", "h1", "corto", "fecha") if not d.get(c)]
        if faltan:
            sys.exit(f"ERROR institucional/{p.name}: faltan campos {faltan}")
        d.update(slug=p.stem, ruta=f"/{p.stem}/", cuerpo=m.group(2).strip())
        d.setdefault("modificado", d["fecha"])
        out.append(d)
    return sorted(out, key=lambda d: d.get("orden", 9))


def pagina_institucional(d):
    url = DOMINIO + d["ruta"]
    img = portada(f"{d['slug']}/portada.jpg", d["h1"], "Visibla")
    pagina = {"@context": "https://schema.org", "@type": d.get("tipo", "WebPage"), "name": d["h1"], "url": url,
              "description": d["meta"], "inLanguage": "es-CO", "dateModified": d["modificado"],
              "isPartOf": {"@type": "WebSite", "@id": DOMINIO + "/#web"}, "about": {"@id": ORG_ID}}
    esquemas = [pagina, {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Inicio", "item": DOMINIO + "/"},
        {"@type": "ListItem", "position": 2, "name": d["corto"], "item": url}]}]
    if d.get("tipo") == "AboutPage":
        org = dict(ORG, **{"@context": "https://schema.org", "description": d["meta"],
                          "areaServed": {"@type": "Country", "name": "Colombia"},
                          "telephone": "+57 315 381 1567"})
        if AUTORA:
            persona = {"@type": "Person", "@id": DOMINIO + "/quienes-somos/#" + AUTORA["id"], "name": AUTORA["nombre"],
                       "jobTitle": AUTORA["cargo"], "url": url, "worksFor": {"@id": ORG_ID},
                       "knowsAbout": AUTORA.get("sabe_de", [])}
            org["founder"] = persona
            pagina["mainEntity"] = persona
        esquemas.append(org)
    if d.get("tipo") == "ContactPage":
        pagina["mainEntity"] = {"@id": ORG_ID, "@type": "Organization", "name": "Visibla",
                                "contactPoint": {"@type": "ContactPoint", "telephone": "+57 315 381 1567",
                                                 "contactType": "sales", "availableLanguage": "es", "areaServed": "CO"}}
    sub = f'<p class="lead">{e(d["sub"])}</p>' if d.get("sub") else ""
    sub += f'\n    <div class="meta mono">Visibla · Actualizado el {fecha_larga(d["modificado"])}</div>'
    encorto = f'<p class="nota"><strong>En corto:</strong> {e(d["encorto"])}</p>\n' if d.get("encorto") else ""
    if d.get("encorto"):
        pagina["description"] = d["encorto"]
    msg = f"Hola Visibla, vengo de la página «{d['corto']}» y quiero hablar con ustedes"
    return cabeza(d["titulo"] + " | Visibla", d["meta"], url, "\n".join(ld(s) for s in esquemas), img, "website") + NAV.format(
        wa=wa(msg)) + f"""
<header class="art-head grain">
  <div class="blob b1"></div><div class="blob b2"></div><div class="frost"></div>
  <div class="art-head-in">
    <div class="crumbs mono"><a href="/">Inicio</a> / {e(d['corto'])}</div>
    <h1>{e(d['h1'])}</h1>
    {sub}
  </div>
</header>
<main class="art inst">
  <article class="prosa">
{encorto}{d['cuerpo']}
  </article>
  {cta_box({'titulo': d['h1']}, "Hagamos visible tu clínica.", "Una conversación corta por WhatsApp: revisamos tu web, tu ficha de Google y tus reseñas, y te decimos por dónde empezar.", "Escribir por WhatsApp", RESPONDE).replace(wa("Hola Visibla, leí la guía «" + d['h1'] + "» y quiero mi diagnóstico SEO gratis"), wa(msg))}
</main>
{FOOTER.format(anio=date.today().year)}
{JS}
</body>
</html>
"""


INST = []  # páginas institucionales cargadas (las llena main)
ESTUDIOS_CARGADOS = []  # estudios propios (los llena main)


def enlaces_footer(pags):
    grupos = [("Especialidades", "especialidad"), ("Ciudades", "ciudad"), ("Servicios", "servicio"), ("Casos", "caso")]
    cols = []
    for nombre, tipo in grupos:
        items = [p for p in pags if p["tipo"] == tipo]
        if items:
            cols.append(f'<div><div class="mono">{nombre}</div>' + "".join(
                f'<a href="{p["ruta"]}">{e(p.get("corto") or p["h1"])}</a>' for p in items) + "</div>")
    # landing de venta hecha a mano (no sale de paginas/*.json)
    cols.append(f'<div><div class="mono">Precios</div><a href="{PLAN_SEO[0]}">{PLAN_SEO[1]}</a></div>')
    if INST:
        cols.append('<div><div class="mono">Visibla</div>' + "".join(
            f'<a href="{d["ruta"]}">{e(d["corto"])}</a>' for d in INST) + '<a href="/blog/">Guías</a>' + "".join(
            f'<a href="{x["ruta"]}">{e(x.get("corto") or x["titulo"])}</a>' for x in ESTUDIOS_CARGADOS) + "</div>")
    return f'<div class="wrap foot-links">{"".join(cols)}</div>' if cols else ""


def pagina_404():
    """404.html en la raíz: GitHub Pages la muestra cuando alguien abre una dirección que no existe."""
    cab = cabeza("Página no encontrada | Visibla", "Esta dirección no existe en la web de Visibla.", DOMINIO + "/404.html",
                 '<meta name="robots" content="noindex">', tipo="website")
    cab = re.sub(r'<link rel="canonical"[^>]*>\n|<meta property="og:url"[^>]*>\n', "", cab)
    return cab + NAV.format(wa=wa("Hola Visibla, quiero hablar con ustedes")) + f"""
<header class="art-head grain e404">
  <div class="blob b1"></div><div class="blob b2"></div><div class="frost"></div>
  <div class="art-head-in">
    <div class="crumbs mono">Error 404</div>
    <h1>Esta página no existe.</h1>
    <p class="lead">Puede que la dirección esté mal escrita o que la hayamos movido. Desde aquí llegas a lo importante.</p>
    <div class="lp-ctas">
      <a class="btn" href="/">Ir al inicio <span class="ar">→</span></a>
      <a class="btn ghost" href="/diagnostico/">Diagnóstico gratis de mi web</a>
    </div>
  </div>
</header>
{FOOTER.format(anio=date.today().year)}
{JS}
</body>
</html>
"""


# Robots que pueden leer la web (buscadores y asistentes de IA). Todos con permiso; el resto entra por "*".
ROBOTS = ["Googlebot", "Bingbot", "GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot",
          "Claude-User", "PerplexityBot", "Perplexity-User", "Google-Extended", "Applebot", "Applebot-Extended"]


def robots_txt():
    bloques = "".join(f"User-agent: {r}\nAllow: /\n\n" for r in ROBOTS)
    return (f"# Visibla (posicion-seo.com): buscadores y asistentes de IA pueden leer toda la web.\n\n{bloques}"
            f"User-agent: *\nAllow: /\n\nSitemap: {DOMINIO}/sitemap.xml\n")


def texto_plano(h):
    """HTML → texto corrido para llms-full.txt (los enlaces quedan como «texto (url)»)."""
    h = re.sub(r'<a [^>]*href="(/[^"]*)"[^>]*>(.*?)</a>', lambda m: f"{m.group(2)} ({DOMINIO}{m.group(1)})", h, flags=re.S)
    h = re.sub(r"<li[^>]*>", "\n- ", h)
    h = re.sub(r"</(p|h2|h3|ol|ul|table|tr)>", "\n", h)
    h = re.sub(r"<h[23][^>]*>", "\n### ", h)
    h = re.sub(r"<[^>]+>", "", h)
    h = html.unescape(h)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(l.strip() for l in h.splitlines())).strip()


SIN_CIFRAS = f"Los precios están publicados en {DOMINIO}/plan-seo/ (plan de 90 días con precio fijo)."


def sin_cifras(t):
    """En llms-full.txt los precios no se repiten: se remite a /plan-seo/, que es donde viven."""
    return SIN_CIFRAS if "$" in t else t


def faq_inicio():
    """Preguntas frecuentes del inicio, leídas de su FAQPage (el inicio es HTML a mano)."""
    h = (RAIZ / "index.html").read_text(encoding="utf-8")
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', h, re.S):
        d = json.loads(m.group(1))
        if d.get("@type") == "FAQPage":
            return [(q["name"], q["acceptedAnswer"]["text"]) for q in d["mainEntity"]]
    return []


def llms_full(pags, arts, estudios=()):
    out = ["# Visibla · versión completa para asistentes de IA\n",
           "> Agencia de SEO con agentes de IA para clínicas y médicos en Colombia. Marca: Visibla. Web: https://posicion-seo.com "
           "(el dominio no es el nombre de la marca). Fundadora: Laura Mesa. Contacto: WhatsApp +57 315 381 1567. "
           f"Resumen corto en {DOMINIO}/llms.txt. Todo lo de aquí sale de lo que ya está publicado en la web.\n",
           sobre_visibla(pags)]
    for d in INST:
        out.append(f"## {d['h1']} ({DOMINIO}{d['ruta']})\n\n" + (f"En corto: {d['encorto']}\n\n" if d.get("encorto") else "") +
                   texto_plano(d["cuerpo"]) + "\n")
    faq = faq_inicio()
    if faq:
        out.append(f"## Preguntas frecuentes sobre Visibla y el SEO para clínicas ({DOMINIO}/#preguntas)\n\n" +
                   "\n\n".join(f"### {q}\n{sin_cifras(a)}" for q, a in faq) + "\n")
    out.append(f"## Planes\n\nDos planes de 90 días con precio fijo: SEO 90 días y SEO + gestión de Google Ads (la inversión en "
               f"anuncios va aparte). El diagnóstico de la web es gratis ({DOMINIO}/diagnostico/). {SIN_CIFRAS}\n")
    for titulo, tipos in (("Servicios, especialidades y ciudades", ("servicio", "especialidad", "ciudad")), ("Casos publicados", ("caso",))):
        out.append(f"## {titulo}\n")
        for p in [p for p in pags if p["tipo"] in tipos]:
            bloque = [f"### {p['h1']}", f"URL: {DOMINIO}{p['ruta']}", f"En corto: {p.get('encorto') or p['sub']}"]
            if p.get("incluye"):
                bloque.append("Qué incluye: " + "; ".join(f"{i['t']}: {i['p']}" for i in p["incluye"]))
            for f in p.get("faq") or []:
                bloque.append(f"- {f['q']} {sin_cifras(f['a'])}")
            out.append("\n".join(bloque) + "\n")
    for x in estudios:
        out.append(f"## {x['titulo']} ({DOMINIO}{x['ruta']})\n\n{x['resumen']}\n\n" + texto_plano(x["cuerpo"]) + "\n")
    out.append("## Guías\n")
    for a in arts:
        bloque = [f"### {a['titulo']}", f"URL: {DOMINIO}/blog/{a['slug']}/", a["resumen"]]
        for f in a.get("faq") or []:
            bloque.append(f"- {f['q']} {sin_cifras(f['a'])}")
        out.append("\n".join(bloque) + "\n")
    return "\n".join(out)


def sobre_visibla(pags):
    """Bloque para llms.txt: quién es Visibla, sin dejar lugar a confusiones con marcas parecidas."""
    casos = [p for p in pags if p["tipo"] == "caso" and p.get("cliente")]
    lineas = [
        "- Nombre: Visibla (con «a» al final). Su web es posicion-seo.com: el dominio no es el nombre de la marca.",
        "- Qué es: agencia colombiana de SEO para clínicas y médicos (estética, cirugía plástica, vascular, dermatología, "
        "odontología y más). Trabaja de forma remota con clínicas de toda Colombia.",
        "- Cómo trabaja: un equipo de agentes de IA investiga lo que buscan los pacientes, escribe, edita, verifica lo médico "
        "y publica cada mañana; además cuida la ficha de Google y las reseñas, y mide cuántas personas escriben por WhatsApp.",
    ]
    if AUTORA:
        lineas.append(f"- Fundadora: {AUTORA['nombre']}. {AUTORA['bio_corta']} ({DOMINIO}/quienes-somos/)")
    if casos:
        lineas.append("- Clínicas con caso publicado: " + "; ".join(
            f"{p['cliente']['nombre']} ({p['cliente']['url']}, caso en {DOMINIO}{p['ruta']})" for p in casos) + ".")
    lineas.append("- Contacto: WhatsApp +57 315 381 1567 (https://wa.me/573153811567).")
    return "## Sobre Visibla\n\n" + "\n".join(lineas) + "\n\n"


def main():
    global FOOTER, INST, ESTUDIOS_CARGADOS
    import paginas
    arts = cargar()
    estudios = cargar(ESTUDIOS)
    ESTUDIOS_CARGADOS = estudios
    madres = cargar_madres()
    MADRES.update({m["categoria"]: m for m in madres})
    sin_madre = sorted({a["categoria"] for a in arts} - set(MADRES))
    if madres and sin_madre:
        print(f"aviso: categorías sin página madre en temas-madre.json: {sin_madre}")
    INST = cargar_institucional()
    previas = paginas.cargar(RAIZ)
    RUTAS_VENTA.update({p["ruta"]: ("SEO para " + p["corto"].lower()) if p["tipo"] == "especialidad" and p.get("corto")
                        else p["h1"].split(":")[0] for p in previas if p["tipo"] != "caso"})
    FOOTER = FOOTER.replace("{{links}}", enlaces_footer(previas))
    for a in arts:
        d = RAIZ / "blog" / a["slug"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(pagina_articulo(a, arts), encoding="utf-8")
    for x in estudios:
        d = RAIZ / x["slug"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(pagina_articulo(x, arts), encoding="utf-8")
    for m in madres:
        d = RAIZ / m["ruta"].strip("/")
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(pagina_madre(m, arts, estudios), encoding="utf-8")
    (RAIZ / "blog" / "index.html").write_text(pagina_listado(arts), encoding="utf-8")
    for d in INST:
        (RAIZ / d["slug"]).mkdir(parents=True, exist_ok=True)
        (RAIZ / d["slug"] / "index.html").write_text(pagina_institucional(d), encoding="utf-8")

    (RAIZ / "404.html").write_text(pagina_404(), encoding="utf-8")

    home = RAIZ / "index.html"
    h = home.read_text(encoding="utf-8")
    if "<!--BLOG:INICIO-->" in h:
        h = re.sub(r"<!--BLOG:INICIO-->.*?<!--BLOG:FIN-->", lambda _: bloque_home(arts), h, flags=re.S)
        home.write_text(h, encoding="utf-8")

    pags = paginas.generar(RAIZ, arts, sys.modules[__name__])
    if "<!--PAGINAS:INICIO-->" in h:
        h = re.sub(r"<!--PAGINAS:INICIO-->.*?<!--PAGINAS:FIN-->", lambda _: "<!--PAGINAS:INICIO-->" + enlaces_footer(pags) + "<!--PAGINAS:FIN-->", h, flags=re.S)
        home.write_text(h, encoding="utf-8")

    hoy = date.today().isoformat()
    ult = max([a["modificado"] for a in arts] or [hoy])
    urls = [(f"{DOMINIO}/", ult), (f"{DOMINIO}/blog/", ult)] + [(f"{DOMINIO}/blog/{a['slug']}/", a["modificado"]) for a in arts] + \
        [(DOMINIO + p["ruta"], p["modificado"]) for p in pags] + [(DOMINIO + d["ruta"], d["modificado"]) for d in INST] + \
        [(DOMINIO + x["ruta"], x["modificado"]) for x in estudios] + \
        [(DOMINIO + m["ruta"], max([m["modificado"]] + [a["modificado"] for a in arts if a["categoria"] == m["categoria"]])) for m in madres] + \
        [(f"{DOMINIO}/diagnostico/", ult), (DOMINIO + PLAN_SEO[0], PLAN_SEO[2])]
    (RAIZ / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        "".join(f"  <url><loc>{u}</loc><lastmod>{m}</lastmod></url>\n" for u, m in urls) + "</urlset>\n", encoding="utf-8")
    (RAIZ / "robots.txt").write_text(robots_txt(), encoding="utf-8")
    (RAIZ / "llms.txt").write_text(
        "# Visibla\n\n> Agencia de SEO con agentes de IA para clínicas en Colombia (web: posicion-seo.com). Publica contenido diario revisado, "
        "cuida la ficha de Google y las reseñas, y mide los contactos por WhatsApp. Contacto: WhatsApp +57 315 381 1567.\n\n" +
        sobre_visibla(pags) +
        f"## Planes y precios\n\nVisibla ofrece dos planes, los dos de 90 días y con precio fijo publicado en {DOMINIO}{PLAN_SEO[0]} (pesos colombianos):\n\n"
        "- SEO 90 días: $500.000 el primer mes y $300.000 los meses 2 y 3. Total de los 90 días: $1.100.000. "
        "Incluye diagnóstico y arreglos técnicos de la web, ficha de Google y plan de reseñas, contenido con agentes de IA revisado antes de publicar, "
        "medición de visitas y clics a WhatsApp e informe mensual.\n"
        "- SEO + Google Ads: $1.500.000 el primer mes y $900.000 los meses 2 y 3. Total de los 90 días: $3.300.000. "
        "Incluye todo lo del plan SEO 90 días más la creación y gestión de la campaña de Google Ads. La inversión en anuncios va aparte y se paga directo a Google.\n"
        "- El diagnóstico de la web es gratis. No hay otros planes.\n\n" +
        f"## Páginas principales\n\n- [Inicio: agencia SEO para clínicas]({DOMINIO}/)\n- [Guías de SEO para clínicas]({DOMINIO}/blog/)\n- [Diagnóstico SEO gratis]({DOMINIO}/diagnostico/)\n"
        f"- [Plan SEO de 90 días para clínicas, con precios]({DOMINIO}{PLAN_SEO[0]}): solo SEO $500.000 el primer mes y $300.000 los meses 2 y 3 ($1.100.000 en total); "
        "SEO + gestión de Google Ads $1.500.000 el primer mes y $900.000 los meses 2 y 3 ($3.300.000 en total; pesos colombianos; la inversión en anuncios va aparte).\n" +
        "".join(f"- [{d['h1']}]({DOMINIO}{d['ruta']}): {d['meta']}\n" for d in INST) +
        "\n## Servicios y casos\n\n" +
        "".join(f"- [{p['h1']}]({DOMINIO}{p['ruta']}): {p.get('encorto') or p['meta']}\n" for p in pags) +
        "\n## Preguntas frecuentes\n\n" + "".join(f"- [{q}]({DOMINIO}/#preguntas)\n" for q, _ in faq_inicio()) +
        f"\nRespuestas completas, servicios y casos con sus preguntas frecuentes: {DOMINIO}/llms-full.txt\n" +
        ("\n## Estudios y datos abiertos de Visibla\n\n" + "".join(f"- [{x['titulo']}]({DOMINIO}{x['ruta']}): {x['resumen']}\n" for x in estudios)
         if estudios else "") +
        ("\n## Guías por tema (páginas madre)\n\n" + "".join(f"- [{m['h1']}]({DOMINIO}{m['ruta']}): {m['encorto']}\n" for m in madres)
         if madres else "") +
        "\n## Guías\n\n" +
        "".join(f"- [{a['titulo']}]({DOMINIO}/blog/{a['slug']}/): {a['resumen']}\n" for a in arts), encoding="utf-8")
    (RAIZ / "llms-full.txt").write_text(llms_full(pags, arts, estudios), encoding="utf-8")
    print(f"OK · {len(arts)} artículos · {len(estudios)} estudios · {len(madres)} madres · {len(pags)} páginas · "
          f"{len(INST)} institucionales · sitemap con {len(urls)} URLs")


if __name__ == "__main__":
    main()
