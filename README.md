# iglesia-brand

Línea gráfica de la iglesia y pipeline de artes para redes (brief → PNG multiformato).
Qué skill usar y para qué sirve cada carpeta: [`CLAUDE.md`](CLAUDE.md). Motor: [`docs/motor.md`](docs/motor.md).

## Qué vive dónde

| Dónde | Qué |
|---|---|
| **git** (este repo) | Marca, tokens, fuentes, plantillas, motor (`tools/`), plan, briefs, `data.json` de cada arte, `meta.json` de cada asset (con su ficha) y los **IDs de Drive** de cada binario |
| **Google Drive** (carpeta `JER/`) | Los binarios: `Assets/`, `Sonidos/`, `Artes/<campaña>/<id>/`, `Fotos/` (privada), `Videos/`, `Grabaciones/`, y en `Plan/` la hoja «JER · Plan de contenido» y las guías |
| **`.claude/skills/`** (este repo) | Las 16 skills `jer-*`: plan, brief, arte, asset, foto, serie, publicar, pantalla, directo, tendencias, guion, clips, short, edicion, sonido, pinterest. Son skills de proyecto: Claude Code las carga solas cuando se trabaja en este repo |

## Trabajar desde otra máquina

```bash
git clone git@github.com:JER-Organization/iglesia-brand.git ~/Repositorios/iglesia-brand
cd ~/Repositorios/iglesia-brand
tools/drive.sh pull                     # baja de Drive todos los recortes, texturas y artes que falten
uvx playwright@1.54.0 install chromium  # navegador del render (una vez)

# las skills jer-* vienen con el repo (.claude/skills/): no hay nada que instalar
```

- Requiere `uv`, `curl`, `ffmpeg`/`ffprobe`, `gallery-dl` (`uv tool install gallery-dl`, para `/jer-pinterest`), Node ≥ 22.12
  (HyperFrames, para video y pantalla) y, en el llavero (`secret check …`): `iglesia/gemini/api-key` (assets) y
  `eva/elevenlabs/api-key` (sonidos). GPU NVIDIA opcional (Whisper de `/jer-clips` ~6× más rápido).
- Skills externas que usan las de video: `/hyperframes*` (de HyperFrames) y `/eva-voz` (repo `genai-resources`).
- `tools/drive.sh pull` usa el enlace de lectura de las carpetas de Drive: «JER/Assets» y la carpeta de cada
  campaña tienen que estar compartidas como «cualquiera con el enlace: lector».
- En Claude Code (claude.ai), conectar **Google Drive** y **Google Sheets** con la cuenta dueña de `JER/`: suben binarios y leen/escriben la hoja.
- Después de generar assets o artes, subirlos (ver «Binarios en Drive» en `docs/motor.md`) y commitear los IDs.

## Construcción

| Fase | Entregable | Estado |
|---|---|---|
| F1 | Repo + pipeline HTML→PNG + plantilla de prueba en 4 formatos | ✅ 2026-11-23 |
| F2 | `/jer-pinterest`: pines de imagen → referencias traducidas + catálogo + moodboard | ✅ 2026-11-23 — 18 refs del tablero traducidas |
| F3 | 3 direcciones visuales (marca madre JER + Navidad) sobre piezas reales del plan | ✅ 2026-11-23 — elegida B como madre + motivos de A/C en Navidad |
| F4 | `brand/BRAND.md` + tokens en capas (madre + `series/navidad-2026`) + plantilla base `templates/jer` | ✅ 2026-11-23 — paleta anual por aprobar |
| F5 | Plantillas (la `escena` de objetos táctiles cubre feed/story/pantalla; faltan las portadas por serie): portada de reel por serie (7), anuncio de pantalla, story de avance de meta, feed, slides de prédica, miniatura YouTube | ⏳ |
| F6 | Pantalla del culto: deck de escenas vivas + control + QA de sala oscura + MP4 (`/jer-pantalla`). Pendiente: lower third, subtítulos, intro/cierre por serie | 🔄 2026-11-23 — demo de 5 escenas (`cultos/2026-12-06-lanzamiento`) |
| F7 | Flujo AI-driven de imágenes: `/jer-plan` → `/jer-brief` → `/jer-arte` (+ `/jer-asset`), versiones, lupa de QA, mosaico, Drive | 🔶 2026-11-23 — skills y motor listos; plan Navidad (19 filas) en `plan/`; 2 artes publicados en Drive y hoja del plan creada; faltan los datos POR CONFIRMAR |
| F7b | Video para redes: `/jer-clips` (dirige) → `/jer-short` (monta) (+ `/jer-sonido`, `/jer-edicion`) | 🔄 2026-11-24 — primer short de prueba renderizado y empaquetado |
| F7c | Fotos reales, series y publicación: `/jer-foto`, `/jer-serie`, `/jer-publicar`; hoja única con una pestaña por campaña | 🔶 2026-11-24 — skills y motor listos; falta usarlas con material real |
| F8 | Capacitación al equipo de redes | ⏳ |

Marca: `brand/BRAND.md`. Comparativa de capas: `specimens/capas/comparativa.jpg`.
