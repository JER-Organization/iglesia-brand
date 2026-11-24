#!/usr/bin/env bash
# Motor de artes (ver tools/arte.py). La subida a Drive la hace Claude con el conector de Google Drive.
cd "$(dirname "$0")/.."
exec uv run --quiet --no-project --with pillow python tools/arte.py "$@"
