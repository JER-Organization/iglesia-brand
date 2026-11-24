#!/usr/bin/env bash
# Binarios en Google Drive, conocimiento en git (ver tools/drive.py).
cd "$(dirname "$0")/.."
exec python3 tools/drive.py "$@"
