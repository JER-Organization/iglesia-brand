#!/usr/bin/env bash
# Binarios en Google Drive, conocimiento en git (ver tools/drive.py).
cd "$(dirname "$0")/.."
exec uv run --quiet --no-project python tools/drive.py "$@"
