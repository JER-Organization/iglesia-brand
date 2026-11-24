#!/usr/bin/env bash
# Fotos reales de la comunidad (ver tools/foto.py y la skill /jer-foto). El recorte corre en su propio entorno (rembg).
cd "$(dirname "$0")/.."
exec uv run --quiet --no-project --with pillow --with numpy --with pillow-heif python tools/foto.py "$@"
