"""jer-pinterest — baja pines de IMAGEN de Pinterest a la librería de referencias de JER y los mide.

Subcomandos:
  ingest <url|archivo>...   descarga (gallery-dl) + mide cada pin; un directorio por imagen
  analyze <ref-dir>         re-mide una referencia ya descargada
  moodboard [--only a,b]    hoja con todas las referencias numeradas (para comparar de un vistazo)
  catalog                   reconstruye CATALOG.md + catalog.jsonl desde los ref.json
  status                    qué referencias faltan por traducir (sin CLAUDE.md o sin ref.json)
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import unicodedata
import urllib.request
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageStat

DEFAULT_LIB = Path(os.environ.get("JER_REFS_LIB", Path(__file__).resolve().parents[3] / "refs")).expanduser()
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"}
PREVIEW_MAX = 1280   # lado mayor del preview que lee Claude (el original queda intacto)
GRID = 3             # zonas de luminancia: GRID × GRID


# ─────────────────────────────── utilidades ───────────────────────────────

def run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, check=True, capture_output=True, text=True)


def slugify(text: str, max_len: int = 48) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return text[:max_len].rstrip("-") or "sin-titulo"


def resolve_short(url: str) -> str:
    """pin.it/xxxx es un redirect: se resuelve a la URL real del pin."""
    if "pin.it/" not in url:
        return url
    req = urllib.request.Request(url, method="HEAD", headers=UA)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.geturl().split("?")[0]


def read_inputs(items: list[str]) -> list[str]:
    urls: list[str] = []
    for item in items:
        p = Path(item).expanduser()
        if p.is_file():
            urls += [ln.strip() for ln in p.read_text().splitlines() if ln.strip() and not ln.startswith("#")]
        else:
            urls.append(item)
    return urls


def gallery_entries(url: str, limit: int | None) -> list[tuple[str, dict]]:
    """gallery-dl -j: lista de (url_de_descarga, metadata) para un pin, tablero, sección o búsqueda."""
    cmd = ["gallery-dl", "-j", "--simulate"]
    if limit:
        cmd += ["--range", f"1-{limit}"]
    data = json.loads(run(cmd + [url]).stdout or "[]")
    out = []
    for e in data:
        # Formato de gallery-dl -j: [tipo, url, metadata] para cada archivo (tipo 3 = URL).
        if isinstance(e, list) and len(e) == 3 and isinstance(e[1], str) and isinstance(e[2], dict):
            out.append((e[1], e[2]))
    return out


# ─────────────────────────────── color y zonas ───────────────────────────────

def lum(rgb: tuple[int, ...]) -> float:
    """Luminancia relativa WCAG (0–1)."""
    def ch(c: float) -> float:
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb[:3]
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def swatches(img: Image.Image, n: int) -> list[dict]:
    q = img.quantize(colors=n, method=Image.Quantize.MEDIANCUT)
    pal = q.getpalette()[: n * 3]
    counts = sorted(q.getcolors(), reverse=True)
    total = sum(c for c, _ in counts)
    return [{"hex": "#%02X%02X%02X" % tuple(pal[i * 3: i * 3 + 3]), "share": round(c / total, 3)}
            for c, i in counts]


def palette(im: Image.Image) -> dict:
    """`base`: lo que domina (suele ser el fondo). `acentos`: solo píxeles saturados."""
    small = im.convert("RGB")
    small.thumbnail((256, 256))
    hsv = small.convert("HSV").tobytes()
    rgb = small.tobytes()
    sat = [tuple(rgb[i:i + 3]) for i in range(0, len(rgb), 3) if hsv[i + 1] > 90 and hsv[i + 2] > 50]
    acentos: list[dict] = []
    if len(sat) > 150:
        strip = Image.new("RGB", (len(sat), 1))
        strip.putdata(sat)
        acentos = swatches(strip, 5)
        for a in acentos:
            a["share_de_la_imagen"] = round(a.pop("share") * len(sat) / (small.width * small.height), 3)
    return {"base": swatches(small, 6), "acentos": acentos}


def zones(im: Image.Image) -> dict:
    """Luminancia media y 'calma' (inverso del detalle) por zona de una grilla GRID×GRID.

    Una zona calma (poco borde) es candidata a espacio para texto; una zona con mucho detalle es
    donde está el sujeto. Sirve para describir la composición con números, no para decidirla.
    """
    g = im.convert("L")
    g.thumbnail((300, 300))
    edges = g.filter(ImageFilter.FIND_EDGES)
    w, h = g.size
    names = {0: "arriba", 1: "medio", 2: "abajo"}, {0: "izq", 1: "centro", 2: "der"}
    rows = []
    for r in range(GRID):
        for c in range(GRID):
            box = (c * w // GRID, r * h // GRID, (c + 1) * w // GRID, (r + 1) * h // GRID)
            L = ImageStat.Stat(g.crop(box)).mean[0] / 255
            detail = ImageStat.Stat(edges.crop(box)).mean[0]
            rows.append({"zona": f"{names[0][r]}-{names[1][c]}", "luminancia": round(L, 2),
                         "detalle": round(detail, 1)})
    calmest = sorted(rows, key=lambda z: z["detalle"])[:3]
    return {"grilla": rows, "zonas_calmas": [z["zona"] for z in calmest]}


def aspect_label(w: int, h: int) -> str:
    r = w / h
    known = {"9:16": 9 / 16, "4:5": 4 / 5, "2:3": 2 / 3, "3:4": 3 / 4, "1:1": 1.0, "16:9": 16 / 9, "3:2": 1.5, "4:3": 4 / 3}
    name, val = min(known.items(), key=lambda kv: abs(kv[1] - r))
    return name if abs(val - r) < 0.03 else f"{r:.2f}:1"


# ─────────────────────────────── análisis ───────────────────────────────

def image_file(ref: Path) -> Path | None:
    hits = [p for p in ref.glob("image.*") if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".gif")]
    return hits[0] if hits else None


def analyze(ref: Path) -> dict:
    src = image_file(ref)
    if not src:
        raise SystemExit(f"{ref}: no hay image.*")
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        w, h = im.size
        prev = im.copy()
        prev.thumbnail((PREVIEW_MAX, PREVIEW_MAX))
        prev.save(ref / "preview.jpg", quality=88)
        pal = palette(im)
        z = zones(im)
        L = ImageStat.Stat(im.convert("L")).mean[0] / 255
    a = {
        "imagen": {"archivo": src.name, "ancho": w, "alto": h, "aspect": aspect_label(w, h),
                   "baja_resolucion": max(w, h) < 1000},
        "luminancia_media": round(L, 2),
        "clave": "oscura" if L < 0.35 else "clara" if L > 0.65 else "media",
        "paleta": pal,
        "zonas": z,
        "analizado_at": datetime.now().isoformat(timespec="seconds"),
    }
    (ref / "analysis.json").write_text(json.dumps(a, indent=2, ensure_ascii=False))
    return a


def print_plan(ref: Path, a: dict) -> None:
    im = a["imagen"]
    acc = ", ".join(x["hex"] for x in a["paleta"]["acentos"][:4]) or "sin acentos saturados"
    print(f"\n── {ref.name}")
    print(f"   {im['ancho']}×{im['alto']} {im['aspect']} · clave {a['clave']} · acentos {acc}"
          + ("  ⚠ baja resolución" if im["baja_resolucion"] else ""))
    print(f"   zonas calmas: {', '.join(a['zonas']['zonas_calmas'])}")
    print(f"   leer: {ref / 'preview.jpg'}  →  escribir CLAUDE.md + ref.json")


# ─────────────────────────────── descarga ───────────────────────────────

def find_existing(lib: Path, pin_id: str) -> Path | None:
    hits = [p for p in lib.glob(f"*--{pin_id}") if image_file(p)]
    return hits[0] if hits else None


def download(url: str, dest: Path) -> None:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as resp, open(dest, "wb") as f:
        shutil.copyfileobj(resp, f)


def fetch(dl_url: str, m: dict, lib: Path) -> tuple[Path | None, str]:
    pin_id = str(m.get("id") or "")
    if not pin_id:
        return None, "sin id de pin"
    if existing := find_existing(lib, pin_id):
        return existing, "ya estaba"
    es_video = dl_url.startswith("ytdl:")
    if es_video:
        # Pin de video: se guarda su portada como referencia fija; el video, si hace falta, va a refs/motion/ (ver /jer-pantalla).
        dl_url = ((m.get("images") or {}).get("orig") or {}).get("url") or ""
        if not dl_url:
            return None, "pin de video sin portada"
    title = m.get("grid_title") or m.get("title") or (m.get("description") or "")[:60] or pin_id
    ref = lib / f"{slugify(title)}--{pin_id}"
    ref.mkdir(parents=True, exist_ok=True)
    ext = Path(dl_url.split("?")[0]).suffix.lower() or ".jpg"
    try:
        download(dl_url, ref / f"image{ext}")
    except Exception as exc:  # red / 403 del CDN
        shutil.rmtree(ref, ignore_errors=True)
        return None, f"falló la descarga: {exc}"
    pinner = m.get("pinner") or {}
    source = {
        "pin_id": pin_id,
        # Las búsquedas devuelven ids opacos («e1_…»), no el número del pin: ahí no hay URL válida.
        "url": f"https://www.pinterest.com/pin/{pin_id}/" if pin_id.isdigit() else None,
        "imagen_url": dl_url,
        "titulo": m.get("grid_title") or m.get("title"),
        "descripcion": m.get("description"),
        "autor": pinner.get("full_name") or pinner.get("username"),
        "dominio": m.get("domain"),
        "link_original": m.get("link"),
        "es_video": es_video,
        "repins": m.get("repin_count"),
        "publicado": m.get("created_at"),
        "descargado_at": datetime.now().isoformat(timespec="seconds"),
        "licencia": "tercero — solo referencia interna, no redistribuir ni publicar",
    }
    (ref / "source.json").write_text(json.dumps(source, indent=2, ensure_ascii=False))
    return ref, "descargado" + (" (portada de video)" if es_video else "")


# ─────────────────────────────── moodboard y catálogo ───────────────────────────────

def load_refs(lib: Path) -> list[Path]:
    return sorted(p for p in lib.glob("*--*") if p.is_dir() and image_file(p))


def cmd_moodboard(args: argparse.Namespace) -> None:
    """Hoja de contacto numerada: el número es el índice del catálogo, para hablar de «la 7»."""
    lib = Path(args.lib).expanduser()
    refs = load_refs(lib)
    if args.only:
        keys = [k.strip() for k in args.only.split(",")]
        refs = [r for r in refs if any(k in r.name for k in keys)]
    if not refs:
        sys.exit("no hay referencias")
    col_w, cols, pad = 300, min(args.cols, len(refs)), 14
    tiles = []
    for i, r in enumerate(refs, 1):
        src = r / "preview.jpg" if (r / "preview.jpg").exists() else image_file(r)
        with Image.open(src) as im:
            im = im.convert("RGB")
            im.thumbnail((col_w, col_w * 2))
            tiles.append((i, r, im.copy()))
    try:
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", 20)
    except OSError:
        font = ImageFont.load_default()
    # Masonry simple: cada imagen va a la columna más corta.
    heights = [pad] * cols
    pos = []
    for i, r, im in tiles:
        c = heights.index(min(heights))
        pos.append((c * (col_w + pad) + pad, heights[c], i, im))
        heights[c] += im.height + pad
    sheet = Image.new("RGB", (cols * (col_w + pad) + pad, max(heights)), "#1b1b1b")
    d = ImageDraw.Draw(sheet)
    for x, y, i, im in pos:
        sheet.paste(im, (x, y))
        d.rectangle((x, y, x + 40, y + 30), fill="#000")
        d.text((x + 6, y + 4), str(i), fill="#fff", font=font)
    out = lib / "moodboard.jpg"
    sheet.save(out, quality=85)
    index = lib / "moodboard.tsv"
    index.write_text("\n".join(f"{i}\t{r.name}" for i, r, _ in tiles) + "\n")
    print(f"{len(tiles)} referencias → {out}  (índice: {index})")


def cmd_catalog(args: argparse.Namespace) -> None:
    lib = Path(args.lib).expanduser()
    rows, lines = [], []
    for ref in load_refs(lib):
        rj = ref / "ref.json"
        if not rj.exists():
            continue
        data = json.loads(rj.read_text())
        data["ruta"] = ref.name
        rows.append(data)
        lines.append(json.dumps(data, ensure_ascii=False))
    (lib / "catalog.jsonl").write_text("\n".join(lines) + ("\n" if lines else ""))
    md = [
        "# Catálogo de referencias gráficas de JER",
        "",
        f"_Generado por `jer-pinterest catalog` el {datetime.now():%Y-%m-%d %H:%M}. No editar a mano:_",
        "_la fuente es el `ref.json` de cada referencia._",
        "",
        f"**{len(rows)} referencias traducidas.**",
        "",
        "| Referencia | Pieza | Composición | Tipografía | Imagen | Mood | Úsala para | Afinidad JER |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for d in rows:
        md.append(
            f"| [{d.get('titulo_es', d['ruta'])}]({d['ruta']}/CLAUDE.md) "
            f"| {', '.join(d.get('pieza', []))} | {', '.join(d.get('composicion', []))} "
            f"| {', '.join(d.get('tipografia', []))} | {', '.join(d.get('imagen', []))} "
            f"| {', '.join(d.get('mood', []))} | {'; '.join(d.get('usos_jer', [])[:3])} "
            f"| {d.get('afinidad_jer', '')}/5 |"
        )
    (lib / "CATALOG.md").write_text("\n".join(md) + "\n")
    print(f"{len(rows)} referencias → {lib / 'CATALOG.md'} y {lib / 'catalog.jsonl'}")


def cmd_status(args: argparse.Namespace) -> None:
    lib = Path(args.lib).expanduser()
    refs = load_refs(lib)
    pending = 0
    for ref in refs:
        missing = [f for f in ("analysis.json", "preview.jpg", "CLAUDE.md", "ref.json") if not (ref / f).exists()]
        if missing:
            pending += 1
            print(f"PENDIENTE  {ref.name}  falta: {', '.join(missing)}")
    print(f"\n{len(refs)} referencias, {pending} pendientes de traducir.")


# ─────────────────────────────── comandos ───────────────────────────────

def cmd_ingest(args: argparse.Namespace) -> None:
    lib = Path(args.lib).expanduser()
    lib.mkdir(parents=True, exist_ok=True)
    entries: list[tuple[str, dict]] = []
    for u in read_inputs(args.inputs):
        try:
            entries += gallery_entries(resolve_short(u), args.limit)
        except subprocess.CalledProcessError as exc:
            print(f"FALLO  {u}: gallery-dl no pudo leerlo ({(exc.stderr or '').strip()[-200:]})")
    if args.limit:
        entries = entries[: args.limit]
    print(f"{len(entries)} pin(es) → {lib}")

    done, failed = [], []
    for i, (dl, m) in enumerate(entries, 1):
        ref, status = fetch(dl, m, lib)
        print(f"[{i}/{len(entries)}] {status:<12} " + (ref.name if ref else str(m.get('id'))))
        if not ref:
            failed.append((m.get("id"), status))
            continue
        if status == "ya estaba" and (ref / "analysis.json").exists() and not args.reanalyze:
            continue
        done.append((ref, analyze(ref)))
    for ref, a in done:
        print_plan(ref, a)
    if failed:
        print("\nFALLARON:")
        for pid, why in failed:
            print(f"  {pid}  — {why}")
    pending = [r for r in load_refs(lib) if not (r / "ref.json").exists()]
    print(f"\n{len(done)} medida(s) ahora, {len(pending)} por traducir en la librería, {len(failed)} fallida(s).")


def cmd_analyze(args: argparse.Namespace) -> None:
    ref = Path(args.ref).expanduser().resolve()
    print_plan(ref, analyze(ref))


def main() -> None:
    p = argparse.ArgumentParser(prog="jer-pinterest")
    p.add_argument("--lib", default=str(DEFAULT_LIB), help=f"librería (default {DEFAULT_LIB})")
    sub = p.add_subparsers(dest="cmd", required=True)

    i = sub.add_parser("ingest", help="descarga y mide pines (pin, tablero, sección, búsqueda o .txt)")
    i.add_argument("inputs", nargs="+")
    i.add_argument("--limit", type=int, help="máximo de pines (tableros y búsquedas)")
    i.add_argument("--reanalyze", action="store_true", help="re-medir aunque exista analysis.json")
    i.set_defaults(func=cmd_ingest)

    a = sub.add_parser("analyze", help="re-mide una referencia ya descargada")
    a.add_argument("ref")
    a.set_defaults(func=cmd_analyze)

    mb = sub.add_parser("moodboard", help="hoja numerada con todas las referencias")
    mb.add_argument("--only", help="subcadenas de nombre de referencia, separadas por coma")
    mb.add_argument("--cols", type=int, default=6)
    mb.set_defaults(func=cmd_moodboard)

    sub.add_parser("catalog", help="reconstruye CATALOG.md y catalog.jsonl").set_defaults(func=cmd_catalog)
    sub.add_parser("status", help="referencias pendientes de traducir").set_defaults(func=cmd_status)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
