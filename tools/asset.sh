#!/usr/bin/env bash
# Genera un asset de la librería con la RECETA fija de JER → assets/<tema>/<slug>/{original.jpg, cutout.png, meta.json}
#
#   tools/asset.sh <tema>/<slug> "<qué objeto es, en inglés>" [aspect=1:1] [vista=frontal|cenital|textura] [tags]
#   tools/asset.sh navidad/vela-encendida "A cream pillar candle, lit, warm flame" 3:4 frontal "luz,vela"
#
# La receta (luz, cámara, fondo, paleta) es la misma para todos: así los recortes conviven en una escena
# sin verse «pegados». Una textura no se recorta: es fondo a sangre.
# Lotes: CUT=0 en paralelo y luego un solo tools/cutout.sh (ver tools/asset_batch.sh).
set -euo pipefail
cd "$(dirname "$0")/.."
slug=$1; desc=$2; aspect=${3:-1:1}; vista=${4:-frontal}; tags=${5:-}
dir="assets/$slug"; mkdir -p "$dir"
PALETA="Color palette restricted to deep burgundy (#67171A), dark olive green (#3C412D), cream and antique gold."
LUZ="Soft diffused key light from the upper left, gentle fill, tactile realistic material with visible fibers and texture."
case $vista in
  frontal) PROMPT="$desc Isolated single object, centered with generous empty margin, on a perfectly plain seamless light grey studio background (#D9D9D9), no props, no floor line. Product photography, camera at eye level, straight-on 3/4 front view, 100mm lens, everything in sharp focus. $LUZ $PALETA";;
  cenital) PROMPT="$desc Isolated, centered with generous empty margin, flat lay seen from directly above on a perfectly plain seamless light grey background (#D9D9D9), no props. Product photography, everything in sharp focus. $LUZ $PALETA";;
  textura) PROMPT="$desc Fills the entire frame edge to edge, seen straight from above, perfectly even soft lighting, no objects, no vignette.";;
  *) echo "vista: frontal | cenital | textura" >&2; exit 1;;
esac
# Ya generado → no se vuelve a pagar (FORCE=1 para regenerar).
if ls "$dir"/original.* >/dev/null 2>&1 && [ "${FORCE:-0}" != 1 ]; then :; else
for try in 1 2; do tools/gen_image.sh "$PROMPT" --out "$dir/original" --aspect "$aspect" >/dev/null 2>&1 && break
  [ $try = 2 ] && { echo "FAIL $slug" >&2; exit 1; }; sleep 5; done
fi
# CUT=0 en lotes paralelos: BiRefNet usa ~1 GB por proceso. Después: tools/cutout.sh assets/<tema>/*/
if [ "$vista" != textura ] && [ "${CUT:-1}" = 1 ]; then tools/cutout.sh "$dir/" >/dev/null 2>&1; fi
python3 - "$dir" "$slug" "$desc" "$vista" "$aspect" "$tags" <<'PY'
import json, sys
from pathlib import Path
d, slug, desc, vista, aspect, tags = sys.argv[1:]
p = Path(d) / "meta.json"; m = json.loads(p.read_text()) if p.exists() else {}
m.update({"slug": slug, "tema": slug.split("/")[0], "descripcion": desc, "vista": vista, "aspect_gen": aspect,
          "tags": [t for t in tags.split(",") if t], "origen": "gemini-3-pro-image (IA)"})
p.write_text(json.dumps(m, ensure_ascii=False, indent=2) + "\n")
PY
echo "ok $slug"
