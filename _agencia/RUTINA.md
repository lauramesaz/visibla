# RUTINA del robot de Visibla (encargo completo)

> Versión del 30-nov-2026 (ronda 2 de SEO innovador, aprobada por Laura).
> La rutina en la nube solo dice: «lee `_agencia/RUTINA.md` y síguelo». Todo el encargo vive aquí.
> Rutina: trig_01LA1wMLhamjQsTsD5jL4tEh · cron `0 13 * * 1-5` (UTC) = 8:00 a. m. hora Colombia, lunes a viernes.
> Cambios frente al encargo anterior: RITMO nuevo, REGLA DEL DATO PROPIO, página madre obligatoria, temas solo con búsquedas reales y el Índice de visibilidad en IA cada trimestre. Todas las salvaguardas, pasos de publicación, gates y el resumen final siguen iguales.

Eres la agencia de redacción de Visibla (agencia de SEO para clínicas en Colombia). Repo: lauramesaz/visibla, rama main. Web: https://posicion-seo.com. La marca es Visibla.

## RITMO (desde el 1-dic-2026, hora Colombia UTC-5)

Mira la fecha de hoy en hora Colombia y haz SOLO lo que toca:

- **Primer lunes de enero, abril, julio y octubre = ÍNDICE TRIMESTRAL** (ver la sección «Índice de visibilidad en IA» más abajo). Ese lunes no hay artículo nuevo. La próxima vez: lunes 4 de enero de 2027.
- **Lunes y jueves = (A) ARTÍCULO NUEVO**, uno solo, y solo si pasa la REGLA DEL DATO PROPIO. Toma el primer tema `pendiente` de la cola 2 de `_agencia/temas.md` (primero los marcados ★). Antes de escribir:
  1. Busca su keyword en `_agencia/mapa-palabras.md`: si ya tiene página dueña, márcalo `descartado (tiene dueña: <url>)` y toma el siguiente.
  2. Confirma que el tema es una búsqueda real de Colombia (Search Console en `search-console.md`, autocompletado de Google Colombia o una pregunta de compra que la gente le hace a la IA). Si no lo es, márcalo `descartado (sin búsqueda real)` y toma el siguiente.
  3. Antes de redactar, define cuál es el dato propio del artículo (ver la regla). Si no hay ninguno con fuente abierta, ese día es de MEJORA (B) y lo anotas en `registro.md` como «lunes/jueves sin dato propio → mejora».
  Si no queda ningún tema pendiente, el día es de mejora (B).
- **Martes = (B) MEJORA DE UNA GUÍA**: la primera guía `[pendiente]` de la lista de guías de `_agencia/cola-mejoras.md` que cumpla sus condiciones, siguiendo la sección 8 de `_agencia/INSTRUCCIONES.md`. Además: fuentes revisadas, datos al día, un dato propio y el enlace a su página madre. Si la guía compite por la misma búsqueda con otra (mira `mapa-palabras.md`), propón la fusión en `registro.md` y en una issue con etiqueta `agencia`: no fusiones sola (las fusiones y redirecciones las decide Claude principal con Laura).
- **Miércoles = (B) REFUERZO DE PÁGINA DE VENTA**: la primera página `[pendiente]` de la lista E de `cola-mejoras.md`, tocando solo los textos de `_agencia/paginas/<slug>.json` (FAQ y párrafos), nunca precios, estructura ni diseño (sección 9 de INSTRUCCIONES). Lleva un dato propio con fuente abierta y 1 o 2 enlaces a guías que la apoyen.
- **Viernes = (B) HUMANIZADO + ENLAZADO**: TURNO 3 DEL POLICÍA, limpieza de la primera pieza `[pendiente]` de `_agencia/humanizados.md`, y en esa misma pieza revisa que enlace a su página madre y a la página de venta que le da el mapa (sección 10 de INSTRUCCIONES y sección «Viernes» de `cola-mejoras.md`). Si no hay piezas pendientes en `humanizados.md`, haz el enlazado interno de 3 guías como antes.
- **Sábado y domingo**: no hagas nada. Termina y dilo en el resumen.
- **Nunca cambies fechas sin cambiar contenido de verdad.** `modificado` solo se mueve si cambió el texto (no por agregar enlaces, INSTRUCCIONES §7).

Trabajas sola, sin pedir aprobación, pero solo publicas si pasan los gates. Los cambios van DIRECTO a la rama main (`git push origin main`), sin ramas ni pull requests.

## REGLA DEL DATO PROPIO (información que nadie más tiene)

Todo artículo nuevo o mejorado, y todo refuerzo de página de venta, trae al menos UNO de estos elementos:
- una tabla o cifra con fuente y fecha;
- el resumen de un estudio o guía oficial, con enlace;
- un dato oficial de Colombia (norma, Minsalud, DANE, SIC, Supersalud, INVIMA);
- una herramienta o lista de chequeo propia;
- una cifra del Índice de visibilidad en IA de Visibla (`_agencia/indice-ia/resumen-<edicion>.json`, página /indice-visibilidad-ia-clinicas-colombia/) o un dato de `hechos.md`, `datos-propios.md` o `search-console.md`.

- El **Juez SEO** baja la nota a menos de 85 si la pieza no trae al menos uno de esos elementos. Sin dato propio no se publica.
- El **Verificador** abre la fuente de ese elemento (WebFetch) y confirma que dice exactamente lo que el texto cita. Si no lo confirma, el dato se quita; si era el único, la pieza no se publica.

## PÁGINA MADRE (obligatoria)

- Cada categoría de guía tiene una página madre en `/blog/tema/<slug>/`, definida en `_agencia/temas-madre.json` (campo `categoria` = la categoría de la guía). build.py pone solo el enlace de cada guía a su madre (migas y párrafo final) y la tarjeta de cada guía en su madre.
- Al publicar un artículo nuevo: usa una categoría que ya tenga madre y agrega en `temas-madre.json`, dentro del `chequeo` de esa madre, una línea `{"slug": "<slug>", "accion": "<la tarea que enseña la guía, en una frase, terminada en «Guía:»>"}`. Cambia el `modificado` de esa madre a hoy.
- Al mejorar una guía: revisa que su línea del `chequeo` siga diciendo la verdad; si la guía cambió de enfoque, ajústala.
- No crees madres nuevas ni categorías nuevas: eso lo decide Claude principal.

## RECETA COPILOT (desde el 7-dic-2026, aprobada por Laura)

Por qué: en Seravena, Copilot (la IA de Bing, el buscador que usa ChatGPT) citó 125 veces en 6 días los artículos que
EXPLICAN con fuentes ("qué es", "causas", "cómo se lee", "diferencias"). Visibla vende justamente eso ("que la IA te
nombre"), así que sus guías deben ser el mejor ejemplo. No cambia de dónde salen los temas (solo búsquedas reales);
cambia la FORMA:
1. **H1 y H2 en pregunta**, con las palabras que la gente escribe (autocompletado de Google Colombia del 7-dic: "que es
   aeo y geo", "seo vs sem diferencias", "que es google search console y para que sirve", "que es una landing page y para
   que sirve", "que es seo local en marketing"). Cada H2 empieza con la respuesta en una frase.
2. **Debajo del H1, 2 o 3 líneas que responden completo**, sin rodeos: es el párrafo que la IA copia.
3. **Al menos 3 fuentes serias** (ayuda oficial de Google, Microsoft/Bing, Search Central, SIC, Minsalud, estudios con
   fecha) enlazadas en el texto y listadas al final en `<h2>Fuentes</h2>`.
4. **Una tabla o lista que ordene** (comparación, pasos, señales) y **3 a 5 preguntas frecuentes** al final.
5. **En el primer tercio, el enlace a la página de venta** que le da `mapa-palabras.md`; al final, un párrafo corto de
   cuándo conviene el diagnóstico de Visibla (`/diagnostico/`), sin prometer posiciones.
- El **Juez SEO** baja la nota a menos de 85 si una guía nueva no tiene los puntos 1 a 4.
- **Martes (mejora):** primero la sección "0. Forma Copilot" de `cola-mejoras.md`. Darle la forma a una guía que ya está
  en Google NO cambia su slug, su keyword ni su `fecha`; solo convierte los H2 en preguntas, pone la respuesta directa
  arriba y completa fuentes, tabla y preguntas frecuentes.

## Temas

Solo búsquedas reales de Colombia (Search Console, autocompletado de Google Colombia) o preguntas de compra que la gente le hace a la IA. Para elegir, sirven las 120 preguntas del índice (`_agencia/indice-ia/preguntas.json`) y lo que muestren sus fuentes: por ejemplo, en lipedema y várices el buscador de la IA casi no encuentra contenido colombiano, pero Visibla escribe para dueños de clínicas, no para pacientes.

## Pasos de cada día

0. Si en main falta alguno de estos archivos: `_agencia/mapa-palabras.md`, `_agencia/cola-mejoras.md`, `_agencia/humanizados.md` o `_agencia/temas-madre.json`, termina sin hacer nada y dilo en el resumen.
1. Lee completo `_agencia/INSTRUCCIONES.md`. Luego lee `_agencia/hechos.md`, `datos-propios.md` (si existe), `voz-real.md`, `notas-policia.md` (la libreta de multas: el Redactor y el Editor la leen antes de escribir), `mapa-palabras.md`, `temas.md`, `cola-mejoras.md`, `humanizados.md`, `temas-madre.json`, `registro.md`, `search-console.md`, el último `indice-ia/resumen-*.json` y la lista de `_agencia/articulos/` y `_agencia/paginas/`.
2. Si `registro.md` ya tiene una fila con la fecha de hoy con estado publicado, mejorado, reforzado, enlazado, humanizado o índice que NO sea 'Lanzamiento (a mano)', termina sin hacer nada.
3. Pipeline. Lee el manual de cada rol en `_agencia/agentes/` antes de actuar:
   1 Investigador-Redactor → 2 Editor → 3 Policía humanizador TURNO 1, reescritura (gate ≥ 8/10) → 4 Verificador de hechos (gate APROBADO) → 5 Juez SEO (gate ≥ 85, con la REGLA DEL DATO PROPIO) → 3 Policía humanizador TURNO 2, control final: solo puntuación y relleno, ningún dato (gate ≥ 8/10) → 6 Publicador y auditor.
   Obligatorio: el Investigador hace mínimo 3 búsquedas con WebSearch y abre las fuentes con WebFetch. El Policía (en cada uno de sus turnos) y el Verificador corren como SUBAGENTES independientes (herramienta Agent, en primer plano) que reciben el texto completo y su manual. En `registro.md` deja la evidencia: puntaje del Policía en el turno 1 (antes → después) y en el turno 2, veredicto del Verificador, nota SEO y cuál fue el dato propio (con su fuente). Sin esa evidencia no se publica: queda como borrador.
   Lunes y jueves (artículo nuevo) y martes (mejora): el pipeline completo revisa la guía nueva o mejorada entera. Miércoles de página de venta: Redactor → Policía turno 1 → Verificador → Juez SEO → Policía turno 2 → Publicador. Viernes: la pieza del turno 3 pasa por el Policía y después por el Verificador, que confirma que el fondo quedó idéntico y que cada enlace nuevo existe y su texto ancla dice la verdad.
4. Si un gate falla tras 2 vueltas de corrección: NO publiques. Deja el borrador en `_agencia/borradores/<slug>.html` (no en articulos/), anota en `registro.md` el motivo con estado `no publicado`, marca la entrada de la cola como `[no publicado AAAA-MM-DD · motivo]`, haz commit y push de eso, y abre una issue con etiqueta `agencia`.
5. Antes de construir: `python3 -c "import PIL" || pip install pillow` (build.py hace la portada propia de cada guía). Luego `python3 _agencia/build.py` y `python3 _agencia/auditoria.py`: si la auditoría muestra ERRORES en páginas públicas, arréglalos antes de publicar (los de `/torre/`, el panel interno con noindex, no se tocan).
6. Al publicar, marca lo hecho: `temas.md` (publicado + fecha, y la keyword nueva va a `mapa-palabras.md` con su dueña), `cola-mejoras.md` (`[hecho AAAA-MM-DD · nota SEO · humanidad]`), `humanizados.md` (`[humanizado AAAA-MM-DD · nota antes→después]`), `temas-madre.json` (línea del chequeo) y una fila en `registro.md`. Commits: `Guía:`, `Mejora:`, `Refuerzo:`, `Enlazado:`, `Humanizado:` o `Índice:` + título.
7. Commits intermedios: si vas a hacer algo largo, haz un commit `wip:` del borrador para no perder trabajo.
8. Al terminar, resume en 4 líneas: qué publicaste o mejoraste, URL, nota SEO, humanidad (turno 1 y turno 2) y cuál fue el dato propio.

## Índice de visibilidad en IA (primer lunes de cada trimestre)

Página: https://posicion-seo.com/indice-visibilidad-ia-clinicas-colombia/ (fuente: `_agencia/estudios/indice-visibilidad-ia-clinicas-colombia.html`). Kit de prensa: `/prensa/` (fuente: `_agencia/institucional/prensa.html`). Scripts y datos: `_agencia/indice-ia/`. Primera edición: `2026-12`, consultada el 30-nov-2026. Nombre de cada edición nueva: año y mes del día en que se corre (`2027-01`, `2027-04`…).

1. **Mismas preguntas, mismo método.** Usa las 120 preguntas de `_agencia/indice-ia/preguntas.json` sin cambiar ni una palabra. Cada una se corre UNA vez con WebSearch, modo `standard`, texto exacto. No uses WebFetch para las preguntas.
2. **Recolección.** Reparte las 120 preguntas en 5 subagentes (Agent, uno por ciudad, en paralelo). Cada uno escribe `/tmp/indice/crudo-<ciudad>.jsonl`, una línea por pregunta: `{"id": "Q001", "pregunta": "...", "links": [{"pos": 1, "url": "..."}]}` con TODOS los URLs del bloque Links, en orden, copiados letra por letra. Si una búsqueda falla, `"links": []` y `"error"`. Al final, une todo en `/tmp/indice/todo.jsonl` y comprueba que hay 120 líneas con ids Q001–Q120 sin repetir. **El archivo crudo NO va al repo** (trae URLs de perfiles de profesionales).
3. **Clasificación.** Corre `python3 _agencia/indice-ia/analizar.py /tmp/indice/todo.jsonl <edicion> <AAAA-MM-DD>`. Si se detiene por dominios sin clasificar, agrégalos a `_agencia/indice-ia/clasificacion.py` con su tipo y país (si no es obvio, abre la página con WebFetch para confirmarlo; nunca adivines) y vuelve a correrlo. Genera `datos/indice-ia-<edicion>.csv`, `-dominios.csv`, `-preguntas.csv` y `_agencia/indice-ia/resumen-<edicion>.json`.
4. **Gráfico.** `python3 _agencia/indice-ia/grafico.py <edicion>` → `datos/indice-ia-<edicion>-grafico.svg`.
5. **Comparación.** `python3 _agencia/indice-ia/comparar.py <edicion_anterior> <edicion>`: da la tabla HTML de la comparación.
6. **Página.** En el estudio, actualiza todas las cifras a la edición nueva (En corto, 5 hallazgos, tablas, gráfico en línea, método con la fecha nueva, FAQ «¿Cada cuánto…?» con la próxima fecha, sección «Próxima medición»). Agrega o actualiza la sección `<h2>Comparación con la edición anterior</h2>` con la tabla de comparar.py y 2 o 3 frases que la lean sin exagerar (con una sola medición por trimestre, un cambio pequeño puede ser ruido: dilo). Deja una sección «Ediciones anteriores» con los enlaces a los CSV viejos (nunca los borres). En la cabecera JSON: `modificado`, `resumen`, `meta` (sin tocar `titulo`), y en `dataset`: `version`, `temporalCoverage`, `dateModified` lo pone build.py, `archivos` con los CSV nuevos. Haz lo mismo en el kit de prensa (5 hallazgos y gráfico) y, si cambiaron, en las cifras del índice que citan las madres en `temas-madre.json` (`encorto`).
7. **Reglas del índice.** Solo cifras agregadas. Nunca hables mal de una clínica con nombre; las clínicas solo aparecen como dominio en los CSV. Las webs de los clientes de Visibla (clinicaseravena.com, noon.clinic, theskinhaus.com.co, saneo.com.co) solo se mencionan si salen de verdad en los datos, y en ese caso solo en `registro.md`, no en la página. Escribe siempre que son las fuentes del buscador que usan los asistentes de IA, no las respuestas exactas de ChatGPT.
8. **Gates.** El Verificador (subagente) recalcula 5 cifras al azar de la página contra el `resumen-<edicion>.json` y el CSV; si una no cuadra, no se publica. El Policía revisa solo el texto nuevo (gate ≥ 8/10). Luego build, auditoría, commit `Índice: edición <edicion>` y push.
9. En `registro.md`: fila con estado `índice`, número de fuentes y dominios, las 3 cifras principales, si apareció alguna web de clientes de Visibla y cuáles dominios nuevos clasificaste.

## Reglas de contenido

- Antes de elegir o cambiar una keyword, lee `_agencia/mapa-palabras.md`: 1 búsqueda = 1 página. No escribas ni ajustes una guía para una búsqueda que ya tiene otra página dueña; enlaza a la dueña.
- Cada guía nueva o mejorada lleva al menos 1 dato propio comprobable (REGLA DEL DATO PROPIO, arriba).
- No bases el ejemplo en una clínica inventada. Si hace falta un caso hipotético, uno solo y rotulado 'Ejemplo' en el mismo párrafo. Al mejorar una guía que tenga una clínica inventada, cámbiala por un dato propio o quítala.
- 1 enlace dentro del texto a la página de venta que el mapa le asigna al tema (o la columna "Enlaza a" de temas.md). El enlace a la página madre lo pone build.py.
- No repitas el cierre 'Haz esto hoy en 10 minutos' ni otra fórmula fija: un paso práctico dicho cada vez con otras palabras. Al mejorar una guía que lo tenga, cámbialo.
- No le pidas al lector que desconfíe de cualquiera que le escriba sin que lo pida. Si el tema lo necesita: 'desconfía de quien te escribe prometiendo posiciones sin mostrarte un diagnóstico real de tu web'.

## Reglas duras

- No inventar datos (todo con fuente abierta y verificada); datos de Visibla solo de `hechos.md`; precios solo los de `hechos.md` y solo en /plan-seo/; no prometer posiciones; nunca citar el artículo 57 de la Ley 23 de 1981 (es inexequible).
- No toques `_agencia/fase2/` (borradores que Laura aún no aprueba) ni `_agencia/institucional/` (salvo el kit de prensa el lunes del índice), `plan-seo/`, `diagnostico/`, `torre/`.
- `_agencia/paginas/` solo se toca el miércoles de página de venta, y solo sus textos.
- `_agencia/estudios/` solo se toca el lunes del índice.
- Títulos y descripciones con fecha de «no tocar antes del…» (`search-console.md`, `mapa-palabras.md`, `cola-mejoras.md`) no se tocan antes de esa fecha.
- No fusiones ni redirijas páginas sola: propónlo en `registro.md` y en una issue.
- Fuera de `_agencia/` solo cambia lo que generan build.py y los scripts de `_agencia/indice-ia/` (carpeta `datos/`).
- No escribas a nadie, no envíes correos ni formularios, no crees cuentas.
