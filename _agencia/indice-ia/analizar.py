"""Índice de visibilidad en IA de clínicas colombianas (Visibla).
Uso: python3 _agencia/indice-ia/analizar.py <crudo.jsonl> <edicion AAAA-MM> <fecha_consulta AAAA-MM-DD>
- crudo.jsonl: una línea por pregunta {"id","pregunta","links":[{"pos","url"}]} (NO va al repo: trae URLs de perfiles).
- Escribe datos/indice-ia-<edicion>.csv (una fila por fuente, sin URL), -dominios.csv, -preguntas.csv
  y _agencia/indice-ia/resumen-<edicion>.json (las cifras de la página).
Clasificación de dominios: clasificacion.py (si sale un dominio nuevo, el script se detiene y hay que clasificarlo a mano).
"""
import json,collections,csv,sys
from pathlib import Path
AQUI=Path(__file__).resolve().parent; RAIZ=AQUI.parent.parent
CRUDO,EDICION,FECHA=sys.argv[1],sys.argv[2],sys.argv[3]
from urllib.parse import urlparse
exec((AQUI/"clasificacion.py").read_text(encoding="utf-8"))
P={p["id"]:p for p in json.load(open(AQUI/"preguntas.json"))}
rows=[json.loads(l) for l in open(CRUDO) if l.strip()]
nuevos=sorted({urlparse(x["url"]).netloc.lower().removeprefix("www.") for r in rows for x in r["links"]}-set(C))
if nuevos: sys.exit("Dominios sin clasificar (agrégalos a clasificacion.py): "+", ".join(nuevos))
DOC_ESP=set()
def tipo_doc(u):
    parts=[p for p in urlparse(u).path.split("/") if p]
    if not parts: return "inicio",None
    if parts[0]=="perfil": return "perfil",parts[1]
    if parts[0]=="z": return "enlace_corto",None
    if parts[0]=="tratamientos-servicios": return "tratamiento",None
    if parts[0]=="enfermedades": return "enfermedad",None
    if parts[0]=="preguntas-respuestas": return "pregunta",None
    if parts[0]=="clinicas":
        return ("clinica","c:"+parts[1]) if len(parts)==2 and parts[1] not in CATS_CLIN else ("listado",None)
    if len(parts)>=2 and parts[0] in ESPS: return "listado",None
    if len(parts)==1 and parts[0] in ESPS: return "listado",None
    return "perfil",parts[0]
# especialidades = primer segmento de las URLs de listado de 2 partes que no son perfiles
ESPS={"cirujano-plastico","medico-estetico","dermatologo","odontologo","nutricionista","fisioterapeuta","cirujano-vascular",
      "angiologo","flebologo","ortopedista","fisiatra","odontologo-estetico","endodoncista","ortodoncista","rehabilitador-oral",
      "medico-general","cirujano-maxilofacial","periodoncista","nutriologo","endocrinologo","medico-deportivo","dermatologo-pediatrico",
      "cirujano-general","medico-internista","psicologo","cirujano-oncologo","linfologo","cirujano-cardiovascular","medico-alternativo",
      "medico-del-deporte","cirujano-de-mano","odontopediatra","implantologo","trichologo","tricologo","nutricionista-deportivo"}
CATS_CLIN={"medicina-estetica","odontologia-estetica","nutricion-y-dietetica","dermatologia","fisioterapia","cirugia-plastica"}
out=[]; 
for r in rows:
    p=P[r["id"]]; seen=set(); pos=0
    for x in r["links"]:
        u=x["url"]
        if u in seen: continue
        seen.add(u); pos+=1
        d=urlparse(u).netloc.lower().removeprefix("www.")
        cat,pais=C[d]
        tp,slug=("",None)
        if d=="doctoralia.co": tp,slug=tipo_doc(u)
        out.append(dict(id=r["id"],ciudad=p["ciudad"],especialidad=p["especialidad"],tipo=p["tipo"],pregunta=p["pregunta"],
            posicion=pos,dominio=d,categoria=cat,pais=pais,tipo_pagina_doctoralia=tp,_slug=slug,_url=u))
out.sort(key=lambda o:(o["id"],o["posicion"]))
N=len(out); Q=len(rows)
def pct(a,b): return round(100*a/b,1) if b else 0
S={}
S["preguntas"]=Q; S["fuentes"]=N; S["dominios"]=len({o["dominio"] for o in out})
S["duplicados_quitados"]=sum(len(r["links"]) for r in rows)-N
cc=collections.Counter(o["categoria"] for o in out)
pres=collections.Counter()
for q in P:
    for c in {o["categoria"] for o in out if o["id"]==q}: pres[c]+=1
S["categorias"]={c:{"fuentes":cc[c],"pct":pct(cc[c],N),"preguntas_con":pres[c],"pct_preguntas":pct(pres[c],Q)} for c in NOMBRE}
pc=collections.Counter((o["categoria"],o["pais"]) for o in out)
S["cat_pais"]={f"{a}|{b}":v for (a,b),v in pc.items()}
pais=collections.Counter(o["pais"] for o in out); S["pais"]={k:{"fuentes":v,"pct":pct(v,N)} for k,v in pais.items()}
dc=collections.Counter(o["dominio"] for o in out)
dp=collections.Counter()
for q in P:
    for d in {o["dominio"] for o in out if o["id"]==q}: dp[d]+=1
S["top"]=[{"dominio":d,"fuentes":v,"pct":pct(v,N),"preguntas":dp[d],"categoria":C[d][0],"pais":C[d][1]} for d,v in dc.most_common(15)]
def grupo(key):
    g={}
    for k in sorted({o[key] for o in out}):
        sub=[o for o in out if o[key]==k]; n=len(sub); qs={o["id"] for o in sub}
        qn=len([p for p in P.values() if p[key]==k])
        c=collections.Counter(o["categoria"] for o in sub)
        doc=sum(1 for o in sub if o["dominio"]=="doctoralia.co")
        pco=sum(1 for o in sub if o["categoria"]=="prestador" and o["pais"]=="CO")
        ext=sum(1 for o in sub if o["pais"]=="EXT")
        qpco=len({o["id"] for o in sub if o["categoria"]=="prestador" and o["pais"]=="CO"})
        g[k]=dict(preguntas=qn,fuentes=n,directorio=pct(c["directorio"],n),doctoralia=pct(doc,n),prestador_co=pct(pco,n),
                  prestador_co_n=pco,preg_con_prestador_co=qpco,medio=pct(c["medio"],n),academico=pct(c["academico"],n),
                  otro_pais=pct(ext,n))
    return g
S["por_ciudad"]=grupo("ciudad"); S["por_especialidad"]=grupo("especialidad"); S["por_tipo"]=grupo("tipo")
docs=[o for o in out if o["dominio"]=="doctoralia.co"]
S["doctoralia_tipos"]=dict(collections.Counter(o["tipo_pagina_doctoralia"] for o in docs))
S["doctoralia_perfiles_distintos"]=len({o["_slug"] for o in docs if o["tipo_pagina_doctoralia"]=="perfil"})
S["doctoralia_clinicas_distintas"]=len({o["_slug"] for o in docs if o["tipo_pagina_doctoralia"]=="clinica"})
S["doctoralia_preguntas"]=len({o["id"] for o in docs})
S["doctoralia_pos1"]=sum(1 for o in docs if o["posicion"]==1)
S["pos1_categorias"]=dict(collections.Counter(o["categoria"] for o in out if o["posicion"]==1))
S["prestadores_co"]=sorted({o["dominio"] for o in out if o["categoria"]=="prestador" and o["pais"]=="CO"})
S["prestadores_co_fuentes"]=sum(1 for o in out if o["categoria"]=="prestador" and o["pais"]=="CO")
S["preg_con_prestador_co"]=len({o["id"] for o in out if o["categoria"]=="prestador" and o["pais"]=="CO"})
S["prestadores_ext"]=len({o["dominio"] for o in out if o["categoria"]=="prestador" and o["pais"]=="EXT"})
S["nuestras"]=[o["dominio"] for o in out if any(k in o["dominio"] for k in ("seravena","noon","skinhaus","skin-haus","saneo","posicion-seo","davidluna","visibla"))]
S["redes_grandes"]=[o["dominio"] for o in out if any(k in o["dominio"] for k in ("instagram","facebook","tiktok","youtube"))]
S["medios_co"]=sum(1 for o in out if o["categoria"]=="medio" and o["pais"]=="CO")
S["links_por_pregunta"]=round(N/Q,1)
S["edicion"]=EDICION; S["fecha_consulta"]=FECHA
json.dump(S,open(AQUI/f"resumen-{EDICION}.json","w"),ensure_ascii=False,indent=1)
PAIS={"CO":"Colombia","EXT":"Otro país","INT":"Plataforma internacional"}
CAT={"directorio":"directorio","prestador":"web_clinica_o_medico","medio":"medio","academico":"academico","info_salud":"info_salud","redes":"redes_y_blogs","otros":"otros"}
D=RAIZ/"datos"; D.mkdir(exist_ok=True)
with open(D/f"indice-ia-{EDICION}.csv","w",newline="",encoding="utf-8") as fh:
    w=csv.writer(fh); w.writerow(["fecha_consulta","id_pregunta","ciudad","especialidad","tipo_pregunta","pregunta","posicion","dominio","categoria","pais_fuente","tipo_pagina_doctoralia"])
    for o in out: w.writerow([FECHA,o["id"],o["ciudad"],o["especialidad"],o["tipo"],o["pregunta"],o["posicion"],o["dominio"],CAT[o["categoria"]],PAIS[o["pais"]],o["tipo_pagina_doctoralia"]])
with open(D/f"indice-ia-{EDICION}-dominios.csv","w",newline="",encoding="utf-8") as fh:
    w=csv.writer(fh); w.writerow(["dominio","categoria","pais_fuente","fuentes","porcentaje_de_fuentes","preguntas_donde_aparece"])
    for d,v in dc.most_common(): w.writerow([d,CAT[C[d][0]],PAIS[C[d][1]],v,pct(v,N),dp[d]])
with open(D/f"indice-ia-{EDICION}-preguntas.csv","w",newline="",encoding="utf-8") as fh:
    w=csv.writer(fh); w.writerow(["id_pregunta","ciudad","especialidad","tipo_pregunta","pregunta","fuentes_devueltas"])
    cnt=collections.Counter(o["id"] for o in out)
    for p in P.values(): w.writerow([p["id"],p["ciudad"],p["especialidad"],p["tipo"],p["pregunta"],cnt[p["id"]]])
print(f"OK · {Q} preguntas · {N} fuentes · {S['dominios']} dominios · edición {EDICION}")
