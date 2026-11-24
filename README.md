# iglesia-brand

Línea gráfica de la iglesia y pipeline de artes para redes (brief → PNG multiformato).
Qué skill usar y para qué sirve cada carpeta: [`CLAUDE.md`](CLAUDE.md). Motor: [`docs/motor.md`](docs/motor.md).

## Qué vive dónde

| Dónde | Qué |
|---|---|
| **git** (este repo) | Marca, tokens, fuentes, plantillas, motor (`tools/`), plan, briefs, `data.json` de cada arte, `meta.json` de cada asset (con su ficha) y los **IDs de Drive** de cada binario |
| **Google Drive** (cuenta de EVA) | Los binarios: `JER Assets/<tema>/` (recortes, originales, texturas) y `JER Artes/<campaña>/<id>/` (PNG de cada versión), más la hoja del plan |
| **genai-resources** (EVA-Organization) | Las skills `/jer-plan`, `/jer-brief`, `/jer-arte`, `/jer-asset`, `/jer-pinterest` |

## Trabajar desde otra máquina

```bash
git clone git@github.com:JER-Organization/iglesia-brand.git ~/Repositorios/iglesia-brand
cd ~/Repositorios/iglesia-brand
tools/drive.sh pull                     # baja de Drive todos los recortes, texturas y artes que falten
uvx playwright@1.54.0 install chromium  # navegador del render (una vez)

# skills de Claude Code (repo genai-resources de EVA)
cd ~/Repositorios/EVA/genai-resources && git pull && \
  for s in jer-pinterest jer-plan jer-brief jer-arte jer-asset; do ./install.sh --install $s --global; done
```

- Requiere `uv`, `curl` y, para generar assets, la clave de Gemini en el llavero (`secret check iglesia/gemini/api-key`).
- `tools/drive.sh pull` usa el enlace de lectura de las carpetas de Drive: «JER Assets» y la carpeta de cada
  campaña tienen que estar compartidas como «cualquiera con el enlace: lector».
- En Claude Code, conectar el conector **Google Drive** (cuenta de EVA) para publicar artes y assets nuevos.
- Después de generar assets o artes, subirlos (ver «Binarios en Drive» en `docs/motor.md`) y commitear los IDs.

## Construcción

| Fase | Entregable | Estado |
|---|---|---|
| F1 | Repo + pipeline HTML→PNG + plantilla de prueba en 4 formatos | ✅ 2026-11-23 |
| F2 | `/jer-pinterest`: pines de imagen → referencias traducidas + catálogo + moodboard | ✅ 2026-11-23 — 18 refs del tablero traducidas |
| F3 | 3 direcciones visuales (marca madre JER + Navidad) sobre piezas reales del plan | ✅ 2026-11-23 — elegida B como madre + motivos de A/C en Navidad |
| F4 | `brand/BRAND.md` + tokens en capas (madre + `series/navidad-2026`) + plantilla base `templates/jer` | ✅ 2026-11-23 — paleta anual por aprobar |
| F5 | Plantillas (la `escena` de objetos táctiles cubre feed/story/pantalla; faltan las portadas por serie): portada de reel por serie (7), anuncio de pantalla, story de avance de meta, feed, slides de prédica, miniatura YouTube | ⏳ |
| F6 | Video: lower third, subtítulos, intro/cierre por serie (HyperFrames, mismos tokens) | ⏳ |
| F7 | Flujo AI-driven de imágenes: `/jer-plan` → `/jer-brief` → `/jer-arte` (+ `/jer-asset`), versiones, lupa de QA, mosaico, Drive | 🔶 2026-11-23 — skills y motor listos; plan Navidad (18 artes) en `plan/`; 2 artes publicados en Drive y hoja del plan creada; faltan los datos POR CONFIRMAR |
| F7b | `/jer-video` | ⏳ |
| F8 | Capacitación al equipo de redes | ⏳ |

Marca: `brand/BRAND.md`. Comparativa de capas: `specimens/capas/comparativa.jpg`.
