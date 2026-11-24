#!/usr/bin/env bash
exec uv run --quiet --no-project --with "rembg[cpu]==2.0.67" --with pillow python "$(dirname "$0")/cutout.py" "$@"
