#!/usr/bin/env bash
# La key de Gemini se inyecta desde el llavero; nunca pasa por la salida ni por un archivo.
exec secret run -e GEMINI_API_KEY=iglesia/gemini/api-key -- python3 "$(dirname "$0")/gen_image.py" "$@"
