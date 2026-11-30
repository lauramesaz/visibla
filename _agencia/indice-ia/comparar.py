"""Compara dos ediciones del Índice de visibilidad en IA (para la página y el informe).
Uso: python3 _agencia/indice-ia/comparar.py <edicion_anterior> <edicion_nueva>
Imprime una tabla HTML (para pegar en la sección «Comparación con la edición anterior» del estudio)
y un resumen en texto. Solo compara ediciones hechas con las MISMAS 120 preguntas de preguntas.json."""
import json, sys
from pathlib import Path
AQUI = Path(__file__).resolve().parent


def cargar(ed):
    return json.loads((AQUI / f"resumen-{ed}.json").read_text(encoding="utf-8"))


def num(x):
    return f"{x:.1f}".replace(".", ",")


def filas(S):
    N = S["fuentes"]
    pco = S["cat_pais"].get("prestador|CO", 0)
    return [
        ("Fuentes que son directorios", S["categorias"]["directorio"]["pct"], "%"),
        ("Fuentes que son webs de clínicas o médicos colombianos", round(100 * pco / N, 1), "%"),
        ("Preguntas con al menos una web de clínica colombiana", S["preg_con_prestador_co"], ""),
        ("Webs distintas de clínicas o médicos colombianos", len(S["prestadores_co"]), ""),
        ("Fuentes de Doctoralia (doctoralia.co)", next(t["pct"] for t in S["top"] if t["dominio"] == "doctoralia.co"), "%"),
        ("Preguntas donde aparece Doctoralia", S["doctoralia_preguntas"], ""),
        ("Fuentes que son medios de comunicación", S["categorias"]["medio"]["pct"], "%"),
        ("Fuentes de webs de otros países", S["pais"].get("EXT", {}).get("pct", 0), "%"),
    ]


if __name__ == "__main__":
    a, b = cargar(sys.argv[1]), cargar(sys.argv[2])
    if a["preguntas"] != b["preguntas"]:
        sys.exit("Las ediciones no tienen el mismo número de preguntas: no se comparan.")
    fa, fb = filas(a), filas(b)
    print(f"<table>\n<thead><tr><th>Indicador</th><th>{a['fecha_consulta']}</th><th>{b['fecha_consulta']}</th><th>Cambio</th></tr></thead>\n<tbody>")
    for (t, va, u), (_, vb, _) in zip(fa, fb):
        d = vb - va
        signo = "+" if d > 0 else ("−" if d < 0 else "")
        fmt = (lambda v: num(v) + " %") if u else (lambda v: str(int(v)))
        dd = (num(abs(d)) + " puntos") if u else str(int(abs(d)))
        print(f"<tr><td>{t}</td><td>{fmt(va)}</td><td>{fmt(vb)}</td><td>{signo}{dd if d else 'igual'}</td></tr>")
    print("</tbody>\n</table>")
    nuevas = sorted(set(b["prestadores_co"]) - set(a["prestadores_co"]))
    print(f"\nWebs de clínicas colombianas nuevas en la edición {sys.argv[2]}: {', '.join(nuevas) or 'ninguna'}")
    print(f"Webs que dejaron de aparecer: {', '.join(sorted(set(a['prestadores_co']) - set(b['prestadores_co']))) or 'ninguna'}")
