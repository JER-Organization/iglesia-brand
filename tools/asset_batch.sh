#!/usr/bin/env bash
# Lote de assets desde un TSV: slug<TAB>descripción<TAB>aspect<TAB>vista<TAB>tags
#   tools/asset_batch.sh lote.tsv      → genera 3 en paralelo, recorta todo en un solo proceso, rehace el catálogo
set -euo pipefail
cd "$(dirname "$0")/.."
tsv=$(realpath "$1")
tr '\t' '\037' < "$tsv" | CUT=0 xargs -P 3 -L1 -d '\n' sh -c 'IFS=$(printf "\037"); set -- $0; tools/asset.sh "$1" "$2" "$3" "$4" "$5"' || true
dirs=$(cut -f1,4 "$tsv" | awk -F'\t' '$2!="textura"{print "assets/"$1"/"}')
tools/cutout.sh $dirs 2>&1 | grep -E "^(ok|VACÍO)" || true
uv run -q --no-project --with pillow python tools/asset_catalog.py || true
