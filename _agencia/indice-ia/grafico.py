"""Gráfico del Índice de visibilidad en IA (SVG con licencia CC BY 4.0).
Uso: python3 _agencia/indice-ia/grafico.py <edicion AAAA-MM>  → datos/indice-ia-<edicion>-grafico.svg
Lee _agencia/indice-ia/resumen-<edicion>.json. Barras: % de todas las fuentes por tipo de fuente."""
import json, sys
from pathlib import Path
AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent
MESES = ["ene.", "feb.", "mar.", "abr.", "may.", "jun.", "jul.", "ago.", "sep.", "oct.", "nov.", "dic."]


def svg(ed):
    S = json.loads((AQUI / f"resumen-{ed}.json").read_text(encoding="utf-8"))
    N, cp = S["fuentes"], S["cat_pais"]
    def n(cat, pais=None):
        return sum(v for k, v in cp.items() if k.split("|")[0] == cat and (pais is None or k.split("|")[1] == pais))
    filas = [("Directorios y plataformas de reserva", n("directorio"), False),
             ("Medios de comunicación", n("medio"), False),
             ("Universidades y revistas científicas", n("academico"), False),
             ("Portales de salud, sociedades y entidades", n("info_salud"), False),
             ("Webs de clínicas de otros países", n("prestador", "EXT"), False),
             ("Otros (tiendas, cursos, redes, blogs)", n("otros") + n("redes"), False),
             ("Webs de clínicas y médicos colombianos", n("prestador", "CO"), True)]
    assert sum(f[1] for f in filas) == N
    a, m = ed.split("-")
    W, x0, bw, top, h, gap = 780, 316, 380, 118, 26, 14
    H = top + len(filas) * (h + gap) + 62
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" '
           f'aria-labelledby="t-indice d-indice" font-family="Geist, Arial, Helvetica, sans-serif">',
           '<title id="t-indice">¿Qué fuentes devuelve el buscador de la IA cuando preguntas por clínicas en Colombia?</title>',
           f'<desc id="d-indice">Porcentaje de {N} fuentes devueltas para {S["preguntas"]} preguntas de compra en 5 ciudades. '
           + "; ".join(f"{t}: {100*v/N:.1f} %".replace(".", ",") for t, v, _ in filas) + '.</desc>',
           f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
           '<text x="24" y="40" font-size="20" font-weight="600" fill="#0c0e11">¿Qué fuentes devuelve el buscador de la IA</text>',
           '<text x="24" y="66" font-size="20" font-weight="600" fill="#0c0e11">cuando preguntas por clínicas en Colombia?</text>',
           f'<text x="24" y="92" font-size="13" fill="#6b7480">% de {N:,} fuentes · {S["preguntas"]} preguntas de compra · 5 ciudades · 8 especialidades · {S["fecha_consulta"][8:]}-{S["fecha_consulta"][5:7]}-{S["fecha_consulta"][:4]}</text>'.replace(",", ".")]
    mx = max(f[1] for f in filas)
    for i, (t, v, dest) in enumerate(filas):
        y = top + i * (h + gap)
        w = max(3, bw * v / mx)
        col = "#3d5266" if dest else "#7d93ab"
        peso = "600" if dest else "400"
        pct = f"{100*v/N:.1f} %".replace(".", ",")
        out.append(f'<g><title>{t}: {pct} ({v} de {N} fuentes)</title>'
                   f'<text x="{x0-12}" y="{y+h/2+5}" font-size="14" text-anchor="end" fill="#0c0e11" font-weight="{peso}">{t}</text>'
                   f'<path d="M{x0},{y} h{w-4:.1f} a4,4 0 0 1 4,4 v{h-8} a4,4 0 0 1 -4,4 h-{w-4:.1f} z" fill="{col}"/>'
                   f'<text x="{x0+w+8:.1f}" y="{y+h/2+5}" font-size="14" fill="#0c0e11" font-weight="{peso}">{pct}</text></g>')
    out.append(f'<line x1="{x0}" y1="{top-8}" x2="{x0}" y2="{top+len(filas)*(h+gap)-gap+8}" stroke="#e6e9ed" stroke-width="1"/>')
    out.append(f'<text x="24" y="{H-22}" font-size="12" fill="#6b7480">Fuente: Índice de visibilidad en IA de Visibla, {MESES[int(m)-1]} {a} · '
               f'posicion-seo.com/indice-visibilidad-ia-clinicas-colombia/ · Licencia CC BY 4.0</text>')
    out.append("</svg>")
    return "\n".join(out)


if __name__ == "__main__":
    ed = sys.argv[1]
    s = svg(ed)
    (RAIZ / "datos" / f"indice-ia-{ed}-grafico.svg").write_text(s + "\n", encoding="utf-8")
    print("OK", len(s), "bytes")
