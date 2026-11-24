#!/usr/bin/env python3
"""assets/*/*/meta.json → assets/CATALOG.md + assets/catalogo.jpg (hoja numerada sobre damero).

    uv run -q --no-project --with pillow python tools/asset_catalog.py
"""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
A = ROOT / "assets"
CELL, LABEL, COLS = 300, 46, 6


def checker(w: int, h: int, s: int = 16) -> Image.Image:
    im = Image.new("RGB", (w, h), "#e9e9e9")
    d = ImageDraw.Draw(im)
    for y in range(0, h, s):
        for x in range((y // s % 2) * s, w, 2 * s):
            d.rectangle((x, y, x + s - 1, y + s - 1), fill="#d4d4d4")
    return im


def main() -> None:
    items = []
    for m in sorted(A.glob("*/*/meta.json")):
        meta = json.loads(m.read_text())
        meta["_dir"] = m.parent
        items.append(meta)
    lines = ["# Librería de assets — GENERADO por tools/asset_catalog.py, no editar", "",
             "Uso en un post: `\"objetos\": [{\"src\": \"../../assets/<tema>/<slug>/cutout.png\", \"x\": 50, \"y\": 50, \"w\": 30, \"capa\": \"frente\"}]`.",
             "Texturas: `\"fondo\": \"../../assets/texturas/<slug>/original.jpg\"`. Hoja visual: `assets/catalogo.jpg`.", "",
             "| n | asset | vista | tamaño | tags | descripción |", "|---|---|---|---|---|---|"]
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 17)
    rows = (len(items) + COLS - 1) // COLS
    sheet = Image.new("RGB", (COLS * CELL, max(rows, 1) * (CELL + LABEL)), "#141414")
    for i, m in enumerate(items, 1):
        d = m["_dir"]
        src = d / "cutout.png" if (d / "cutout.png").exists() else next(iter(sorted(d.glob("original.*[gG]"))), None)
        rel = d.relative_to(A)
        size = "×".join(map(str, m.get("size", []))) or "—"
        lines.append(f"| {i} | `{rel}` | {m.get('vista', '')} | {size} | {', '.join(m.get('tags', []))} | {m.get('descripcion', '')[:110]} |")
        if not src:
            continue
        x, y = ((i - 1) % COLS) * CELL, ((i - 1) // COLS) * (CELL + LABEL)
        cell = checker(CELL - 8, CELL - 8)
        im = Image.open(src).convert("RGBA")
        im.thumbnail((CELL - 28, CELL - 28))
        cell.paste(im, ((cell.width - im.width) // 2, (cell.height - im.height) // 2), im)
        sheet.paste(cell, (x + 4, y + 4))
        ImageDraw.Draw(sheet).text((x + 8, y + CELL + 8), f"{i}. {rel.name}"[:30], fill="#ddd", font=font)
    (A / "CATALOG.md").write_text("\n".join(lines) + "\n")
    sheet.save(A / "catalogo.jpg", quality=86)
    print(f"{len(items)} assets → assets/CATALOG.md · assets/catalogo.jpg")


if __name__ == "__main__":
    main()
