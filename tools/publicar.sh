#!/usr/bin/env bash
# Motor de publicación (ver tools/publicar.py). No publica nada: prepara el paquete y registra lo publicado.
cd "$(dirname "$0")/.."
exec uv run --quiet --no-project --with pillow python tools/publicar.py "$@"
