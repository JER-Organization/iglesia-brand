#!/usr/bin/env bash
# Muestra de la capa de EJEMPLO (tipo 2) sobre la portada de la serie «Prédica en 60 s». Lo corre /jer-serie.
cd "$(dirname "$0")/../.."
o=series/ejemplo-serie-predicas/muestra/ejemplo/muestra
tools/render.sh templates/serie-predica-60s --data series/ejemplo-serie-predicas/muestra.json \
  --tokens series/ejemplo-serie-predicas/tokens.json --formats story,feed,screen --out "$o" --report "$o/qa.json"
