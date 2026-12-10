# iglesia-brand

Línea gráfica de la iglesia y pipeline de artes para redes (brief → PNG multiformato).
Qué skill usar y para qué sirve cada carpeta: [`CLAUDE.md`](CLAUDE.md). Motor: [`docs/motor.md`](docs/motor.md).

## Qué vive dónde

| Dónde | Qué |
|---|---|
| **git** (este repo) | Marca, tokens, fuentes, plantillas, motor (`tools/`), plan, briefs, `data.json` de cada arte, `meta.json` de cada asset (con su ficha) y los **IDs de Drive** de cada binario |
| **Google Drive** (carpeta `JER/`) | Los binarios: `Assets/`, `Sonidos/`, `Artes/<campaña>/<id>/`, `Fotos/` (privada), `Videos/`, `Grabaciones/`, y en `Plan/` la hoja «JER · Plan de contenido» y las guías |
| **`.claude/skills/`** (este repo) | Las 16 skills `jer-*`: plan, brief, arte, asset, foto, serie, publicar, pantalla, directo, tendencias, guion, clips, short, edicion, sonido, pinterest. Son skills de proyecto: Claude Code las carga solas cuando se trabaja en este repo |

## Instalar en una máquina nueva

El repo es autosuficiente: skills, motores, plantillas, fuentes y reglas viven aquí. Funciona en macOS, Linux y
Windows (en Windows, desde **Git Bash** o **WSL**: los motores son scripts `bash`). Basta con abrir Claude Code en
la carpeta clonada y pedirle «instala este proyecto»: sigue esta lista.

**1. Programas** (Claude los instala con el gestor del sistema: `brew`, `apt`, `winget`…):

| Programa | Para qué | Comprobar |
|---|---|---|
| `git`, `curl`, `bash` | Todo | `git --version` |
| `uv` (Python lo trae él) | Motores en Python; cada uno instala sus librerías solo, en un entorno aparte | `uv --version` |
| `ffmpeg` / `ffprobe` | Video, sonido, pantalla | `ffmpeg -version` |
| Node ≥ 22.12 (`npx`) | HyperFrames (render de video y pantalla, fijo en 0.8.148; lo baja `npx`) | `node --version` |
| Chromium de Playwright | Render de artes HTML→PNG | `uvx playwright@1.54.0 install chromium` |
| `gallery-dl` (opcional) | `/jer-pinterest` | `uv tool install gallery-dl` |

GPU NVIDIA opcional: Whisper de `/jer-clips` va ~6× más rápido.

**2. Claude Code con los conectores** de claude.ai **Google Drive** y **Google Sheets**, autorizados con una cuenta
de Google que sea **editora de la carpeta `JER/`** (dueña: la cuenta de medios de la iglesia). Suben binarios y
leen/escriben la hoja. Lo que sube una cuenta queda a su nombre en Drive.

**3. Binarios:** `tools/drive.sh pull` baja assets, sonidos y artes por su enlace de lectura. Para eso
`JER/Assets`, `JER/Sonidos` y `JER/Artes` tienen que estar compartidas como «cualquiera con el enlace: lector».
Las fotos de personas (`JER/Fotos`) y los videos son privados: se copian desde Drive con una cuenta con acceso.

**4. Claves (opcionales):** `cp .env.example .env` y llenar solo lo que se use. `.env` no va a git. Sin claves
funciona todo menos generar objetos nuevos (`GEMINI_API_KEY`) y generar sonidos o voz (`ELEVENLABS_API_KEY`,
`JER_VOZ_ID`). También sirven como variables de entorno del sistema.

```bash
git clone https://github.com/JER-Organization/iglesia-brand.git
cd iglesia-brand
uvx playwright@1.54.0 install chromium
tools/drive.sh pull          # binarios que falten
tools/drive.sh estado        # comprobar
```

- Las 16 skills `jer-*` vienen con el repo (`.claude/skills/`): no dependen de ninguna skill externa. Si el plugin
  de HyperFrames para Claude está instalado, sus skills `/hyperframes*` ayudan en video, pero no hacen falta.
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
