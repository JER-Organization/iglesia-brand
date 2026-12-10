#!/usr/bin/env bash
# La clave GEMINI_API_KEY sale de `.env` (raíz del repo) o del entorno: ver .env.example y tools/jer_env.py.
exec uv run --quiet --no-project python "$(dirname "$0")/gen_image.py" "$@"
