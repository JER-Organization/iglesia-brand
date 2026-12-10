# iglesia-brand — orquestador de la línea gráfica de JER Iglesia

Identidad visual de **JER Iglesia** («Mi casa, mi familia») y el sistema que la produce: planificación →
artes para redes → shorts y reels → publicación, y la pantalla del culto. **Todo se hace por skills**: este archivo dice cuál
usar, cómo se pasan el trabajo y qué guarda cada carpeta. El detalle de cada una vive en su `SKILL.md`
(en este repo, `.claude/skills/jer-*/`: Claude Code las carga solas al trabajar aquí); no se repite aquí.

## Qué skill para qué pedido

| Si piden… | Skill | Deja |
|---|---|---|
| Planificar un mes o campaña, agregar/mover publicaciones, confirmar datos (horarios, metas, nombres) | `/jer-plan` | `plan/<campaña>.csv` |
| La idea o dirección creativa de un arte (o de todo un plan) | `/jer-brief` | `artes/<c>/<id>/brief.md` |
| Producir, rehacer o cambiar un arte, «los artes de la semana», el mosaico | `/jer-arte` | `artes/<c>/<id>/vN/*.png` + Drive |
| Un objeto o textura nueva, una versión de uno, fichar la librería | `/jer-asset` | `assets/<tema>/<slug>/vN/` |
| Llegaron fotos de un culto/evento; elegir, mejorar, recortar o fichar fotos de personas | `/jer-foto` | `fotos/<evento>/<slug>/vN/` |
| Crear o revisar una serie (de contenido o de prédicas), su portada o miniatura | `/jer-serie` | `series/<slug>/`, `templates/serie-<slug>/` |
| Qué toca publicar, revisar un caption, el paquete/guía de la semana, aprobar, pedir cambios o marcar publicado, leer o actualizar la hoja | `/jer-publicar` (la **única** que toca la hoja) | `publicar/…`, columnas de publicación del plan, la hoja |
| Las diapositivas, la pantalla, el proyector, fondos animados, loop de alabanza, exportar un video para la pantalla | `/jer-pantalla` | `cultos/<culto>/deck.json` |
| Claquetas (lower thirds), gráficas del en vivo, «en breve comenzamos», ofrenda/fin de la transmisión, miniatura de YouTube del culto, nombres y cargos de quienes predican | `/jer-directo` | `directo/kits/<kit>/vN/` (PNG/MOV/WebM con alfa) + Drive «JER/Directo» |
| Qué está de moda, trends o audios de la semana, qué fechas vienen para contenido | `/jer-tendencias` (sugiere; no crea filas) | `tendencias/<AAAA>-S<WW>.md`, `registro.jsonl`, `calendario.md` |
| Ideas o guion de un video que se graba a propósito: humor, sketch, POV, «algo gracioso», adaptar una tendencia, qué graba el elenco esta semana | `/jer-guion` (antes de grabar) | `shorts/guiones/<id>/guion.md` + hoja de rodaje |
| Shorts, reels, clips de la prédica, «qué se puede publicar del culto», video horizontal (comunicados, YouTube/Facebook), video rápido con tomas del celular | `/jer-clips` (dirige: elige, ordena, decide estilo) → `/jer-short` (monta y renderiza, 9:16 o 16:9) | `shorts/fuentes/<slug>/cortes.json` → `shorts/<id>/renders/<id>.mp4` + `.srt` |
| «Así quiero que se vea» (un video de referencia), cambiar la forma de editar, un kit, look, estilo de subtítulos o componente nuevo | `/jer-edicion` | `shorts/_kit/` (kits, `CATALOG.md`, `referencias/`) + motor |
| Música, efectos, ambientes o la firma sonora para un video; elegir o calificar un sonido | `/jer-sonido` | `sonidos/<tipo>/<slug>/` |
| Bajar o traducir referencias de Pinterest, armar un moodboard | `/jer-pinterest` | `refs/<pin>/` |

Pedido suelto («una invitación al culto del domingo»): `/jer-brief` → `/jer-arte`; la fila del plan se crea
sola en la campaña que corresponda. Video para la pantalla del culto: `/jer-pantalla`; video para redes
(vertical u horizontal): `/jer-clips` → `/jer-short`.

## El ciclo

```
                      /jer-serie (estructura)   /jer-asset (objetos)   /jer-foto (personas)
                                 └────────────────────┼────────────────────┘
                                                      ▼
 /jer-plan ──fila──► /jer-brief ──brief.md──► /jer-arte ──PNG + Drive──► /jer-publicar ──► redes (el equipo)
     ▲                                              │                         │
     └──── hoja central (el equipo marca) ◄─────────┼──── sincronizar ────────┘
                                                    └── canal «pantalla» ──► /jer-pantalla (desde_arte) ──► domingo

 /jer-tendencias ──idea elegida──► /jer-guion ──guion.md──► el elenco graba ─┐
 grabación / tomas ◄───────────────────────────────────────────────────────────┘
 grabación / tomas ──► /jer-clips ──cortes.json──► /jer-short ──MP4──► /jer-publicar (pieza=short|video)
                          ▲  (fila del plan: id = id de la pieza)   portada: /jer-foto (fotograma) → /jer-arte
      /jer-edicion ───────┘  paleta (kits, looks, subtítulos, componentes) + oficio; aprende de referencias
```

Orden: `/jer-plan` → `/jer-brief` → `/jer-arte` → `/jer-pantalla` (filas con canal «pantalla») → `/jer-publicar`.
La transmisión (`/jer-directo`) va en paralelo a la pantalla: mismo culto, mismos tokens, otro destino (teléfono, no sala).

**Deck del domingo desde el plan:** `tools/pantalla.sh plan <campaña> --culto <AAAA-MM-DD>` toma las filas con
canal `pantalla` de lunes a domingo, cada una como `"desde_arte": "<campaña>/<id>"` (hereda del snapshot
vigente del arte); las filas con `[POR CONFIRMAR]` quedan «pendiente» y no se proyectan. El `screen.png` del
arte es respaldo y miniatura, no lo que se proyecta. Motor: `tools/pantalla.sh {plan|build|snap|video|serve}`.

Una semana típica: `/jer-plan confirmar` con los datos nuevos → `/jer-arte <campaña> --desde … --hasta …`
(escribe los briefs que falten) → mirar el mosaico → `/jer-publicar paquete` → el equipo publica y marca
en la hoja → `/jer-publicar sincronizar` → el sábado, `/jer-pantalla plan <campaña> --culto <domingo>`.
Después del culto: `/jer-clips` sobre la grabación → `/jer-short` → se publican durante la semana con
`/jer-publicar` (cubren primero las filas `pieza=short` del plan; su `fuente` es el slug de la grabación).

## El patrón: dirección, producción y librerías con dueño

Todo el sistema (artes y video) sigue la misma forma, para que cada skill haga una sola cosa y lo aprendido no se
pierda ni se repita:

| Capa | Artes | Video | Regla |
|---|---|---|---|
| **Librerías** (recursos reutilizables: versión, ficha, catálogo) | `assets/` (`/jer-asset`), `fotos/` (`/jer-foto`), `refs/` (`/jer-pinterest`), series (`/jer-serie`) | `sonidos/` (`/jer-sonido`), paleta de edición `shorts/_kit/` (`/jer-edicion`) | Solo la skill dueña crea, versiona y ficha. Nada se borra (`vN+1`; kits viejos se marcan `obsoleto`) |
| **Criterio** (cuándo usar qué) | `brand/BRAND.md`, `SERIE.md` | `jer-edicion/references/oficio.md` + `shorts/_kit/CATALOG.md` | Vive en un solo lugar; las demás skills lo enlazan, no lo copian |
| **Dirección** (qué se hace en esta pieza) | `/jer-brief` → `brief.md` | `/jer-guion` → `guion.md` (antes de grabar) · `/jer-clips` → `cortes.json` | Elige de las librerías por su ficha; lo que falta lo **pide** a la dueña (no lo genera) |
| **Producción** (ejecuta y revisa la técnica) | `/jer-arte` | `/jer-short` | No decide estilo; si algo no funciona, vuelve a la dirección |

**Aprender (retroactivo):** cuando llega una forma mejor de hacer algo (una referencia de la editora, un video que
funcionó, una prueba), se lleva a su lugar —un valor de kit, una capacidad del motor, una regla del oficio, un
recurso de la librería— con su ficha y su fuente (`/jer-edicion aprender` en video; `/jer-pinterest` y `BRAND.md` en
artes). Desde ese día lo usan todas las piezas nuevas; las ya armadas guardan su estado (`short.json`, snapshot del
arte) y se actualizan solo si se re-arman. Lo que se descubre probando y aún no es regla va a `docs/aprendizajes.md`.

## Estados de una fila del plan

| Estado | Lo pone | Significa |
|---|---|---|
| `idea` | `/jer-plan` | Existe la fila; puede tener `[POR CONFIRMAR]` (entonces no se produce) |
| `brief` | `/jer-brief` | Hay `brief.md` |
| `generado` | `/jer-arte` | Hay versión vigente que pasó QA, subida a Drive |
| `aprobado` / `cambios` | el equipo (hoja) o `tools/publicar.sh marcar` (también cuando lo pide `/jer-arte` o `/jer-plan`) | Visto bueno de la versión vigente / pedido en `notas` → `/jer-arte` hace `vN+1` (vuelve a `generado`) |
| `publicado` | `/jer-publicar` | Salió (fecha real y enlace del post); en pantalla = el culto ocurrió |

El `id` de una fila es permanente (es la carpeta del arte y del short) y único entre **todas** las campañas.
Campaña = temporada con año (`navidad-2026`) o, fuera de temporada, el mes (`jer-2027-01`).

**Solo lo planificado:** una fila existe porque alguien la decidió (documento de la campaña, guion, video grabado
o pedido). No se rellena con una cadencia propia: lo no decidido se sugiere en el chat.

**La hoja** «JER · Plan de contenido» (Drive `JER/Plan`, privada) tiene **una pestaña por campaña** y una
«LEEME». El CSV de git es la fuente de Claude; la hoja, donde la gente pide y marca. Columnas en castellano:
**quien planifica** llena 5 (azul: Fecha, Tipo, Qué se dice, Dónde, Material; una fila sin id = pieza nueva),
**el equipo** marca 3 (ámbar: Estado, Enlace del post, Notas), **Claude** escribe el resto (Título y Texto del
arte, Caption, Arte; lo interno va plegado). Esquema: `jer-plan/references/esquema-plan.md`. La lee y la escribe
**solo** `/jer-publicar` (`sincronizar` → `hoja --contra` → conector Sheets); nunca se recrea.

## Qué guarda cada carpeta

| Carpeta | Qué | Escribe | git / Drive |
|---|---|---|---|
| `brand/` | `BRAND.md` (reglas de marca: **manda**), `tokens.json` (marca madre), logo, fuentes | a mano, con aprobación | git |
| `series/` | Capas de tokens (campaña `navidad-2026`, series de prédica) y `SERIE.md` de cada serie; índice `series/README.md` | `/jer-serie` | git (muestras no) |
| `templates/` | Plantillas HTML→PNG: `escena` (objetos táctiles), `jer` (foto + banda), `serie-<slug>` | `/jer-serie`, a mano | git |
| `lib/` | `base.css`, `runtime.js` (slots, ajuste de texto, QA), `tokens.css` (generado) | a mano | git |
| `assets/` | Objetos táctiles y texturas con versiones y ficha; `CATALOG.md`, `catalog.jsonl` | `/jer-asset` | meta en git · imágenes en Drive «JER/Assets» |
| `fotos/` | Fotos reales con versiones y ficha (consentimiento, menores, uso) | `/jer-foto` | meta en git · imágenes en Drive «JER/Fotos» (**privada**) |
| `plan/` | `<campaña>.csv` (la planificación), `drive.json` (IDs de carpetas y de la hoja), `README.md` (cadencia, datos por confirmar) | filas: `/jer-plan` · estado `brief`: `/jer-brief` · versión y enlaces: `/jer-arte` · publicación y hoja: `/jer-publicar` | git · espejo en la hoja (`JER/Plan`) |
| `artes/` | `<campaña>/<id>/`: `brief.md`, `data.json`, `manifest.json`, `vN/` (PNG, lupa, QA); `mosaicos/` | `/jer-brief`, `/jer-arte` | texto en git · PNG en Drive «JER/Artes» |
| `publicar/` | Paquetes por día/canal y guías de la semana | `/jer-publicar` | local (se regenera) · guías en Drive «JER/Plan/Guías de publicación» |
| `pantalla/` | Deck vivo del culto: `index.html` (pantalla grande) · `control.html` (operador) · `ver.html` (teléfono) · `prueba.html` (carta de prueba) · `motor/` · `escenas/` | `/jer-pantalla` | git |
| `directo/` | Transmisión en vivo: `grafica.html` + `motor/`, `datos/` (`personas.json`, `iglesia.json`), `kits/<kit>/` (`kit.json`, `manifest.json`, `vN/` generado) | `/jer-directo` | texto en git · PNG/MOV/WebM en Drive «JER/Directo/<kit>» |
| `cultos/` | `<AAAA-MM-DD-slug>/deck.json` (lo único por culto) → `build/ revision/ videos/` (generados) | `/jer-pantalla` | `deck.json` en git · generados en `.gitignore` |
| `shorts/` | `guiones/<id>/guion.md` (`/jer-guion`) · `fuentes/<slug>/`: análisis de una grabación (LEEME, transcripción, `cortes.json` con consentimiento por persona; los originales **no** se copian) · `<id>/`: proyecto HyperFrames de la pieza → `renders/<id>.mp4`, `portada/` · `_kit/`: paleta de edición (`kits.json`, `CATALOG.md`, `referencias/<slug>/` con ficha y medidas) | `/jer-guion` (`guiones/`), `/jer-clips`, `/jer-short`, `/jer-edicion` (`_kit/`) | texto y proyecto en git · fotogramas, hojas y MP4 no (se regeneran) |
| `sonidos/` | Librería de sonidos (camas, ambientes en loop, efectos, firma) con versiones y ficha; `CATALOG.md`, `escuchar.html` | `/jer-sonido` | meta en git · audio en Drive «JER/Sonidos» |
| `tendencias/` | Radar semanal: `<AAAA>-S<WW>.md` (ideas con fuente y caducidad), `registro.jsonl` (sugerida/usada/descartada), `calendario.md` (fechas de Ecuador y de JER) | `/jer-tendencias` | git |
| `refs/` | Referencias de Pinterest traducidas (material de terceros: no se redistribuye) | `/jer-pinterest` | texto en git · imágenes no |
| `tools/` | Motores: `render`, `arte`, `asset`, `cutout`, `foto`, `publicar`, `pantalla`, `directo`, `video` (también `referencia`: mide un video de referencia), `sonido`, `drive`, `gen_image` | — | git |
| `docs/` | `motor.md` (render, contrato de plantilla, QA, Drive) · `aprendizajes.md` | — | git |
| `posts/`, `specimens/` | Pilotos y láminas de la etapa de diseño (históricos) | — | git (binarios no) |

## Reglas duras (todas las skills)

1. **`brand/BRAND.md` manda.** Las referencias inspiran composición o técnica, nunca paleta, tipografía ni imágenes.
2. **La IA nunca pone texto ni logo.** Gemini genera objetos y texturas; el texto, el logo y la composición
   salen de la plantilla HTML.
3. **No inventar datos:** horarios, lugares, cifras, nombres → `[POR CONFIRMAR: …]`; esa fila no se produce.
4. **Personas reales, con consentimiento.** Las fotos de IA son solo de prueba. Sin `consentimiento: "si"`
   (y del representante si hay menores) el render se niega. Las fotos de personas nunca van a git ni a un enlace público.
   En un short, cada persona de `cortes.json` que no sea predicador/pastor/alabanza necesita `si` o `de_espaldas`;
   si no, el short se arma pero `/jer-publicar` no lo deja salir.
5. **Nada se borra:** cada cambio es una versión nueva (`vN+1`) de un arte, asset o foto; volver atrás = cambiar la vigente.
6. **Se mira antes de entregar:** la lupa (`/jer-arte`) o la hoja de revisión (`/jer-pantalla`), no solo el PNG.
   Un render con `DESBORDA` o texto tapado no se publica.
7. **Binarios en Drive, sus IDs en git.** Todo vive bajo la carpeta `JER/` de Drive, que **nunca** se comparte
   (el permiso baja a todo lo de adentro): se comparten por enlace solo `JER/Assets`, `JER/Sonidos` y cada
   `JER/Artes/<campaña>`. Privadas, compartidas por persona según su rol: `JER/Plan` (hoja y guías),
   `JER/Fotos` (con `Entrada/`, donde fotografía sube lo crudo), `JER/Grabaciones` (originales de cámaras) y
   `JER/Videos` (MP4 de los shorts).
   En Drive va **solo la versión vigente** de cada cosa (las anteriores quedan en local y git):
   `tools/drive.sh estado` antes de commitear; `sobrantes` → papelera → `olvidar` al cambiar una vigente.
8. **Un solo recorte (BiRefNet) a la vez:** llega a ~9,6 GB de RAM; dos en paralelo matan la sesión.
9. **Prohibido:** Papá Noel y su iconografía, versículos sueltos como pieza en redes (la escena `versiculo` de la pantalla es lectura en vivo y sí va), más de 2 familias tipográficas.
10. **Pantalla = sala oscura** (BRAND §12): luminancia media ≤ 0,30, lectura ≥ 5u, Ballet ≥ 9u, ciclo lento
    sin salto, nada parpadea más de 3 veces por segundo, nunca el escritorio (siempre el reposo). Un deck no se
    proyecta sin `snap` y la hoja de revisión mirada. Escenas deterministas (sin `Math.random` ni `Date.now`; todo
    en la línea de tiempo GSAP): el deck, el snap y el MP4 dan lo mismo.
11. **Publicar es del equipo:** las skills preparan y registran; no hay publicación automática (sin API de Meta por ahora).

## Trabajo en equipo (varias máquinas, la misma cuenta de Claude)

Lo que se comparte entre máquinas: el repo (texto), Drive (binarios) y la hoja (estados). Dos rutinas fijas:

- **«Trae lo último»** (al empezar): `git pull --rebase` → `tools/drive.sh pull` → por cada campaña activa,
  `/jer-publicar sincronizar` (trae lo que marcó el equipo). Si `git pull` choca, parar y mostrar el conflicto.
- **«Sube y guarda»** (al terminar): `tools/drive.sh pendientes` → subir a Drive y registrar los IDs →
  `/jer-publicar hoja` de las campañas tocadas → commit solo de lo propio (`git status` antes) y `git push`.
- Una pieza la trabaja una persona a la vez; las versiones nunca se borran; las decisiones (aprobar, cambios,
  publicado) van en la hoja, no en el chat.
- **Permisos de Drive por rol:** la cuenta de medios (`jermedios`) es la dueña de `JER/`; Claude y sus conectores
  entran con una cuenta editora de `JER/` (lo que sube queda a nombre de esa cuenta hasta transferirlo).
  Cada persona entra a Drive con su propia cuenta, con acceso solo a su carpeta: fotografía → editor de
  `Fotos/Entrada`; cámaras → editor de `Grabaciones`; redes y quien planifica → editor de la hoja (columnas azules y ámbar) y lector de
  `Artes`/`Videos`/`Plan`. Una cuenta compartida no puede tener permisos distintos por persona.

## Máquina nueva y conexiones

«Instala este proyecto» = seguir «Instalar en una máquina nueva» de `README.md` (programas, conectores, binarios,
claves). El repo no depende de nada fuera de él: ninguna skill externa, ningún gestor de secretos ni ruta fija.

- **Conector Google Drive** (claude.ai): subir assets, fotos, artes y guías; mover y crear carpetas. El conector solo
  puede cambiar o compartir lo que él creó: lo demás (permisos de carpetas de jermedios) se hace en drive.google.com.
- **Conector Google Sheets**: leer (`get_values`) y escribir (`update_values`) la hoja sin cambiarle el enlace.
- **Claves** en `.env` (raíz, fuera de git; plantilla `.env.example`) o en el entorno: `GEMINI_API_KEY` (assets,
  ≈ US$ 0,13 c/u), `ELEVENLABS_API_KEY` y `JER_VOZ_ID` (sonidos y voz). Nunca se leen, muestran ni commitean.
- **Rutas:** siempre relativas a la raíz del repo; el clon puede estar en cualquier carpeta.

## Estado

Fases de construcción y pendientes en `README.md`.
