#!/usr/bin/env bash
# Renderiza las 4 piezas de prueba de una o varias direcciones y arma la hoja comparativa.
# Uso: specimens/direcciones/render.sh [a-editorial b-movimiento c-casa]
set -euo pipefail
cd "$(dirname "$0")/../.."
D=specimens/direcciones
dirs=("${@:-a-editorial b-movimiento c-casa}"); [ $# -eq 0 ] && dirs=(a-editorial b-movimiento c-casa)
declare -A FMT=([lanzamiento]=feed [reel]=story [pantalla]=screen [meta]=story)
for d in "${dirs[@]}"; do
  [ -f "$D/$d/template.html" ] || { echo "sin plantilla: $d"; continue; }
  for p in lanzamiento reel pantalla meta; do
    tools/render.sh "$D/$d" --data "$D/_data/$p.json" --tokens "$D/$d/tokens.json" \
      --formats "${FMT[$p]}" --out "$D/$d/out/$p" | sed "s/^/[$d] /"
  done
done
uv run -q --no-project --with pillow python - "${dirs[@]}" <<'PY'
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
D = Path("specimens/direcciones")
H, pad = 640, 24
try: font = ImageFont.truetype("DejaVuSans-Bold.ttf", 28)
except OSError: font = ImageFont.load_default()
rows = []
for d in sys.argv[1:]:
    ims = []
    for p in ("lanzamiento", "reel", "meta", "pantalla"):
        f = next((D / d / "out" / p).glob("*.png"), None)
        if f:
            im = Image.open(f).convert("RGB"); ims.append(im.resize((int(im.width * H / im.height), H)))
    if ims: rows.append((d, ims))
W = max(sum(i.width for i in ims) + pad * (len(ims) + 1) for _, ims in rows)
sheet = Image.new("RGB", (W, len(rows) * (H + pad + 50) + pad), "#141414")
dr = ImageDraw.Draw(sheet); y = pad
for d, ims in rows:
    dr.text((pad, y), d, fill="#ddd", font=font); y += 44; x = pad
    for im in ims: sheet.paste(im, (x, y)); x += im.width + pad
    y += H + pad
sheet.save(D / "comparativa.jpg", quality=88); print("→", D / "comparativa.jpg")
PY
