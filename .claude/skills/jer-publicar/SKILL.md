---
name: jer-publicar
description: Lleva los artes de JER Iglesia de «generado/aprobado» a «publicado» SIN conectarse a Meta — revisa el copy antes de publicar (caption sin `[POR CONFIRMAR]`, largo, primera línea, hashtags, CTA, texto alternativo, que el texto de la imagen sea el del plan, que cada formato esté en Drive), arma el paquete por día y canal (`01_instagram_feed.png`, `whatsapp_estado.jpg` ≤ 1 MB, `pantalla.png`, `caption.txt`, `alt.txt`) y la GUÍA DE LA SEMANA para el equipo de redes, registra lo publicado (fecha real y enlace del post) y sincroniza la HOJA DE CÁLCULO central donde el equipo pide piezas nuevas (5 columnas) y marca qué ya salió. Úsala cuando pregunten qué toca publicar, qué está atrasado, pidan revisar un caption o un post antes de subirlo, armar lo de la semana para redes, escribir el texto alternativo, marcar algo como publicado o aprobado, pedir cambios a un arte, o traer a git lo que el equipo marcó o pidió en la hoja.
argument-hint: pendientes [<campaña>] [--semana] · revisar <campaña>/<id> · paquete <campaña> --semana [AAAA-MM-DD] · marcar <campaña>/<id> publicado|aprobado|cambios · sincronizar <campaña> · hoja <campaña> · formato <campaña>
allowed-tools: Bash, Read, Write, Edit, mcp__claude_ai_Google_Sheets__get_values, mcp__claude_ai_Google_Sheets__update_values, mcp__claude_ai_Google_Sheets__update_spreadsheet, mcp__claude_ai_Google_Drive__read_file_content, mcp__claude_ai_Google_Drive__create_file, mcp__claude_ai_Google_Drive__get_file_permissions, mcp__claude_ai_Google_Drive__search_files
---

# jer-publicar — del arte aprobado al post publicado

**Aquí no se publica nada.** No hay conexión con Meta (decisión del usuario, por ahora). La skill
**prepara** (revisión, paquete, guía) y **registra** lo que el equipo de redes publicó a mano.

```
iglesia-brand/
├── plan/<campaña>.csv                ← la fuente: estado, alt, publicado_el, url_post (jer-plan define el esquema)
├── plan/drive.json                   ← hojas.<campaña> = ID de la hoja central; carpetas = IDs de Drive
└── publicar/<campaña>/               ← GITIGNORED: se regenera
    ├── <AAAA-MM-DD>/<id>/            ← 01_instagram_feed.png · 02_instagram_story.png · whatsapp_estado.jpg
    │                                    pantalla.png · caption.txt · alt.txt · revision.txt
    ├── guia-<desde>.md               ← guía de la semana (se sube a Drive como Google Doc PRIVADO)
    └── hoja.csv                      ← exportación para la hoja central
```

Motor: `~/Repositorios/iglesia-brand/tools/publicar.sh` (abajo, `P`). Esquema del plan:
[`../jer-plan/references/esquema-plan.md`](../jer-plan/references/esquema-plan.md).
Flujo: `/jer-plan` → `/jer-brief` → `/jer-arte` → **`/jer-publicar`**.

## Las trampas, primero

| Trampa | Qué pasa | Qué hacer |
|---|---|---|
| **Creer que la skill publica** | Alguien espera el post en Instagram y no salió | Publicar es una acción hacia afuera y aquí no se automatiza. La skill deja el paquete y la guía; **el equipo sube a mano** |
| **Inventar el enlace del post** | `url_post` apunta a un post que no existe | `url_post` solo con un enlace que dio el usuario o el equipo (en la hoja). Sin enlace → `--canal whatsapp` sin `--url` («publicado (sin enlace)»). `marcar` rechaza un enlace que no es de esa red |
| **Marcar publicado sin evidencia** | La hoja dice «publicado» y nadie lo subió; el atrasado desaparece de `pendientes` | `marcar … publicado` solo cuando el usuario lo dice o la hoja lo trae. Sin hora real, se pide: `sincronizar` avisa «sin publicado_el» y **no la inventa** |
| **Caption con `[POR CONFIRMAR]`** | Se publica «Te esperamos a las [POR CONFIRMAR: hora]» | `revisar` lo marca ✗ en título, texto, caption, CTA y alt. Se confirma con `/jer-plan confirmar`, nunca se borra la marca para que pase |
| **Escribir la hoja sin sincronizar** | Se pisa lo que el equipo marcó (publicados, aprobaciones, notas) | Siempre: leer la pestaña → `sincronizar --aplicar` → `hoja --contra` → `update_values`. `hoja --contra` se niega si hay cambios del equipo sin traer. La hoja **nunca** se recrea |
| **Guía en la carpeta pública** | Estados, notas internas y `[POR CONFIRMAR]` visibles para cualquiera con el enlace de la campaña | La guía va a **«JER/Plan/Guías de publicación»** (privada), nunca a «JER/Artes/<campaña>» (compartida por enlace) |
| **Fila pedida a mano sin completar** | Alguien escribió Fecha, Tipo y Qué se dice; `sincronizar` la importa como `idea`, pero sin texto de imagen ni caption no se produce | Después de `sincronizar --aplicar`: `/jer-plan` completa las filas nuevas (texto, caption, serie, pieza, formatos) y `hoja --contra` les escribe el id y lo completado |
| **Lectura truncada de la hoja** | `read_file_content` (conector Drive) devuelve una MUESTRA: faltarían las últimas filas | Leer con `get_values` del conector Sheets. Con el formato viejo, el script compara con `Table Range` y se detiene si faltan |
| **Aprobado sobre una versión vieja** | El equipo aprobó la v3 y la vigente es la v4: se publicaría algo que nadie vio | `sincronizar` lo lista como conflicto (compara la columna `version` de la hoja con la del CSV) |
| **Papá Noel, versículo suelto** | BRAND.md §9 | `revisar` lo marca (✗ Papá Noel/trineo/renos; ✗ caption que es casi solo una cita; ⚠ cualquier cita) |

## Comandos

```bash
P=~/Repositorios/iglesia-brand/tools/publicar.sh
$P pendientes [<campaña>] [--hoy | --semana [AAAA-MM-DD] | --desde AAAA-MM-DD --hasta AAAA-MM-DD]
$P revisar <campaña>/<id>                         # ✓/⚠/✗; sale 1 si hay algún ✗
$P fijar <campaña>/<id> --caption "…" --alt "…"   # copy final: /jer-plan escribe el borrador, fijar lo cierra
$P paquete <campaña> --semana [AAAA-MM-DD] | --desde … --hasta … | --ids a,b [--solo-listos]
$P marcar <campaña>/<id> publicado [--canal instagram --url <url>] [--fecha "AAAA-MM-DD HH:MM"]
$P marcar <campaña>/<id> aprobado [--nota "…"]  ·  cambios --nota "qué cambiar"
$P sincronizar <campaña> --desde-hoja <archivo> [--aplicar]
$P hoja <campaña> [--contra <archivo> [--completa]]
$P formato <campaña> --sheet-id N [--meta <get_spreadsheet.json>]   # requests de formato de la pestaña
```

`--semana` sin valor = lunes a domingo de esta semana; con una fecha = la semana (lunes–domingo) de ese día.
`--plan <ruta>` (o `JER_PLAN=`) trabaja sobre una copia del CSV; `JER_HOY=AAAA-MM-DD` fija «hoy». Para
pruebas, **siempre** una copia: nunca `marcar`/`sincronizar --aplicar` de ensayo sobre `plan/<campaña>.csv`.

- **`pendientes`**: atrasados primero (fecha < hoy y no publicado), luego lo del rango, cada uno como
  `✓ listo` (aprobado y sin ✗), `⚠ falta aprobar`, `✗ no listo` (con el motivo) o `✗ sin arte`. Al final, los
  publicados con canales sin registrar en `url_post` (pantalla no cuenta).
- **`revisar`**: estado; atrasado; `[POR CONFIRMAR]`; caption (vacío ✗, > 2200 ✗, primera línea > 125 ⚠,
  hashtags > 5 ⚠ / > 30 ✗); prohibiciones; CTA (vacío ✗, no aparece en el caption ⚠); alt (vacío ✗ cuando hay
  arte, > 250 ⚠); invitación a «este domingo» publicada el mismo domingo ⚠; versión del plan = vigente; por
  formato: existe en la vigente, QA OK, enlace de Drive, PNG en esta máquina; **el texto de la imagen**
  (`qa.json → textos` de cada formato) contiene `titulo_arte` y cada tramo de `texto_arte`, y no trae nada
  que no esté en el plan.
- **`paquete`**: una carpeta por arte. Instagram/Facebook comparten archivos (`01_instagram_feed.png`,
  `02_instagram_story.png`); WhatsApp sale de la story (o el feed) en JPG ≤ 1 MB; pantalla = screen.
  `revision.txt` guarda el resultado de `revisar`. Lo no listo **entra igual** con «✗ NO PUBLICAR TODAVÍA» en
  la guía (que el equipo vea qué viene); `--solo-listos` lo deja fuera. Imprime el JSON para subir la guía.

## Flujo semanal (lunes)

1. **Traer lo que marcó el equipo:** `get_values` de la pestaña `<campaña>!A1:Z` (ID: `plan/drive.json →
   hojas.<campaña>`), guardar la respuesta **tal cual** en el scratchpad (`hoja.json`) →
   `$P sincronizar <campaña> --desde-hoja hoja.json` → mostrar el diff → `--aplicar`. Conflictos: preguntar al
   usuario, nunca resolver solo.
2. **`$P pendientes <campaña> --semana`**: qué sale esta semana y qué está atrasado.
3. **`$P revisar`** cada uno. Por cada ✗:
   - caption vacío o flojo → redactarlo con la voz de BRAND.md §1 (cercana, familia que invita a la mesa; la
     primera línea dice lo importante; el CTA de la fila dentro; 0–5 hashtags), con los datos del plan y nada
     más (sin horas ni lugares que el plan no tenga) → mostrarlo al usuario → `$P fijar … --caption`.
   - sin alt → **mirar el PNG vigente con Read** y escribir 1–2 frases: qué es («Invitación de JER»), el texto
     de la imagen tal cual y lo que se ve (objetos, colores) → `$P fijar … --alt`.
   - `[POR CONFIRMAR]`, arte en `cambios`, texto de la imagen distinto, sin Drive → no es de esta skill:
     `/jer-plan confirmar`, `/jer-arte`.
4. **`$P paquete <campaña> --semana`** → revisar `whatsapp_estado.jpg` con Read (compresión) y la guía.
5. **Guía a Drive** (si el usuario lo pide o es el flujo acordado): `create_file` con el `titulo`, `contentMimeType:
   text/markdown`, `base64Content` = la referencia `sha256:<hex>:<ruta>` que imprime `paquete`, **sin**
   `disableConversionToGoogleType` (se convierte en Google Doc), `parentId` = «JER/Plan/Guías de publicación».
   Si esa carpeta no existe: crearla dentro de «JER/Plan» (privada), comprobar con `get_file_permissions` que no
   tiene acceso por enlace y registrarla: `tools/arte.sh carpeta "JER/Plan/Guías de publicación" <id>`.
   Se comparte **solo** con las personas del equipo de redes que diga el usuario, nunca «cualquiera con el enlace».
6. **El equipo publica** siguiendo la guía y marca en la hoja: **Estado** = `publicado` y **Enlace del post**
   (`publicado_el` está en las columnas plegadas: si no la ponen, `sincronizar` avisa y no se inventa).
   Si en vez de eso el usuario lo cuenta en la conversación: `$P marcar … publicado --canal … --url …`.
7. **Cerrar el ciclo:** de nuevo el paso 1 (`sincronizar`), luego escribir la hoja (abajo). `/jer-publicar` es
   la **única** skill que lee o escribe la hoja: las demás cambian el CSV y piden «actualiza la hoja» aquí.

## Reels y shorts (`pieza=short`)

Paquete = `shorts/<id>/renders/<id>.mp4` (1080×1920, −14 LUFS, de `/jer-short`; en Drive va la copia
`<id>-drive.mp4` ≤ 6,8 MB, porque el conector sube hasta 10 MB en base64 (≈ 7 MB de archivo); al rehacer un short, la copia vieja de Drive
se manda a la papelera antes de subir la nueva: un solo MP4 por short en «JER/Videos/<campaña>») + la portada vigente de
`/jer-arte` + caption + alt. `revisar` lee `shorts/fuentes/<fuente>/cortes.json` → `personas` y
`consentimiento` de ese short (objeto `{persona: si|no|pendiente|de_espaldas}`; la persona que falta cuenta
como `pendiente`): cada persona tiene que ser predicador/pastor/alabanza o tener `si`/`de_espaldas`; si no
(o si `consentimiento` es texto, formato viejo) = ✗ no se publica (el short puede estar armado igual). «Publicado» se marca como cualquier otra fila.

## Canal pantalla

La pantalla se «publica» en el culto: el entregable es el deck vivo de `/jer-pantalla`
(`pantalla/control.html?culto=<culto>`, + MP4 con `/jer-pantalla video` si lo piden), no un PNG suelto.
`pantalla.png` del paquete queda como respaldo. `marcar … publicado --canal pantalla` = el culto ocurrió
con esa diapositiva (sin URL).

## Hoja de cálculo central

**Una sola** hoja de Google para todas las temporadas: «JER · Plan de contenido» (ID en
`plan/drive.json → hojas.<campaña>`, el mismo para todas), en la carpeta privada «JER/Plan». **Una pestaña
por campaña** con el nombre exacto de la campaña (`navidad-2026`, `jer-2027-01`…) y la pestaña «LEEME» que
explica las columnas al equipo. No se comparte por enlace (tiene `[POR CONFIRMAR]`): se comparte por persona,
ver «Permisos» en el CLAUDE.md. El CSV de git es la fuente de Claude; la hoja es donde la gente **pide** y **marca**.

**Disposición** (`tools/publicar.py → HOJA`; esquema en `../jer-plan/references/esquema-plan.md`). La fila 1 lleva
nombres en castellano llano; `parse_hoja()` acepta esos nombres o los del CSV. Colores por dueño:

| Grupo | Columnas (en la hoja) | Color |
|---|---|---|
| Quien planifica | Fecha · Tipo · Qué se dice · Dónde · Material | azul claro |
| Equipo | Estado · Enlace del post · Notas | ámbar |
| Claude, visibles | Título del arte · Texto del arte · Caption · Arte (enlace) | gris claro, aviso al editar |
| Claude, internas | id · serie · pieza · formatos · cta · alt · version · publicado_el | **plegadas** (grupo de columnas), aviso al editar |

**Campaña nueva = pestaña nueva:** `duplicateSheet` de una pestaña existente (trae formato, desplegables, grupo y
avisos), `batch_clear_values` de `<campaña>!A2:T`, y escribir. Para reparar o migrar el formato de una pestaña:
`$P formato <campaña> --sheet-id N --meta meta.json` (meta = `get_spreadsheet` con `fields`
`sheets.properties,sheets.protectedRanges,sheets.conditionalFormats,sheets.basicFilter,sheets.columnGroups`
guardado tal cual) → `publicar/<campaña>/formato.json` → `update_spreadsheet` con esos `requests`. No toca valores.

Cada columna tiene **un dueño**:

| Dueño | Columnas | Regla al sincronizar |
|---|---|---|
| **Quien planifica** | `fecha`, `tipo`, `tematica`, `canales`, `fuente` | Una fila **sin id** con al menos Fecha y Qué se dice = pieza nueva: entra como `idea` con id generado (`AAAA-MM-DD-<slug>`, único en todas las campañas), Dónde vacío = instagram, facebook, whatsapp. En una fila existente el cambio se aplica (fecha inválida, tipo fuera de la lista o vaciar Fecha/Tipo/Qué se dice = conflicto); si ya hay arte, AVISO para rehacerlo |
| **Equipo** | `estado` (solo cuando lo pasa a `aprobado`, `publicado` o `cambios`), `publicado_el`, `url_post`, `notas` | Se trae al CSV. No retrocede un `publicado`; un `aprobado`/`cambios` sobre otra `version` o sobre una fila sin arte es conflicto; `url_post` se fusiona por canal (un canal con dos enlaces distintos = conflicto); `notas` se trae si el equipo agregó, es conflicto si ambos lados escribieron distinto |
| **Claude** | el resto: textos, caption, CTA, alt, versión, URL del arte, serie, pieza, formatos, `estado` hasta `generado` | Si el equipo lo editó en la hoja **no se aplica**: se lista en «IGNORADOS» y se le pregunta al usuario si lo quiere en el plan (vía `/jer-plan` o `fijar`) |

**Leer** (conector Google Sheets): `get_values` con rango `<campaña>!A1:Z` → guardar la respuesta **tal
cual** en el scratchpad (`hoja.json`). Es la lectura completa (sin muestras ni escapes). `parse_hoja()` acepta
también el formato viejo de `read_file_content` (conector Drive), que solo trae una MUESTRA: con él, si faltan
filas, `sincronizar` y `hoja --contra` se detienen.

**Escribir** (después de sincronizar):

1. `$P hoja <campaña> --contra hoja.json` → se niega si quedan cambios o filas nuevas sin traer; si no, imprime
   `celdas_sheets` (celda → valor) sobre la disposición **real** de la pestaña: columnas nuevas al final de
   la cabecera, filas nuevas al final, y el **id** en las filas que alguien escribió a mano (las reconoce por
   Fecha + Qué se dice).
2. `update_values` en `<campaña>!<celda>` por cada una (o un rango contiguo). Mismo ID, mismo enlace.
3. `--completa` (con `--contra`) devuelve la pestaña entera en el orden de `HOJA` (`valores`, `rango_valores`):
   solo para migrar o reparar, después de `batch_clear_values` de `<campaña>!A2:T`.
4. **Nunca recrear la hoja** (cambia el enlace que tiene el equipo y se pierden formato y permisos). Una
   pestaña sí se puede rehacer con `duplicateSheet` conservando su `sheetId` (`newSheetId`), así su enlace no
   cambia. Si el conector de Sheets no está disponible, se espera; `hoja.csv` queda como respaldo local.

## Cuando se conecte la API de Meta

- `marcar … publicado` dejaría de ser manual: la Graph API (Instagram Content Publishing, Pages) publica la imagen con caption y alt, y devuelve el `id` y el `permalink` reales para `url_post`.
- `paquete` seguiría igual como respaldo; la guía pasaría a ser el plan de lo **programado** (hora real, no sugerida).
- Publicar seguiría siendo una acción hacia afuera: confirmación explícita del usuario por cada lote, nunca en `sincronizar`.
- Token de página en el llavero (`secret set jer/meta/page-token`) y `secret run`, nunca en el repo.
- WhatsApp Estado no tiene API pública: seguiría manual; pantalla también.
