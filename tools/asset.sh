#!/usr/bin/env bash
# Genera un asset (o una VERSIÓN nueva de uno) con la RECETA fija de JER.
#
#   tools/asset.sh <tema>/<slug> "<qué objeto es, en inglés>" [aspect=1:1] [vista=frontal|cenital|textura] [tags]
#
#   → assets/<tema>/<slug>/vN/{original.jpg, original.prompt.txt, cutout.png} + meta.json (versiones, actual)
#
# Versiones (nunca se borra trabajo):
#   - Si el slug no existe → v1 (y queda como «actual»).
#   - Si ya existe → no hace nada (no se paga dos veces)… salvo NUEVA=1 → crea v(N+1).
#   - NUEVA=1 REF=1   → la versión nueva usa la actual como referencia (variación del mismo objeto).
#   - ACTUAL=1        → la versión nueva pasa a ser la «actual» (la que usa `asset:<slug>` sin @N).
#   - NOTA="…"        → por qué se hizo esta versión (queda en meta.json).
#   - CUT=0           → no recorta (lotes en paralelo; después un solo tools/cutout.sh).
#
# La receta (luz, cámara, fondo, paleta) es la misma para todos: así los recortes conviven en una escena.
# Una textura no se recorta: es fondo a sangre.
set -euo pipefail
cd "$(dirname "$0")/.."
slug=$1; desc=$2; aspect=${3:-1:1}; vista=${4:-frontal}; tags=${5:-}
base="assets/$slug"; mkdir -p "$base"
last=$(ls -d "$base"/v* 2>/dev/null | sed 's/.*\/v//' | sort -n | tail -1 || true)
if [ -n "$last" ] && [ "${NUEVA:-0}" != 1 ]; then echo "ya existe $slug (v$last) — NUEVA=1 para otra versión"; exit 0; fi
n=$(( ${last:-0} + 1 )); dir="$base/v$n"; mkdir -p "$dir"

PALETA="Color palette restricted to deep burgundy (#67171A), dark olive green (#3C412D), cream and antique gold, plus the natural colors of wood, wicker, bread and fruit."
LUZ="Soft diffused key light from the upper left, gentle fill, tactile realistic material with visible fibers and texture."
case $vista in
  frontal) PROMPT="$desc Isolated single subject, centered with generous empty margin, on a perfectly plain seamless light grey studio background (#D9D9D9), no props, no floor line. Product photography, camera at eye level, straight-on 3/4 front view, 100mm lens, everything in sharp focus. $LUZ $PALETA";;
  cenital) PROMPT="$desc Isolated, centered with generous empty margin, flat lay seen from directly above on a perfectly plain seamless light grey background (#D9D9D9), no props. Product photography, everything in sharp focus. $LUZ $PALETA";;
  textura) PROMPT="$desc Fills the entire frame edge to edge, seen straight from above, perfectly even soft lighting, no objects, no vignette.";;
  *) echo "vista: frontal | cenital | textura" >&2; exit 1;;
esac
refargs=()
if [ "${REF:-0}" = 1 ] && [ -n "$last" ]; then
  cur=$(uv run --quiet --no-project python -c "import json;print(json.load(open('$base/meta.json')).get('actual',$last))")
  refargs=(--ref "$(ls "$base/v$cur"/original.* | head -1)")
  PROMPT="Same object as the reference image, new variation: $PROMPT"
fi
for try in 1 2; do
  tools/gen_image.sh "$PROMPT" --out "$dir/original" --aspect "$aspect" "${refargs[@]}" >/dev/null 2>&1 && break
  [ $try = 2 ] && { rmdir "$dir" 2>/dev/null; echo "FAIL $slug" >&2; exit 1; }; sleep 6
done
if [ "$vista" != textura ] && [ "${CUT:-1}" = 1 ]; then tools/cutout.sh "$base/" >/dev/null 2>&1; fi
uv run --quiet --no-project python - "$base" "$slug" "$desc" "$vista" "$aspect" "$tags" "$n" "${ACTUAL:-0}" "${NOTA:-}" <<'PY'
import json, sys, datetime
from pathlib import Path
base, slug, desc, vista, aspect, tags, n, actual, nota = sys.argv[1:]
n = int(n); p = Path(base) / "meta.json"
m = json.loads(p.read_text()) if p.exists() else {}
m.setdefault("slug", slug); m.setdefault("tema", slug.split("/")[0]); m.setdefault("vista", vista)
m.setdefault("tags", [t for t in tags.split(",") if t]); m.setdefault("origen", "gemini-3-pro-image (IA)")
vers = [v for v in m.get("versiones", []) if v["v"] != n]
vers.append({"v": n, "fecha": datetime.date.today().isoformat(), "descripcion": desc, "vista": vista,
             "aspect_gen": aspect, "nota": nota or ("versión inicial" if n == 1 else "variación")})
m["versiones"] = sorted(vers, key=lambda v: v["v"])
if n == 1 or actual == "1" or "actual" not in m: m["actual"] = n
p.write_text(json.dumps(m, ensure_ascii=False, indent=2) + "\n")
PY
echo "ok $slug v$n"
