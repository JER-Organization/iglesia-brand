# Esquema de la planificación

La planificación es una **tabla, una fila por pieza** (imagen, reel, video horizontal o anuncio de pantalla).
Vive en dos lugares sincronizados:

- `iglesia-brand/plan/<campaña>.csv`: la copia en el repo. Las skills la leen y la escriben (siempre con
  `tools/arte.py` → `plan_read`/`plan_write`, que saben el orden de columnas) y queda versionada en git.
- La **hoja central** «JER · Plan de contenido» (Google Sheets, privada, una pestaña por campaña): donde una
  persona puede **pedir** una pieza llenando 5 columnas, y donde el equipo de redes aprueba y marca lo
  publicado. La lee y la escribe solo `/jer-publicar` (`sincronizar`, `hoja`, `formato`).

Una campaña o un mes = un archivo (`navidad-2026.csv`, `jer-2027-01.csv`) = una pestaña.

## Principio: solo lo planificado

Una fila existe porque alguien la decidió: un documento de la campaña, un guion, un video grabado o un pedido
explícito. **No se rellena con una cadencia propia** (una prédica por semana, un anuncio cada viernes…): eso
se sugiere en el chat y entra solo si lo aprueban. Si falta un dato de algo que sí está decidido, la fila va
con `[POR CONFIRMAR: …]`; si la pieza en sí no está decidida, no se crea.

## Columnas (en este orden; `tools/arte.py → COLS`)

Las 5 primeras después del `id` son las **únicas que hacen falta para pedir una pieza**: con ellas Claude
completa el resto. En la hoja llevan nombres en castellano llano (segunda columna).

| Columna | En la hoja | Quién | Contenido |
|---|---|---|---|
| `id` | id (plegada) | Claude | `AAAA-MM-DD-<slug>`, único en **todas** las campañas y permanente (carpeta del arte y del short). Una fila escrita a mano en la hoja llega sin id: `sincronizar` se lo pone |
| `fecha` | **Fecha** | quien planifica | Día de **publicación**, `AAAA-MM-DD` (en la hoja también vale `6/12/2026`). El día de la semana se deriva (`r["dia"]` al leer; no se guarda) |
| `tipo` | **Tipo** | quien planifica | `imagen` · `reel` (9:16) · `video` (horizontal 16:9) · `pantalla` (solo el deck del domingo) |
| `tematica` | **Qué se dice** | quien planifica | De qué trata y **los datos que deben salir** (hora, lugar, cifra, nombre), en una o dos frases. Si un dato falta: `[POR CONFIRMAR: …]`. Lo que antes era `objetivo` va aquí («… Para: …») |
| `canales` | **Dónde** | quien planifica | `instagram`, `facebook`, `youtube`, `whatsapp`, `pantalla` (= diapositiva del deck del domingo de su semana, `/jer-pantalla`). Vacío en una fila nueva = `instagram,facebook,whatsapp` |
| `fuente` | **Material** | quien planifica | Solo si hay: la grabación (`AAAA-MM-DD-slug` de `shorts/fuentes/`), el documento o la foto de la que sale |
| `estado` | **Estado** | todas / equipo | `idea` → `brief` → `generado` (Claude) → `aprobado` / `cambios` / `publicado` (el equipo en la hoja, o `publicar.sh marcar`) |
| `url_post` | **Enlace del post** | equipo | `instagram: https://… · facebook: https://…`. Solo enlaces reales |
| `notas` | **Notas** | equipo | Pedidos de cambio y comentarios. La nota de cada render va al `manifest.json`, no aquí |
| `titulo_arte` | Título del arte | jer-plan | El texto grande **tal cual** va en la imagen. 1 a 4 palabras. Vacío en reels y videos |
| `texto_arte` | Texto del arte | jer-plan | El resto del texto **en la imagen**, separado por ` · ` |
| `caption` | Caption | jer-plan → jer-publicar | Texto del post. jer-plan escribe el borrador; después de `generado` solo lo cambia `/jer-publicar fijar` |
| `url_arte` | Arte (enlace) | jer-arte | Enlace público de la versión vigente, uno por formato (`feed: … · story: …`). La carpeta de Drive con todas las versiones está en el `manifest.json` |
| `serie` | serie (plegada) | jer-plan | Una de las series del plan de contenido o `campana` |
| `pieza` | pieza (plegada) | jer-plan | Detalle del tipo. Imagen: `lanzamiento` · `anuncio` · `meta` · `historia` · `agradecimiento` · `recordatorio` · `cuenta-regresiva` · `invitacion` · `cierre` · `predica` (elige la escena de `/jer-pantalla`). Reel = `short` (`/jer-clips` → `/jer-short`); video = `video` (`/jer-clips` → `/jer-short`, 16:9) |
| `formatos` | formatos (plegada) | jer-plan | `feed`, `story`, `square`, `screen`; video: `reel`, `short-yt`, `video`. Separados por coma |
| `cta` | cta (plegada) | jer-plan | Llamado a la acción; tiene que aparecer en el caption |
| `alt` | alt (plegada) | jer-publicar | Texto alternativo: qué se ve + el texto de la imagen, 1–2 frases |
| `version` | version (plegada) | jer-arte | Versión vigente (`v3`). Las anteriores siguen en la carpeta y en Drive |
| `publicado_el` | publicado_el (plegada) | jer-publicar / equipo | `AAAA-MM-DD HH:MM` **real**. Opcional: si el equipo no la pone, `sincronizar` avisa y no se inventa |

**Qué se dejó de guardar (2026-11-27):** `dia` y `semana` (salen de la fecha; `--semana` ahora es lunes–domingo
de una fecha), `campana` (es el nombre del archivo y de la pestaña), `objetivo` (va en `tematica`),
`idea_visual` (va en `brief.md`; en filas sin brief, al final de `tematica` como «Idea visual: …»),
`url_carpeta` (está en el manifest) y `actualizado` (git lo registra; la hoja lo deformaba).

## Dueños en la hoja central

Lo aplica `/jer-publicar sincronizar`:

- **Quien planifica** (cualquiera, a mano o por Claude): Fecha, Tipo, Qué se dice, Dónde, Material. Una fila
  sin id con al menos Fecha y Qué se dice = **pieza nueva** (entra como `idea`). Un cambio en una fila existente
  se aplica; si la fila ya tiene arte, avisa para rehacerlo.
- **Equipo de redes:** `estado` cuando lo lleva a `aprobado`/`cambios`/`publicado`, `notas`, `url_post`,
  `publicado_el`.
- **Claude:** el resto. Lo que el equipo cambie en esas columnas no se aplica: se lista y se pregunta.

## Reglas

1. **El `id` no cambia nunca**, aunque cambie la fecha. Mover de día = cambiar `fecha`.
2. **Lo que va en la imagen va en `titulo_arte` y `texto_arte`, tal cual y con ortografía revisada.**
   jer-arte no inventa texto: si falta un dato (hora, lugar), no renderiza y avisa (el estado no cambia).
3. **No inventar hechos:** horarios, lugares, cifras de la meta, nombres de testimonios. Si la fuente no los
   da, van como `[POR CONFIRMAR: hora]` y jer-arte no renderiza esa fila.
4. **Nada de versículos sueltos** como pieza (lo prohíbe el plan de contenido). Un versículo puede ir
   dentro de una pieza con propósito.
5. **Nada de Papá Noel** ni su iconografía (BRAND.md §9).
