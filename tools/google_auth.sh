#!/usr/bin/env bash
# Una sola vez: autoriza la cuenta de Google donde vivirán los artes (ver tools/google_auth.py).
cd "$(dirname "$0")/.."
exec secret run -e GOOGLE_CLIENT_ID=iglesia/google/client-id -e GOOGLE_CLIENT_SECRET=iglesia/google/client-secret \
  -- python3 tools/google_auth.py
