#!/usr/bin/env python3
"""Recorta un asset generado (original.jpg sobre fondo gris liso) → cutout.png con alfa, ajustado a su caja.

Uso:
    tools/cutout.sh assets/navidad/<objeto>/            # todas sus versiones sin recortar
    tools/cutout.sh assets/navidad/<objeto>/v2/         # una versión
    tools/cutout.sh assets/navidad/*/                   # todos los que falten (--force rehace)

Segmentación local con rembg + BiRefNet (respeta pelusa de lana y terciopelo). La primera vez baja el
modelo (~1 GB) a ~/.u2net. La sombra NO se conserva: la pone la plantilla, igual para todos los
objetos, así la escena tiene una sola luz.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from PIL import Image
from rembg import new_session, remove

MODEL = "birefnet-general"
BG = (217, 217, 217)   # el gris liso de la receta (#D9D9D9)


def decontaminate(rgb: Image.Image, mask: Image.Image) -> Image.Image:
    """Alfa suave + quita el gris del fondo que tiñe los bordes semitransparentes.

    En el borde, el color observado es I = a·F + (1−a)·BG. Despejando F = (I − (1−a)·BG) / a se recupera
    el color real del objeto: sin halo gris ni filo claro sobre fondos oscuros (pelusa de lana, terciopelo).
    """
    import numpy as np
    I = np.asarray(rgb, dtype=np.float32)
    a = np.asarray(mask, dtype=np.float32) / 255.0
    a = np.where(a < 0.04, 0.0, np.where(a > 0.97, 1.0, a))          # ruido del fondo / interior sólido
    a3 = a[..., None]
    F = np.where(a3 > 0.05, (I - (1 - a3) * np.array(BG, np.float32)) / np.maximum(a3, 0.05), I)
    out = np.dstack([np.clip(F, 0, 255), a * 255]).astype("uint8")
    return Image.fromarray(out, "RGBA")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("dirs", nargs="+", type=Path)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--pad", type=int, default=8, help="px transparentes alrededor del objeto")
    a = ap.parse_args()
    session = None
    # Acepta la carpeta del asset (recorta todas sus versiones sin cutout) o una versión vN concreta.
    targets = []
    for d in a.dirs:
        isver = lambda q: q.is_dir() and re.fullmatch(r"v\d+", q.name)   # «vela-encendida» no es una versión
        targets += [d] if isver(d) else sorted(q for q in d.glob("v*") if isver(q))
    for d in targets:
        src = next(iter(sorted(d.glob("original.*[gG]"))), None)
        out = d / "cutout.png"
        if not src or (out.exists() and not a.force):
            continue
        session = session or new_session(MODEL)
        rgb = Image.open(src).convert("RGB")
        # Máscara SUAVE (sin post_process_mask, que la binariza y deja bordes duros con escalones).
        mask = remove(rgb, session=session, only_mask=True, post_process_mask=False)
        im = decontaminate(rgb, mask)
        box = im.getchannel("A").getbbox()
        if not box:
            print(f"VACÍO {d}", file=sys.stderr)
            continue
        l, t, r, b = box
        im = im.crop((max(l - a.pad, 0), max(t - a.pad, 0), min(r + a.pad, im.width), min(b + a.pad, im.height)))
        im.save(out, optimize=True)
        # El tamaño queda en la versión dentro de meta.json.
        meta_p = d.parent / "meta.json"
        if meta_p.exists():
            meta = json.loads(meta_p.read_text())
            for v in meta.get("versiones", []):
                if f"v{v['v']}" == d.name:
                    v["size"] = list(im.size)
            meta_p.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n")
        print(f"ok {out}  {im.width}×{im.height}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
