#!/usr/bin/env bash
# Envoltorio: playwright 1.54 (chromium-1181 en caché) + pillow para el QA de las capturas.
exec uv run --quiet --no-project --with "playwright==1.54.0" --with pillow --with segno python "$(dirname "$0")/pantalla.py" "$@"
