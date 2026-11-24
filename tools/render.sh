#!/usr/bin/env bash
# Envoltorio: playwright 1.54 usa el chromium-1181 que ya está en ~/.cache/ms-playwright.
exec uv run --quiet --no-project --with "playwright==1.54.0" python "$(dirname "$0")/render.py" "$@"
