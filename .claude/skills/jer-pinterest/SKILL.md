---
name: jer-pinterest
description: Descarga pines de IMAGEN de Pinterest (pin, tablero, sección, búsqueda, pin.it o un .txt con URLs) con gallery-dl a la librería de referencias gráficas de JER Iglesia (`iglesia-brand/refs/`), un directorio por imagen en resolución original. Mide cada una — dimensiones, paleta base y acentos, luminancia y zonas calmas donde cabe texto — y arma un moodboard numerado de toda la librería. Después traduce cada imagen a un `CLAUDE.md` (composición, tipografía, color, qué la hace funcionar, adaptación a JER, receta en HTML) y un `ref.json` con vocabulario controlado, y regenera el catálogo que usan las direcciones visuales y las plantillas. Úsala cuando pidan bajar, guardar, analizar o "traducir" pines o tableros de Pinterest para JER, alimentar la librería de referencias, armar un moodboard o sacar referencias de diseño gráfico (posts, portadas, pantallas) para la iglesia.
argument-hint: <url-pin|url-tablero|búsqueda|pin.it|urls.txt>... [--limit N]  ·  moodboard  ·  catalog  ·  status
allowed-tools: Bash, Read, Write, Edit, Agent
---

# jer-pinterest — de un pin a una referencia gráfica lista para recrear

Aquí son **imágenes fijas** para la línea gráfica de JER Iglesia (los pines de video se guardan como su portada).

```
refs/                                   # $JER_REFS_LIB para otra ruta
├── moodboard.jpg · moodboard.tsv            # GENERADOS: hoja numerada + índice n → referencia
├── CATALOG.md · catalog.jsonl               # GENERADOS desde los ref.json — no editar a mano
└── <slug>--<pin_id>/
    ├── image.<ext>                          # original de Pinterest (gitignored: material de terceros)
    ├── preview.jpg                          # ≤1280 px, lo que lee Claude (gitignored)
    ├── source.json                          # url, autor, título, dominio, fecha
    ├── analysis.json                        # medido: tamaño, aspect, paleta, luminancia, zonas
    ├── CLAUDE.md                            # la TRADUCCIÓN (fase 2, la escribe Claude)
    └── ref.json                             # la ficha estructurada (fase 2)
```

## Las trampas, primero

| Trampa | Qué pasa | Qué hacer |
|---|---|---|
| **yt-dlp no baja imágenes** | Solo sirve para pines de video | Se usa `gallery-dl` (`uv tool install gallery-dl`, 1.32.21). Un pin de video se guarda como su portada y se marca `es_video`: si hace falta el movimiento, se baja el video a `refs/motion/` (ver `/jer-pantalla`) |
| **Copiar el look de otra iglesia** | Una librería de 40 pines bonitos produce una marca promedio de Pinterest | Cada traducción termina en **Adaptación a JER** y `afinidad_jer`. Una referencia aporta composición o técnica; nunca su paleta entera, su tipografía ni sus imágenes |
| **3D y fotomontaje** | Los pósters de Navidad más vistos son renders 3D (pesebres dorados, arcos) que el equipo no puede repetir cada semana | `complejidad` ≥ 4 y en la receta decir qué parte se resuelve con una foto real con tratamiento |
| **Fuente exacta** | Desde una imagen no se puede saber la fuente | Clasificación + la pareja más cercana de **Google Fonts** (el plan exige fuentes gratuitas para CapCut y Canva) |
| **Paleta base = fondo** | El mediancut de la imagen entera devuelve el fondo | Mirar `paleta.acentos`; el color de un texto chico se lee en la imagen |
| **Zonas calmas** | Es una medición de detalle, no de intención | Confirmar mirando: un cielo liso es calmo y también puede ser el sujeto |
| **Tags libres** | La librería deja de poder filtrarse | `ref.json` usa **solo** [`references/taxonomia.md`](references/taxonomia.md) |
| **Derechos de autor** | Son piezas de terceros | `image.*` y `preview.*` están en el `.gitignore` del repo. No se publican ni se redistribuyen |

## Fase 1 — descargar y medir (script)

```bash
R="$(git rev-parse --show-toplevel)/.claude/skills/jer-pinterest/run.sh"
$R ingest https://www.pinterest.com/pin/123/                         # un pin
$R ingest https://pin.it/xxxx https://www.pinterest.com/pin/456/      # varios
$R ingest https://www.pinterest.com/<usuario>/<tablero>/              # tablero (o /<sección>/)
$R ingest "https://www.pinterest.com/search/pins/?q=church%20christmas%20poster" --limit 20
$R ingest ~/pines.txt                                                 # una URL por línea
$R moodboard                     # hoja numerada de toda la librería (--only a,b para un subconjunto)
$R status                        # qué falta traducir
$R catalog                       # regenera CATALOG.md + catalog.jsonl
```

Un pin ya bajado no se duplica (se identifica por `--<pin_id>`); `--reanalyze` vuelve a medir.
Prueba (2026-11-23): 6 pines de una búsqueda en ~8 s, originales de 1080×1350 a 1592×1972.

## Fase 2 — traducir (Claude)

Por cada referencia pendiente (`status`):

1. Leer `preview.jpg` y `analysis.json`.
2. Escribir `CLAUDE.md` con [`references/plantilla.md`](references/plantilla.md) y `ref.json` con
   el vocabulario de [`references/taxonomia.md`](references/taxonomia.md).
3. Al terminar el lote: `$R catalog` y `$R moodboard`.

**Lotes grandes (más de 8):** repartir en subagentes de 5–8 referencias cada uno, en paralelo. A
cada uno se le pasan las rutas de sus referencias, la plantilla, la taxonomía y el contexto de JER
(abajo). El catálogo lo regenera el agente principal al final, no los subagentes.

**Contexto de JER que toda traducción necesita** (fuente: `iglesia-brand/CLAUDE.md` y `brand/`):
- Logo: sans extendida, muy gruesa, inclinada ~9°, blanco o negro. Juvenil y con movimiento.
- Lema: «Mi casa, mi familia». Audiencia: jóvenes, familias, comunidad. Ecuador: Navidad
  sin nieve.
- Plan de contenido: fotos reales, sin banco de imágenes; nada de versículos sueltos; 7 series con
  plantilla propia; campañas por temporada (Navidad del 6 al 27 de dic: «personas que este año
  tienen algo que no tenían», meta visible de familias o canastas).
- Producción: plantillas HTML → PNG/video, editables por el equipo de redes.

## Fase 3 — usar la librería

- **Direcciones visuales:** filtrar `catalog.jsonl` por `afinidad_jer ≥ 4`, agrupar por
  `tipografia` + `composicion` y armar cada dirección con 3–5 referencias (`moodboard --only …`).
- **Plantilla nueva:** buscar en el catálogo por `pieza`; la sección «Receta de recreación» del
  `CLAUDE.md` es el punto de partida del HTML en `iglesia-brand/templates/`.
