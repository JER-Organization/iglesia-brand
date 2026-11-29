#!/usr/bin/env python3
"""Lámina de muestra de una serie de JER (/jer-serie) + QA de lectura en el móvil y en la miniatura.

    uv run -q --no-project --with pillow python muestra.py <repo>/series/<slug> [--titulo "…"]

Lee los renders de series/<slug>/muestra/<capa>/<caso>/ (PNG + qa.json de `render.sh --report`) y:
  1. QA de lectura: cada texto a su tamaño real en el dispositivo — story/feed/square a 390 px de ancho
     (móvil), screen a 320 px (miniatura de YouTube en la lista de sugeridos). < 9 px = ⚠.
     Avisa también de DESBORDA, texto al mínimo, zona segura del story y textos tapados.
  2. Miniatura de YouTube: screen 1920×1080 → miniatura_1280x720.jpg (lo que se sube a YouTube, < 2 MB)
     y miniatura_320.png (para mirarla al tamaño en que se ve).
  3. Lámina: series/<slug>/muestra.jpg — una fila por capa/caso, los formatos a la misma altura,
     con la vista de móvil al lado. Rótulo «MUESTRA — texto de ejemplo, no publicar».
Sale con código 1 si hay algún ⚠ (no se da la serie por buena con avisos).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ANCHO_VISTA = {"story": 390, "feed": 390, "square": 390, "screen": 320}
MIN_PX = 9
ORDEN = ["story", "feed", "square", "screen"]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("serie", type=Path)
    ap.add_argument("--titulo")
    ap.add_argument("--alto", type=int, default=720, help="alto de cada fila de la lámina")
    a = ap.parse_args()
    d = a.serie.resolve()
    repo = d.parent.parent
    fuente = repo / "brand/fonts/Archivo.ttf"
    f_rot = ImageFont.truetype(str(fuente), 22)
    f_tit = ImageFont.truetype(str(fuente), 30)
    casos = sorted(q.parent for q in (d / "muestra").glob("**/qa.json"))
    if not casos:
        sys.exit(f"[muestra] no hay renders en {d / 'muestra'} (render.sh … --out series/<slug>/muestra/<capa>/<caso> --report …/qa.json)")
    avisos, filas = [], []
    for c in casos:
        qa = json.loads((c / "qa.json").read_text())
        nombre = str(c.relative_to(d / "muestra"))
        celdas = []
        for fmt in sorted(qa, key=lambda f: ORDEN.index(f) if f in ORDEN else 9):
            info = qa[fmt]
            png = repo / info["png"]
            im = Image.open(png).convert("RGB")
            W, H = im.size
            k = ANCHO_VISTA.get(fmt, 390) / W
            if not info["status"].startswith("OK"):
                avisos.append(f"{nombre} {fmt}: {info['status']}")
            for t in info.get("textos", []):
                if t["px"] * k < MIN_PX:
                    avisos.append(f"{nombre} {fmt}: «{t['texto'][:30]}» mide {t['px'] * k:.1f} px a {ANCHO_VISTA[fmt]} px de ancho (< {MIN_PX})")
            for s in info.get("zonaSegura", []):
                avisos.append(f"{nombre} {fmt}: «{s}» fuera de la zona segura del story (260 px arriba / 360 abajo)")
            for t in info.get("tapado", []):
                avisos.append(f"{nombre} {fmt}: «{t['slot']}» tapado {t['pct']} % por {t['objeto']} (mirarlo)")
            if fmt == "screen":
                im.resize((1280, 720), Image.LANCZOS).save(c / "miniatura_1280x720.jpg", quality=92)
                im.resize((320, 180), Image.LANCZOS).save(c / "miniatura_320.png")
            vista = im.resize((ANCHO_VISTA.get(fmt, 390), round(H * k)), Image.LANCZOS)
            grande = im.resize((round(W * a.alto / H), a.alto), Image.LANCZOS)
            celdas += [(f"{fmt} {W}×{H}", grande), (f"{fmt} a {vista.width} px", vista)]
        filas.append((nombre, celdas))
    pad, rot = 24, 34
    ancho = max(sum(im.width + pad for _, im in cel) for _, cel in filas) + pad
    alto = 70 + sum(max(im.height for _, im in cel) + rot + pad + 30 for _, cel in filas)
    lam = Image.new("RGB", (ancho, alto), (24, 24, 26))
    g = ImageDraw.Draw(lam)
    g.text((pad, 20), (a.titulo or f"Serie {d.name}") + " — MUESTRA: texto de ejemplo, no publicar", font=f_tit, fill=(240, 200, 120))
    y = 70
    for nombre, cel in filas:
        g.text((pad, y), nombre, font=f_rot, fill=(230, 230, 230))
        y += 30
        x = pad
        for rotulo, im in cel:
            lam.paste(im, (x, y + rot))
            g.text((x, y + 4), rotulo, font=f_rot, fill=(170, 170, 170))
            x += im.width + pad
        y += max(im.height for _, im in cel) + rot + pad
    out = d / "muestra.jpg"
    lam.save(out, quality=85)
    print(f"[muestra] {out.relative_to(repo)}  ({len(casos)} casos)")
    for c in casos:
        if (c / "miniatura_1280x720.jpg").exists():
            print(f"[muestra] miniatura: {(c / 'miniatura_1280x720.jpg').relative_to(repo)}")
    for w in avisos:
        print(f"[muestra] ⚠ {w}")
    if not avisos:
        print("[muestra] sin avisos — igual hay que MIRAR la lámina y cada PNG")
    return 1 if avisos else 0


if __name__ == "__main__":
    sys.exit(main())
