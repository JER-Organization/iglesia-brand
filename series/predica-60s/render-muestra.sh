#!/usr/bin/env bash
# Muestra de la serie «predica-60s» con las dos capas (campaña vigente y marca madre). Lo corre /jer-serie.
cd "$(dirname "$0")/../.."
for capa in navidad-2026:series/navidad-2026/tokens.json madre:brand/tokens.json; do
  n=${capa%%:*}; t=${capa#*:}
  for d in muestra muestra-larga; do
    o=series/predica-60s/muestra/$n/$d
    tools/render.sh templates/serie-predica-60s --data series/predica-60s/$d.json --tokens "$t" \
      --formats story,feed,screen --out "$o" --report "$o/qa.json" || echo "[muestra] $n/$d CON PROBLEMAS"
  done
done
