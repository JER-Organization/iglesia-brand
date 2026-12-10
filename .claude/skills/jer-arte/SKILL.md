---
name: jer-arte
description: Produce los ARTES para redes de JER Iglesia a partir del plan y del brief — elige objetos de la librería por su ficha (o los manda a generar con `/jer-asset` si el brief sueña algo que no existe), compone el `data.json` (o una plantilla propia), renderiza en HTML→PNG con Playwright en todos los formatos, inspecciona cada PNG al detalle (texto tapado, legibilidad en el móvil, bordes de los recortes, sombras coherentes, zona segura) y corrige hasta que cumple, guarda cada intento como versión (`v1`, `v2`…, nunca se borra trabajo), sube la versión vigente a Google Drive con enlace público, escribe el enlace en la planificación y arma el mosaico del lote. Úsala cuando pidan generar, producir, rehacer, corregir o actualizar uno o varios artes, posts, historias o pantallas de JER, generar los artes de una semana, campaña o plan, cambiar algo de un arte ya hecho, o armar el mosaico.
argument-hint: <campaña>/<id> [«cambio pedido»] · <campaña> [--desde AAAA-MM-DD --hasta AAAA-MM-DD] · "<idea suelta>" (arte aislado) · mosaico <campaña> · subir <campaña>
allowed-tools: Bash, Read, Write, Edit, Agent, Skill
---

# jer-arte — del brief al PNG publicado

Nadie edita los artes a mano: todo cambio pasa por esta skill y queda como versión nueva.

```
iglesia-brand/
├── plan/<campaña>.csv                 ← /jer-plan: qué, cuándo, texto exacto; aquí se escriben versión y URL
└── artes/<campaña>/<id>/
    ├── brief.md                       ← /jer-brief: el sueño (si falta, se escribe antes con /jer-brief)
    ├── data.json                      ← composición de trabajo (la escribe esta skill)
    ├── template.html                  ← SOLO si el brief pide algo que templates/ no hace
    ├── manifest.json                  ← versiones, vigente, QA, enlaces de Drive
    └── v1/ v2/ …                      ← <formato>.png · lupa_<formato>.jpg · data.json · qa.json
artes/<campaña>/mosaicos/<fecha-hora>.jpg
```

Motor: `~/Repositorios/iglesia-brand/tools/arte.sh` (abajo, `A`). Reglas de marca: `brand/BRAND.md` y
`CLAUDE.md` del repo (orquestador); render, plantillas y QA en `docs/motor.md`. **Leer BRAND.md §3 y §11 antes del primer arte de la sesión.**

## Las trampas, primero

| Trampa | Qué pasa | Qué hacer |
|---|---|---|
| **Collage de assets** | Objetos «pegados»: cada uno con su luz, su escala y su sombra, flotando sin relación con el texto | Ver «Componer» abajo. 1–3 objetos, uno manda, interactúan con el texto, escala creíble, sombra según la física |
| **Texto tapado** | «NAVI DA»: una estrella sobre la D se lee como otra palabra | `qa.json → tapado`. Ninguna letra puede perder su forma. > 10 % en un título = revisar en la lupa; si una letra cambia de lectura, se corrige siempre |
| **Leer el PNG entero y dar por bueno** | A 1080 px todo se ve bien; en el móvil el dato mide 8 px | `inspeccionar` y mirar la LUPA: vista de móvil real + cada texto y cada objeto al 100 % |
| **Inventar texto** | Hora, lugar o cifra falsos publicados | El texto sale de `titulo_arte`/`texto_arte` del plan, tal cual. `[POR CONFIRMAR]` → no se renderiza esa fila; se avisa |
| **Sobrescribir** | Se pierde una versión aprobada | `render` siempre crea `vN+1`. Volver atrás = `vigente <N>`. Nunca borrar `vN/` |
| **Sombra en todo** | Una vela con sombra oscura, una textura con sombra, una cinta flotando con sombra de apoyo | La sombra sale de la ficha (`render.py` la completa). Solo se cambia con razón física (contraluz, objeto apoyado en el borde) |
| **Dos recortes a la vez** | OOM, sesión muerta (exit 137) | Si hay que generar assets, un lote con `/jer-asset`, nunca varios `cutout` en paralelo |

## Flujo por arte

```bash
A=~/Repositorios/iglesia-brand/tools/arte.sh
```

1. **Fila y brief.** Leer la fila del plan y `artes/<campaña>/<id>/brief.md`. Sin brief → invocar
   `/jer-brief <campaña>/<id>` primero. Con `estado=cambios` → el pedido está en `notas`.
2. **Assets.** Elegir de `assets/catalog.jsonl` filtrando por la ficha (`significado`, `rol`, `tono_fondo`,
   `calidad ≥ 4`, `vista` igual para toda la escena). Ver los candidatos juntos:
   `uv run -q --no-project --with pillow python tools/asset_catalog.py --sheet <id1>,<id2> --out <scratchpad>/c.jpg`.
   Si el brief pide algo que no existe o lo que hay no está a la altura: **`/jer-asset`** (nuevo o versión
   nueva), lote de todos los faltantes del pedido de una vez, y fichar antes de usar.
3. **Componer** `data.json` (abajo). Plantilla `escena` por defecto; plantilla propia solo si la idea lo exige.
4. **Render:** `$A render <campaña>/<id> --nota "<qué cambió>"` → `vN/`. Si sale `CON PROBLEMAS`, no queda vigente.
5. **Inspeccionar:** `$A inspeccionar <campaña>/<id>` → mirar **cada** `lupa_<formato>.jpg` con Read, y los
   avisos ⚠ que imprime. Revisar con la lista de «Criterios» del brief y la checklist de abajo.
6. **Corregir y repetir** 3–5 hasta pasar todo. Cada intento es una versión (es el historial; no
   importa que haya v1…v6). Máximo 6 intentos: si no converge, parar y explicar qué no se logra.
7. **Mostrar** el PNG final al usuario (Read) y decir la versión. Si el usuario lo aprueba o pide cambios,
   registrarlo con `tools/publicar.sh marcar <campaña>/<id> aprobado` (o `cambios --nota "…"`): esa es la
   única vía para esos estados (controla que se apruebe la versión vigente).
8. **Subir** a Drive con el conector (sección «Drive») → enlace público en el plan. «Subir» no es publicar:
   publicar en redes lo hace el equipo con `/jer-publicar`.
9. **Canal `pantalla`:** el `screen.png` sigue siendo entregable (respaldo), pero la pantalla del culto es
   el deck vivo: seguir con `/jer-pantalla`, que toma este arte con `"desde_arte": "<campaña>/<id>"` (lee el
   `data.json` vigente, con `objetos_screen`/`css_screen`). Para la pantalla, objetos con `tono_fondo` que
   incluya `oscuro`.

## Componer — lo que hace que no parezca Canva

`data.json` de `templates/escena` (slots: `etiqueta`, `titulo`, `titulo2`, `script`, `subtitulo`,
`script2`, `subtitulo2`, `fecha`, `lugar`, `fondo`; variables en `"css"`: `--title-size`, `--title2-size`,
`--script-size`, `--script-x`, `--script-top`, `--head-top`, `--justify`, `--foot-dir`, `--foot-align`):

```json
{
  "plantilla": "escena", "formatos": "feed,story",
  "tono": "claro", "filtro": "vineta calido",
  "titulo": "UNA", "titulo2": "NAVIDAD", "script": "más",
  "fondo": "asset:texturas/papel-crema",
  "objetos": [
    {"src": "asset:navidad/arbol-terciopelo-oliva", "x": 74, "y": 76, "w": 46, "capa": "frente"},
    {"src": "asset:navidad/esfera-terciopelo-bordo@1", "x": 86, "y": 9, "w": 17, "rot": 4, "capa": "atras",
     "ajuste": {"saturacion": 0.92}, "blur": 0.15}
  ],
  "objetos_story": [ … ],
  "css": {"--title2-size": "calc(var(--u) * 19)"}, "css_story": { … }
}
```

**Piezas de una serie** (`serie` del plan con su carpeta en `series/<slug>/`, ver `/jer-serie`): leer
`series/<slug>/SERIE.md` y usar `"plantilla": "serie-<slug>"` (serie de contenido: estructura fija) y/o
`"tokens": "<slug>"` (serie de prédicas: capa de color propia por encima de la campaña).
**Fotos reales** (`/jer-foto`): `"fondo": "foto:<evento>/<slug>"` o un objeto `{"src": "foto:<evento>/<slug>#recorte", …}`.
`render` se niega si la ficha no tiene `consentimiento: "si"`.

Por objeto: `x,y` (centro, % del lienzo), `w` (% del ancho), `rot`, `flip`, `capa` (`atras` detrás del
texto · `frente` encima), `z` fino, `sombra` (`apoyo` · `colgante` · `flotante` · `ninguna`; por defecto
la de la ficha), `ajuste` `{brillo, contraste, saturacion, calidez}`, `blur` (u, profundidad), `brillo`
(u, resplandor cálido para velas y luces), `opacidad`. Escena: `tono` (`claro`/`oscuro`), `filtro`
(`vineta`, `calido`).

**Principios (en orden de importancia):**

1. **Un protagonista** que carga el mensaje, grande (35–60 % del ancho), que **sale por un borde**
   permitido en su ficha (`puede_salir_por`). Un objeto entero flotando en el medio parece pegado.
2. **El texto y el objeto se tocan con intención:** el objeto entra en el título (capa `frente`) por una
   zona que **no cambia la lectura** de ninguna letra — idealmente el espacio entre palabras, el hueco
   de una letra abierta (C, L, A) o la parte baja de las letras. Una letra puede perder hasta ~⅓ de su
   altura por abajo; nunca su forma distintiva (la barra de la A, la panza de la D, la cruz de la T).
3. **Escala creíble** entre objetos (`escala_real` de la ficha) y **misma vista** (no mezclar `cenital` y `frontal`).
4. **Profundidad:** lo de `atras` un poco más chico, con `blur` leve (0,1–0,3 u) y `saturacion` 0,9; lo de
   `frente` nítido. Así hay planos y no un recorte encima de otro.
5. **Color integrado:** si un objeto «salta» (más frío, más saturado, más brillante que la escena), se
   corrige con `ajuste` (calidez 0,05–0,15, saturación 0,85–0,95). En `tono: oscuro` bajar brillo 0,9.
6. **Aire:** el margen de la plantilla se respeta; el espacio vacío es parte del diseño. Si hay que
   achicar el título para que entren tres objetos, sobran objetos.
7. **Ritmo de la campaña:** que el arte no repita la composición del anterior (mirar el último mosaico).

## Checklist de la lupa (todo tiene que ser «sí»)

- **Móvil (390 px):** ¿se entiende el mensaje en 1 segundo? ¿El título se lee? ¿El dato (fecha/hora) se
  lee sin hacer zoom? (aviso «menos de 9 px en el móvil» → subir su tamaño en `css`).
- **Cada texto al 100 %:** ortografía y tildes; ninguna letra cambia de lectura por un objeto; el script
  (Ballet) no choca con otra línea; nada pegado al borde.
- **Cada objeto al 100 %:** sin halo gris ni filo claro, sin manchas del fondo, sin cortes raros. Si el
  recorte está mal → versión nueva del asset (`/jer-asset`), no se publica tapándolo.
- **Sombras:** todas caen hacia abajo-derecha; el objeto apoyado toca su sombra; nada que brilla tiene
  sombra oscura; la sombra no ensucia un texto.
- **Story:** nada legible en los 260 px de arriba ni en los 360 de abajo (`zonaSegura` vacío).
- **Logo JER:** visible, sin nada encima, con aire.
- **Marca:** solo las fuentes y roles de color de los tokens; nada de Papá Noel; fotos de personas solo reales.

## Lotes («genera los artes de la semana»)

1. `$A estado <campaña>` → filas del rango, cuáles tienen brief y cuáles `[POR CONFIRMAR]` (esas se
   saltan y se listan al final).
2. Faltan briefs → `/jer-brief` del rango primero (en lote, para que la campaña tenga variedad).
3. Juntar **todos** los assets faltantes de los briefs → **un** lote de `/jer-asset` (decir el costo
   antes, ≈ US$ 0,13 c/u) → fichar.
4. Artes en paralelo con subagentes (3–4 artes por agente). Cada uno recibe: sus `<campaña>/<id>`, esta
   SKILL.md completa como instrucciones, y la orden de **no** generar assets ni publicar (lo hace el
   agente principal). El render con Playwright aguanta varios en paralelo; el recorte no.
5. Revisar yo mismo las lupas de cada arte que devuelvan (los subagentes tienden a aprobarse solos).
6. **Mosaico:** `$A mosaico <campaña> --desde … --hasta …` (o `--ids a,b,c`) → mostrarlo al usuario.
   Siempre al terminar un lote.
7. Subir todo lo pendiente (`$A pendientes <campaña>`) y actualizar la hoja con `/jer-publicar hoja <campaña>`.

## Portada de un reel o short

Fila `pieza=short`: la portada (9:16) y la miniatura de YouTube (`screen`) parten de un fotograma de
`shorts/<id>/portada/frame_N.jpg` (los deja `/jer-short`). Es una foto de personas reales: antes pasa por
`/jer-foto` (ficha y consentimiento) y se usa como `foto:…`. Plantilla de la serie si tiene
(`"plantilla": "serie-predica-60s"`, formatos `story` y `screen`).

## Arte aislado (sin plan)

`"<idea suelta>"` → crear la fila en el plan de la campaña que corresponda (`/jer-plan agregar`) y seguir
el flujo normal. Si es algo fuera de campaña, campaña `jer` (marca madre, `brand/tokens.json`).

## Versiones y cambios

- «Cámbiale X»: leer `manifest.json`, partir del `data.json` vigente, aplicar el cambio, `render --nota "X"`.
- «Vuelve a la anterior»: `$A vigente <campaña>/<id> <N>` (actualiza versión y enlace en el plan).
- Probar una alternativa sin reemplazar la vigente: `render --no-vigente`.
- Cada `vN/` guarda el `data.json` con las referencias `asset:…@N` resueltas a la versión de ese momento,
  así que una versión nueva de un asset no cambia los artes ya hechos hasta que se re-rendericen.

## Drive (conector de Google Drive)

La subida la hace Claude con el conector **Google Drive** (`mcp__claude_ai_Google_Drive__*`, con la cuenta de EVA, que es editora de `JER/`; la dueña es jermedios).
Los IDs de carpetas y de la hoja se guardan en `plan/drive.json` (no son secretos).

```
JER/Artes/                         ← privada (la hoja vive aparte, en JER/Plan)
└── <campaña>/                     ← compartida «cualquiera con el enlace: lector» → todo lo de adentro es público
    └── <id>/<id>_v<N>_<formato>.png   (solo la versión VIGENTE; las anteriores quedan en local y git)
```

1. `$A pendientes <campaña>[/<id>]` (o `tools/drive.sh pendientes`: solo versiones vigentes, también assets, sonidos y videos) → JSON con lo que falta subir: ruta, `sha256`, nombre y carpeta (con su ID
   si ya existe). `--todas` incluye versiones no vigentes.
2. Carpeta que falta → `create_file` con `contentMimeType: application/vnd.google-apps.folder` y `parentId`
   de la carpeta de la campaña; después `$A carpeta "JER/Artes/<c>/<id>" <folderId>`. Una campaña nueva:
   crear su carpeta dentro de «JER/Artes» y compartirla con `share_file` (`permissionId: anyoneWithLink`,
   `role: reader`); los archivos heredan el permiso. **No** compartir «JER/Artes» (ahí está el plan).
3. Cada PNG → `create_file` con `title` = nombre, `parentId`, `contentMimeType: image/png`,
   `disableConversionToGoogleType: true` y `base64Content: "sha256:<hex>:<ruta absoluta>"` (referencia de
   archivo: el contenido no pasa por la conversación). Se pueden subir varios en paralelo.
4. `$A registrar <campaña>/<id> <v> <formato> https://drive.google.com/file/d/<id>/view --carpeta <url carpeta>`
   → manifest (con la carpeta) + `url_arte` del plan.
5. Al cambiar la vigente: `tools/drive.sh sobrantes` → `trash_file` de cada ID → `tools/drive.sh olvidar <id>`.
   En Drive vive solo la última versión de cada cosa (decisión 2026-11-28).
6. Verificar uno con `get_file_permissions`: tiene que aparecer `anyoneWithLink · reader`.
7. Hoja: la escribe solo `/jer-publicar hoja <campaña>`.
