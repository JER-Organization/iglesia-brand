# Motor de render — referencia técnica

Lo usan `/jer-arte`, `/jer-serie` y `/jer-foto`. Reglas de marca en `brand/BRAND.md`; flujo en `CLAUDE.md`.

## Reglas del motor

1. **Los tokens se tocan solo en `brand/tokens.json` (marca madre) y `series/<slug>/tokens.json`**
   (hereda con `"$extends"`). `lib/tokens.css` se genera en cada render. Las plantillas usan solo
   **roles** de color (`--c-fondo`, `--c-claro`, `--c-acento`…), nunca nombres (`--c-bordo`), y los
   motivos de campaña se activan con `body[data-campana="…"]` / `data-campana-only` / `data-campana-hide`.
2. **Las medidas van en `--u`** (1% del lado corto), no en px. Así una plantilla escala entre formatos.
3. **Un render que reporta `DESBORDA` no se publica.** Se acorta el texto o se ajusta la plantilla.

## Renderizar

```bash
tools/render.sh templates/<plantilla> --data posts/<post>/data.json            # los 4 formatos
tools/render.sh templates/<plantilla> --data ... --formats feed,story --debug  # con la zona segura dibujada
tools/render.sh templates/jer --data ... --tokens series/navidad-2026/tokens.json  # capa de campaña
```

Formatos: `feed` 1080×1350 · `square` 1080×1080 · `story` 1080×1920 (zona segura: 260 px arriba y
360 px abajo) · `screen` 1920×1080 (pantallas del culto, YouTube).

Para previsualizar en el navegador: `uv run python -m http.server` en la raíz del repo y abrir
`/templates/<plantilla>/template.html?f=story&debug=1`. Sin `data.json` los slots quedan vacíos.

## Contrato de una plantilla

- Carga `../../lib/tokens.css`, `../../lib/base.css` y al final `../../lib/runtime.js`.
- Estructura: `.canvas` > capas de fondo + `.safe` (todo lo legible va dentro de `.safe`).
- Slots: `data-slot="x"` (texto), `data-slot-src="x"` (img), `data-slot-bg="x"` (fondo). Un slot
  sin dato se oculta.
- Un título variable lleva `data-fit data-fit-min="<px>"`, y su padre debe tener alto acotado.
- Las variaciones por formato van con `body[data-format="story"] …`.

## Librería de assets — el estilo de la línea gráfica

La línea gráfica NO es «foto + texto»: son **objetos táctiles** (terciopelo, lana tejida, papel,
madera) sobre fondos de textura, con el texto **entre capas** (un objeto `frente` tapa parte del título).

```bash
tools/asset.sh navidad/<slug> "<objeto, en inglés>" 3:4 frontal "tags"   # nuevo: genera + recorta + meta
NUEVA=1 [REF=1] [ACTUAL=1] NOTA="…" tools/asset.sh navidad/<slug> "<desc>" # versión nueva (vN+1), no borra
tools/asset_batch.sh assets/lotes/<lote>.tsv                             # lote: 3 en paralelo, 1 recorte, catálogo
uv run -q --no-project --with pillow python tools/asset_catalog.py       # catalog.jsonl + CATALOG.md + catalogo.jpg
```

- **Uso en un data.json:** `"asset:navidad/canasta-mimbre"` (versión actual) o `"…@2"`. `render.py` lo
  resuelve y completa la `sombra` del objeto desde su ficha.
- **Ficha obligatoria** (`meta.json → ficha`, taxonomía en la skill jer-asset): significado, rol, anclaje,
  sombra, tono de fondo, calidad… Un asset sin ficha no existe para `/jer-arte`.
- **Receta fija** en `tools/asset.sh` (fondo gris liso, luz suave arriba-izquierda, cámara frontal 100 mm,
  paleta bordó/oliva/crema/dorado). No se cambia por asset. `frontal` y `cenital` no se mezclan.
- **Sombra según la física** (`lib/base.css`): `apoyo` (contacto + corta), `colgante`, `flotante`, `ninguna`.
  Grano y filtros de escena (`filtro: "vineta calido"`) los pone la plantilla.
- **Recorte local:** rembg + BiRefNet (hasta ~9,6 GB de RAM por proceso, medido con fotos grandes), máscara suave + descontaminación del gris.
  Nunca más de un recorte a la vez (4 en paralelo mataron la sesión por memoria, exit 137).
- ≈ US$ 0,13 por imagen. Los originales de objetos no van a git (cutout + meta sí); las texturas sí.

## QA de un render

`render.py --report` (lo usa `arte.sh render`) mide por formato: desbordes, texto al mínimo, **cuánto de
cada texto tapa cada objeto en píxeles opacos**, textos fuera de la zona segura del story y el tamaño real
de cada texto. `arte.sh inspeccionar` arma la lupa: el arte al tamaño de un móvil + cada texto y cada
objeto al 100 %. Se mira la lupa, no solo el PNG.

## Binarios en Drive (git guarda solo sus IDs)

Recortes, originales, texturas y PNG de artes **no van a git** (`.gitignore`). Viven en Google Drive y el
`meta.json` / `manifest.json` guarda el ID de cada uno.

```bash
tools/drive.sh estado        # cuántos binarios, cuántos con ID, cuántos en esta máquina
tools/drive.sh pendientes    # JSON de lo que falta subir: nombre, carpeta (con ID) y referencia sha256
tools/drive.sh registrar <ruta> <fileId>   # tras subir con el conector, anota el ID
tools/drive.sh pull          # otra máquina: baja lo que falta con curl por el enlace de lectura
```

Subir = conector Google Drive, `create_file` con `base64Content: "sha256:<hex>:<ruta absoluta>"`,
`disableConversionToGoogleType: true` y `parentId` de la carpeta (`plan/drive.json`). Un commit con assets o
artes nuevos sin sus IDs deja a la otra máquina sin esos archivos: `drive.sh estado` antes de commitear.
