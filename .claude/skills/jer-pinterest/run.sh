#!/usr/bin/env bash
# jer-pinterest — wrapper efímero con uv. gallery-dl viene de `uv tool install gallery-dl`.
set -euo pipefail
DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
command -v gallery-dl >/dev/null || { echo "falta gallery-dl: uv tool install gallery-dl" >&2; exit 1; }
exec uv run --quiet --no-project --python 3.11 --with "pillow>=10.1" python "$DIR/pin.py" "$@"
