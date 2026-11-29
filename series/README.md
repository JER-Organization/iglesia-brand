# Series y capas — índice

Lo mantiene `/jer-serie`. Arquitectura: `brand/BRAND.md` §2 (marca madre + capas).

| Slug | Tipo | Qué fija | Archivos | Estado |
|---|---|---|---|---|
| `navidad-2026` | campaña (capa de tokens) | atmósfera de Navidad: bordó/oliva/crema, Playfair + Ballet | `tokens.json` | aprobada (tipografía 2026-11-23); la crea el flujo de campañas, no `/jer-serie` |
| `mas-cerca-2026` | campaña (capa de tokens) | atmósfera de «Más Cerca»: vino, rosa, crema, blanco; Archivo; video con cama acústica y cierre «Más cerca» | `tokens.json` | **PROPUESTA** (paleta del documento de la campaña; Poppins sugerida → Archivo por BRAND §2) |
| `predica-60s` | 1 · serie de contenido | estructura de la portada «Prédica en 60 s» (story, feed, miniatura YouTube) | `SERIE.md` · `muestra.jpg` · `templates/serie-predica-60s/` | propuesta 2026-11-23 |
| `ejemplo-serie-predicas` | 2 · serie de prédicas | atmósfera de ejemplo «Casa sobre la roca» | `SERIE.md` · `tokens.json` · `muestra.jpg` | **EJEMPLO — no aprobada** |

## Cómo se combinan

- **Capa de tokens** (`tokens.json`, `--tokens`): marca madre → campaña → serie de prédicas. Cambia la atmósfera.
- **Plantilla de serie** (`templates/serie-<slug>/`): la estructura. Funciona con cualquier capa.
- En un arte: `"plantilla": "serie-<slug>"` y, si es una serie de prédicas, `"tokens": "<slug>"`
  (`tools/arte.py` la pone por encima de la campaña).

## Series del plan de contenido sin identidad todavía

Anuncios JER · Historias Vida y Familia · La pregunta · Domingo en 60 s · Tendencias JER · Café con los
pastores (`plan/README.md`). Cada una: `/jer-serie contenido <slug>`.

Los PNG de muestra (`*/muestra/`) no van a git: se regeneran con `render-muestra.sh` de cada serie.
