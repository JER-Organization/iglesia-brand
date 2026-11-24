#!/usr/bin/env bash
# Motor de artes (ver tools/arte.py). «publicar» y «hoja» hablan con Google: las credenciales las inyecta
# `secret run` desde el llavero (nunca se ven). Se crean una vez con tools/google_auth.sh.
cd "$(dirname "$0")/.."
PY=(uv run --quiet --no-project --with pillow python tools/arte.py)
case "${1:-}" in
  publicar|hoja)
    exec secret run -e GOOGLE_CLIENT_ID=iglesia/google/client-id -e GOOGLE_CLIENT_SECRET=iglesia/google/client-secret \
         -e GOOGLE_REFRESH_TOKEN=iglesia/google/refresh-token -- "${PY[@]}" "$@";;
  *) exec "${PY[@]}" "$@";;
esac
