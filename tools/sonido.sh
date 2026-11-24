#!/usr/bin/env bash
# Librería de sonidos de JER (ver tools/sonido.py). Para generar, la key llega por agent-secrets:
#   secret run -e ELEVENLABS_API_KEY=eva/elevenlabs/api-key -- tools/sonido.sh generar sonidos/lotes/<lote>.json
cd "$(dirname "$0")/.."
exec python3 -I tools/sonido.py "$@"
