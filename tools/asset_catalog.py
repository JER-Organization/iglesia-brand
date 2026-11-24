#!/usr/bin/env python3
"""assets/*/*/meta.json → assets/catalog.jsonl + assets/CATALOG.md + assets/catalogo.jpg

    uv run -q --no-project --with pillow python tools/asset_catalog.py            # todo
    uv run -q --no-project --with pillow python tools/asset_catalog.py --sheet navidad/arbol-terciopelo-oliva,general/vela  \
        --out /tmp/x.jpg                                                         # hoja de candidatos

- catalog.jsonl: una línea por asset con su `ficha` (vocabulario de jer-asset/references/taxonomia.md),
  la versión actual, cuántas versiones hay, tamaño y aspecto. Es lo que filtra /jer-arte.
- CATALOG.md: lo mismo para leer, y la lista de assets SIN ficha (pendientes de /jer-asset).
- catalogo.jpg: hoja numerada sobre damero (se ve la transparencia).
"""
from __future__ import annotations

import argparse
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


def load() -> list[dict]:
    items = []
    for m in sorted(A.glob("*/*/meta.json")):
        meta = json.loads(m.read_text())
        d = m.parent
        cur = meta.get("actual", 1)
        vdir = d / f"v{cur}"
        img = vdir / "cutout.png" if (vdir / "cutout.png").exists() else next(iter(sorted(vdir.glob("original.*[gG]"))), None)
        ver = next((v for v in meta.get("versiones", []) if v["v"] == cur), {})
        size = ver.get("size")
        if img and not size:
            with Image.open(img) as im:
                size = list(im.size)
        items.append({
            "id": str(d.relative_to(A)), "tema": meta.get("tema"), "vista": meta.get("vista"),
            "actual": cur, "versiones": len(meta.get("versiones", [])),
            "src": f"asset:{d.relative_to(A)}",
            "archivo": str(img.relative_to(ROOT)) if img else None,
            "size": size, "aspect": round(size[0] / size[1], 3) if size else None,
            "ficha": meta.get("ficha"), "tags": meta.get("tags", []),
            "descripcion_gen": ver.get("descripcion", ""),
        })
    return items


def sheet(items: list[dict], out: Path) -> None:
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 17)
    rows = max((len(items) + COLS - 1) // COLS, 1)
    sh = Image.new("RGB", (COLS * CELL, rows * (CELL + LABEL)), "#141414")
    for i, it in enumerate(items, 1):
        if not it["archivo"]:
            continue
        x, y = ((i - 1) % COLS) * CELL, ((i - 1) // COLS) * (CELL + LABEL)
        cell = checker(CELL - 8, CELL - 8)
        im = Image.open(ROOT / it["archivo"]).convert("RGBA")
        im.thumbnail((CELL - 28, CELL - 28))
        cell.paste(im, ((cell.width - im.width) // 2, (cell.height - im.height) // 2), im)
        sh.paste(cell, (x + 4, y + 4))
        label = f"{i}. {it['id'].split('/')[-1]}" + (f" v{it['actual']}/{it['versiones']}" if it["versiones"] > 1 else "")
        ImageDraw.Draw(sh).text((x + 8, y + CELL + 8), label[:30], fill="#ddd", font=font)
    sh.save(out, quality=86)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sheet", help="ids separados por coma → solo una hoja de esos candidatos")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    items = load()
    if a.sheet:
        want = a.sheet.split(",")
        sel = [it for w in want for it in items if it["id"] == w]
        sheet(sel, a.out or A / "candidatos.jpg")
        print(f"{len(sel)} candidatos → {a.out or A / 'candidatos.jpg'}")
        return
    with (A / "catalog.jsonl").open("w") as f:
        for it in items:
            f.write(json.dumps(it, ensure_ascii=False) + "\n")
    lines = ["# Librería de assets — GENERADO por tools/asset_catalog.py, no editar", "",
             "Uso en un post: `{\"src\": \"asset:<tema>/<slug>\"}` (versión actual) o `\"asset:<tema>/<slug>@2\"`.",
             "Filtrar: `assets/catalog.jsonl`. Hoja visual: `assets/catalogo.jpg`. Taxonomía: skill jer-asset.", "",
             "| n | asset | v | rol | significado | anclaje | sombra | tono | uso |", "|---|---|---|---|---|---|---|---|---|"]
    pend = []
    for i, it in enumerate(items, 1):
        f = it["ficha"] or {}
        if not f:
            pend.append(it["id"])
        lines.append(f"| {i} | `{it['id']}` | {it['actual']}/{it['versiones']} | {', '.join(f.get('rol', []))} | "
                     f"{', '.join(f.get('significado', []))} | {f.get('anclaje', '')} | {f.get('sombra', '')} | "
                     f"{', '.join(f.get('tono_fondo', []))} | {'; '.join(f.get('usos', []))[:70]} |")
    if pend:
        lines += ["", f"## Sin ficha ({len(pend)}) — completar con /jer-asset", ""] + [f"- `{p}`" for p in pend]
    (A / "CATALOG.md").write_text("\n".join(lines) + "\n")
    sheet(items, A / "catalogo.jpg")
    print(f"{len(items)} assets ({len(pend)} sin ficha) → assets/catalog.jsonl · CATALOG.md · catalogo.jpg")


if __name__ == "__main__":
    main()
