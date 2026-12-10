"""Claves de API del repo: variables de entorno o el archivo `.env` de la raíz (nunca en git).

Funciona igual en macOS, Linux y Windows. Lo que ya está en el entorno manda sobre el `.env`.
Plantilla: `.env.example` (copiarla a `.env` y llenar solo las claves que se vayan a usar).
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def cargar_env() -> None:
    f = ROOT / ".env"
    if not f.exists():
        return
    for linea in f.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#") or "=" not in linea:
            continue
        k, v = linea.split("=", 1)
        k, v = k.strip().removeprefix("export ").strip(), v.strip().strip('"').strip("'")
        if k and v:
            os.environ.setdefault(k, v)


def clave(nombre: str, para: str) -> str:
    """Devuelve la clave o sale con un mensaje claro (sin mostrar nunca su valor)."""
    cargar_env()
    v = os.environ.get(nombre)
    if not v:
        sys.exit(f"[jer] falta {nombre} ({para}): ponerla en el archivo .env de la raíz del repo "
                 f"(plantilla: .env.example) o como variable de entorno.")
    return v
