#!/usr/bin/env python3
"""Recorta un asset generado (original.jpg sobre fondo gris liso) → cutout.png con alfa, ajustado a su caja.

Uso:
    tools/cutout.sh assets/navidad/<objeto>/            # uno
    tools/cutout.sh assets/navidad/*/                   # todos los que falten (--force rehace)

Segmentación local con rembg + BiRefNet (respeta pelusa de lana y terciopelo). La primera vez baja el
modelo (~1 GB) a ~/.u2net. La sombra NO se conserva: la pone la plantilla, igual para todos los
objetos, así la escena tiene una sola luz.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from PIL import Image
from rembg import new_session, remove

MODEL = "birefnet-general"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("dirs", nargs="+", type=Path)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--pad", type=int, default=8, help="px transparentes alrededor del objeto")
    a = ap.parse_args()
    session = None
    for d in a.dirs:
        src = next(iter(sorted(d.glob("original.*[gG]"))), None)
        out = d / "cutout.png"
        if not src or (out.exists() and not a.force):
            continue
        session = session or new_session(MODEL)
        im = remove(Image.open(src).convert("RGB"), session=session, post_process_mask=True)
        alpha = im.getchannel("A")
        # Limpia el halo semitransparente del fondo gris.
        alpha = alpha.point(lambda v: 0 if v < 12 else (255 if v > 243 else v))
        im.putalpha(alpha)
        box = alpha.getbbox()
        if not box:
            print(f"VACÍO {d}", file=sys.stderr)
            continue
        l, t, r, b = box
        im = im.crop((max(l - a.pad, 0), max(t - a.pad, 0), min(r + a.pad, im.width), min(b + a.pad, im.height)))
        im.save(out, optimize=True)
        meta_p = d / "meta.json"
        meta = json.loads(meta_p.read_text()) if meta_p.exists() else {}
        meta.update({"cutout": "cutout.png", "size": list(im.size), "aspect": round(im.width / im.height, 3), "model_cutout": MODEL})
        meta_p.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n")
        print(f"ok {out}  {im.width}×{im.height}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
