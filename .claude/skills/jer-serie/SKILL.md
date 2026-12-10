---
name: jer-serie
description: Crea la IDENTIDAD de una serie de JER Iglesia — una sub-identidad visual que hace que todas las piezas de la serie salgan iguales en estructura — y deja lo que consumen `/jer-plan`, `/jer-brief`, `/jer-arte` y `/jer-pantalla`. Dos tipos. SERIE DE CONTENIDO (formato fijo todo el año: Prédica en 60 s, Anuncios JER, Historias Vida y Familia, La pregunta, Domingo en 60 s, Tendencias JER, Café con los pastores) → plantilla propia `templates/serie-<slug>/` con portada de reel 9:16, feed y miniatura de YouTube 16:9, chip con el nombre, título en posición fija y un motivo pequeño, que funciona con cualquier capa de tokens. SERIE DE PRÉDICAS (temporal, varias semanas: «Casa sobre la roca», 4 domingos) → capa de tokens `series/<slug>/tokens.json` con `$extends` que cambia solo la atmósfera (paleta por roles, fuente de acento, textura, objetos). Ambas: `SERIE.md`, render de muestra en todos los formatos con QA de lectura en el móvil y a 320 px, y lámina `muestra.jpg`. Úsala cuando pidan crear, diseñar o revisar una serie, la portada o plantilla de una serie, la identidad de una serie de prédicas, la miniatura de YouTube de una serie, o cuando `/jer-arte` encuentre una fila cuya `serie` no tiene plantilla.
argument-hint: contenido <slug> ["nombre de la serie"] · predicas <slug> "<nombre>" [--sobre <campaña>] · revisar <slug> · lista
allowed-tools: Bash, Read, Write, Edit, Agent, Skill
---

# jer-serie — la identidad de una serie

Una serie se reconoce **por su estructura antes que por su texto**: el chip, dónde está el título, el
motivo, el logo. Quien ve tres portadas seguidas tiene que saber que son la misma serie sin leerlas.
Esta skill fija esa estructura una vez; después `/jer-brief` y `/jer-arte` solo llenan los slots.

```
iglesia-brand/
├── templates/serie-<slug>/template.html   ← TIPO 1 (contenido): la estructura de la serie
├── series/
│   ├── README.md                          ← índice de capas y series (lo mantiene esta skill)
│   ├── <campaña>/tokens.json              ← capa de campaña (Navidad…) — NO es de esta skill
│   └── <slug>/
│       ├── SERIE.md                       ← concepto, reglas, assets, qué cambia por formato, cómo se usa
│       ├── tokens.json                    ← TIPO 2 (prédicas): la atmósfera, con "$extends"
│       ├── muestra*.json                  ← datos de muestra (texto marcado como muestra)
│       ├── render-muestra.sh              ← re-render de la muestra en todas las capas
│       ├── muestra.jpg                    ← lámina (va a git)
│       └── muestra/<capa>/<caso>/         ← PNG + qa.json + miniaturas (NO va a git: .gitignore)
```

Repo: la raíz de este repositorio (abajo `B`). Lámina y QA: [`muestra.py`](muestra.py) (abajo `M`).
Plantilla de `SERIE.md`: [`references/plantilla-serie.md`](references/plantilla-serie.md). Checklist:
[`references/checklist-identidad.md`](references/checklist-identidad.md). Ejemplo resuelto de tipo 1:
`series/predica-60s/` + `templates/serie-predica-60s/`; de tipo 2: `series/ejemplo-serie-predicas/`
(marcado **EJEMPLO — no aprobada**).

## Los dos tipos — decidir primero

| | **Tipo 1 · Serie de contenido** | **Tipo 2 · Serie de prédicas** |
|---|---|---|
| Ejemplos | Las 7 de `plan/README.md`: Prédica en 60 s, Anuncios JER, Historias Vida y Familia, La pregunta, Domingo en 60 s, Tendencias JER, Café con los pastores | «Casa sobre la roca», 4 domingos; una serie de Adviento; un estudio de 6 semanas |
| Dura | Todo el año | Unas semanas |
| Qué fija | **Estructura**: plantilla propia, chip con el nombre, título en posición fija, motivo pequeño, lugar del objeto y del logo | **Atmósfera**: paleta por roles, fuente de acento, textura, objetos de la librería que la representan |
| Qué NO toca | La atmósfera (la pone la capa vigente: campaña o marca madre) | Archivo de estructura, logo, 9°, zonas seguras, la plantilla (BRAND §2) |
| Archivo | `templates/serie-<slug>/template.html` | `series/<slug>/tokens.json` con `"$extends"` |
| En el `data.json` | `"plantilla": "serie-<slug>"` | `"tokens": "<slug>"` (+ `"plantilla": "serie-predica-60s"` u otra) |
| Se combina | con cualquier capa: `brand/tokens.json`, `series/<campaña>/`, una capa de prédicas | por encima de la marca madre o de la campaña vigente (`$extends`) |

Si el pedido es una serie de prédicas, su portada **es** la de la serie de contenido «Prédica en 60 s»
con su capa. No se hace una plantilla nueva por cada serie de prédicas: eso rompe el reconocimiento de
la serie de contenido.

## Las trampas, primero

| Trampa | Qué pasa | Qué hacer |
|---|---|---|
| **La serie se come la marca madre** | Otra tipografía de estructura, logo recoloreado, otro ángulo: parece otra iglesia | Tipo 2 solo toca `color`, `rol`, una fuente nueva con clave propia (`acento`) y `type.acento_*`. Nunca `font.display`/`font.text`, `type.angulo`, `space`. Tipo 1 usa solo roles y `--u`. Revisar con la checklist |
| **Dos series que se confunden** | «Prédica en 60 s» y «Café con los pastores» con el mismo chip arriba y el título al centro: nadie sabe qué está viendo | Antes de diseñar, mirar las `muestra.jpg` de las series existentes (`series/README.md`). Cada serie cambia **al menos dos** de: posición del título, motivo, lugar del objeto, forma del chip/banda, alineación. Poner las láminas lado a lado |
| **Texto que desborda** | El título real («Cuando la ansiedad quiere gobernar tu semana») no entra; la muestra corta sí | Siempre dos casos de muestra: uno normal y uno **largo** (6 palabras largas, sin objeto). `DESBORDA` = no se entrega |
| **Variables por formato en `body`** | `body[data-format="story"] { --x: calc(var(--u) * 24) }` no hace nada: `--u` existe en `.canvas`, en `body` el `calc` es inválido y gana el valor por defecto, en silencio | Las variables por formato van en `body[data-format="…"] .canvas { … }` |
| **Título apoyado abajo con `justify-content: flex-end`** | El título desborda hacia ARRIBA y `data-fit` no lo ve (scrollHeight no cuenta lo de arriba): no se achica y se corta | Espaciador `::before { flex: 1 }` y el título con `flex-shrink: 0` + `padding-bottom: .2em` (el interlineado < 1 deja los rasgos fuera del renglón). Así desborda hacia abajo y se mide |
| **Miniatura de YouTube ilegible** | A 1920×1080 se ve perfecta; en la lista de sugeridos mide 320 px y el dato es una raya | En `screen` todo lo legible ≥ 5u (≥ 9 px a 320). `M` lo mide. Se entrega también a 1280×720 (`miniatura_1280x720.jpg`, < 2 MB) |
| **Texto de móvil en 9 px** | Un chip de 2,2u mide 8 px en un teléfono de 390 px | `M` mide cada texto a 390 px (story/feed) y avisa < 9 px. El chip no es un slot: medirlo a ojo en la vista de 390 de la lámina |
| **Colores fuera de la paleta** | Una serie trae su verde o su azul y la marca se diluye | La paleta anual (noche + ámbar) está **POR APROBAR**, y la de Navidad está medida del ejemplar. Un color nuevo de una serie de prédicas se marca en `$status` como no aprobado y se lleva a la reunión. Nunca se usa un color por nombre en una plantilla |
| **Inventar datos** | Nombre del pastor, fecha, horario o nombre de una serie inventados en la muestra y después publicados | Muestra con `[Nombre del pastor]`, `Domingo [fecha]`; nombres de series del plan (son propuestas: decirlo); todo lo demás `[POR CONFIRMAR]`. Una serie inventada para demostrar va con `EJEMPLO — no aprobada` en `$status`, en `SERIE.md` y en la lámina |
| **Reemplazar a `/jer-pantalla`** | Slides de prédica animadas hechas como PNG | Las slides animadas del culto son de `/jer-pantalla` (deck con GSAP). Esta skill solo le da la capa de tokens (`deck.json → "tokens": "series/<slug>/tokens.json"`) y, si hace falta, la lista de objetos de la serie |
| **Tapar el logo o el dato** | El objeto de la serie crece en un formato y pisa el logo o la fecha | Objeto con `z` detrás del texto (`z-index: 1`), en una esquina distinta a la del logo; `qa.json → tapado` vacío |

## Flujo

```bash
B="$(git rev-parse --show-toplevel)"
M="$(git rev-parse --show-toplevel)/.claude/skills/jer-serie/muestra.py"
```

1. **Entender la serie.** Fuente, en este orden: el pedido del usuario → `plan/README.md` («Las 7 series
   del plan de contenido»: qué es, frecuencia, quién la hace) → filas del plan con esa `serie`
   (`plan/*.csv`). Nada inventado: nombres de pastores, horarios, fechas, nombre definitivo de la serie
   → `[POR CONFIRMAR]`. Leer `brand/BRAND.md` §2–§6, §8 y §11 y `series/README.md` (qué series existen).
2. **Concepto en una frase**: qué promete la serie a quien la ve («una idea del domingo que te llevas en
   un minuto»). De ahí sale el motivo (el reloj de 60 s; la taza del café; el signo de pregunta…).
3. **Decidir el tipo** (tabla de arriba). Si dudas: ¿dura todo el año y cambia de tema cada semana? Tipo
   1. ¿Son varios domingos con un mismo tema? Tipo 2.
4. **Tipo 1 → plantilla** `templates/serie-<slug>/template.html`. Partir de `templates/serie-predica-60s/`
   (contrato del repo: tokens.css + base.css + runtime.js, `.canvas` > fondo + `.safe`, slots, `--u`,
   solo roles). Definir y escribir en el comentario de cabecera la **firma** (3–5 cosas que no cambian
   nunca) y los slots. Formatos obligatorios: `story` (portada de reel), `feed`, `screen` (miniatura).
   Variables por formato en `.canvas`. Un objeto opcional por slot (`data-slot-src`) en posición fija;
   `objetos[]` libres siguen funcionando (runtime.js).
   **Tipo 2 → capa** `series/<slug>/tokens.json`: `"$extends": "../../brand/tokens.json"` (o
   `"../<campaña>/tokens.json"` si la serie cae dentro de una campaña), `"$status"`, `"campana": "<slug>"`,
   `"$serie"` (tipo, nombre, semanas, plantilla de portada, textura, objetos, objetos faltantes), `color`,
   `rol` (los 7), opcional `font.acento` + `type.acento_case/style/weight/stretch/scale`. Objetos y
   textura: de `assets/catalog.jsonl` por `significado`; lo que falta va a `objetos_faltantes` y se
   pide con `/jer-asset` **solo si el usuario lo aprueba** (≈ US$ 0,13 c/u).
5. **Datos de muestra**: `series/<slug>/muestra.json` (caso normal) y `muestra-larga.json` (caso de
   estrés), con `"$nota": "MUESTRA … no publicar"`. Y `render-muestra.sh` que renderiza cada caso con
   cada capa (ver el de `predica-60s`). Tipo 1: al menos la campaña vigente **y** la marca madre.
   Tipo 2: su capa sobre la plantilla de su portada.
6. **Render**: `series/<slug>/render-muestra.sh` → por cada capa y caso
   `tools/render.sh templates/serie-<slug> --data … --tokens <capa> --formats story,feed,screen --out series/<slug>/muestra/<capa>/<caso> --report …/qa.json`.
   (`tools/arte.sh` no aplica: no es un arte del plan.) Nota: con `--tokens series/x/tokens.json`,
   `render.py` regenera `series/x/tokens.css` al lado: es esperado.
7. **Lupa**: `uv run -q --no-project --with pillow python $M series/<slug> --titulo "<nombre>"` → mide
   cada texto en el dispositivo, avisa zona segura/tapado/desborde, crea `miniatura_1280x720.jpg` y
   `miniatura_320.png` y arma `series/<slug>/muestra.jpg`. Después **mirar con Read**: la lámina, cada
   `story_*.png` y cada `miniatura_320.png`. Corregir y repetir 6–7 hasta 0 avisos y la checklist en «sí».
8. **`SERIE.md`** con la plantilla de referencias; actualizar `series/README.md` (una fila por serie/capa).
9. **Entregar**: rutas de la lámina y de los PNG, decisiones, y lo pendiente de aprobar (nombre de la
   serie, colores, objetos nuevos). No se sube nada a Drive (las muestras no se publican).

## Cómo la usan las otras skills

- **`/jer-plan`**: columna `serie` = nombre de la serie («Prédica en 60 s», o «Casa sobre la roca» para
  una de prédicas). `pieza: predica` para la portada. El slug de la serie va en `notas` si no es obvio.
- **`/jer-brief`**: si la fila tiene una serie con identidad, el brief **no rediseña la estructura**:
  dice qué objeto va en el slot `escena` (o en `objetos`), qué palabra va de acento (`titulo2`) y la
  textura, dentro de lo que permite `SERIE.md`. Lo cita: «Serie: `series/<slug>/SERIE.md`».
- **`/jer-arte`**: `data.json` con `"plantilla": "serie-<slug>"` (tipo 1) y, para una serie de
  prédicas, `"tokens": "<slug>"` (tipo 2; `tools/arte.py` la pone por encima de la capa de la campaña).
  Los slots y variables permitidos están en `SERIE.md`. Formatos de la serie: los de `SERIE.md`.
- **Video** (`/jer-clips` dirige, `/jer-short` monta): una serie puede fijar su kit de edición en sus tokens:
  `"video": {"kit": "<kit>"}` y su cierre (`video.cierre`). Los kits y su cuándo están en `shorts/_kit/CATALOG.md`
  (`/jer-edicion`); un kit propio de la serie se pide a `/jer-edicion`, no se escribe aquí.
- **`/jer-pantalla`**: para el culto de una serie de prédicas, `deck.json → "tokens": "series/<slug>/tokens.json"`
  y los objetos de `$serie.objetos`. La pantalla sigue sus reglas de sala oscura (BRAND §12).

## `revisar <slug>` · `lista`

- `revisar`: re-render con `render-muestra.sh` + `$M` + checklist. Útil después de cambiar
  `lib/base.css`, `lib/runtime.js` o una capa de tokens: una serie que antes pasaba puede desbordar.
- `lista`: leer `series/README.md` y mostrar las láminas.
