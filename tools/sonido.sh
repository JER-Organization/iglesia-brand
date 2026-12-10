#!/usr/bin/env bash
# Librería de sonidos de JER (ver tools/sonido.py). Lo que llama a ElevenLabs usa ELEVENLABS_API_KEY
# de `.env` (raíz del repo) o del entorno: ver .env.example.
cd "$(dirname "$0")/.."
exec uv run --quiet --no-project python -I tools/sonido.py "$@"
