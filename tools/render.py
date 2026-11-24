#!/usr/bin/env python3
"""Renderiza una plantilla HTML a PNG en uno o varios formatos de redes.

Uso:
    tools/render.sh templates/<plantilla> --data posts/<post>/data.json [--formats feed,story]
                    [--out posts/<post>/out] [--scale 1] [--debug]

- Regenera lib/tokens.css desde brand/tokens.json en cada corrida (una sola fuente de verdad).
- Sirve el repo por HTTP local (las fuentes y las imágenes cargan igual que en un navegador).
- Falla (exit 2) si algún texto desborda su caja o sale del lienzo: un PNG con texto cortado
  nunca debe llegar a publicarse.
"""
from __future__ import annotations

import argparse
import functools
import http.server
import json
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
FORMATS = {
    "feed": (1080, 1350),    # Instagram/Facebook feed 4:5
    "square": (1080, 1080),  # 1:1
    "story": (1080, 1920),   # stories, portada de reels, estados de WhatsApp
    "screen": (1920, 1080),  # pantallas del culto, YouTube, portada de Facebook (recortar)
}


def build_tokens_css() -> None:
    t = json.loads((ROOT / "brand/tokens.json").read_text())
    lines = []
    for f in t["font"].values():
        lines.append(
            f'@font-face {{ font-family: "{f["family"]}"; src: url("../brand/{f["file"]}"); '
            f'font-weight: {f["weight"]}; font-display: block; }}'
        )
    v = [f"--c-{k}: {val};" for k, val in t["color"].items()]
    v += [f'--f-{k}: "{f["family"]}";' for k, f in t["font"].items()]
    v += [f"--t-{k.replace('_', '-')}: {val};" for k, val in t["type"].items()]
    v += [f"--s-{k.replace('_', '-')}: {val};" for k, val in t["space"].items()]
    v += [f"--r-{k}: {val};" for k, val in t["radius"].items()]
    css = "/* GENERADO por tools/render.py desde brand/tokens.json — no editar */\n"
    css += "\n".join(lines) + "\n:root {\n  " + "\n  ".join(v) + "\n}\n"
    (ROOT / "lib/tokens.css").write_text(css)


def resolve_assets(data: dict, base: Path) -> dict:
    """Rutas relativas del data.json → URL absolutas del servidor local."""
    out = {}
    for k, v in data.items():
        if isinstance(v, str) and v.startswith(("./", "../", "assets/")):
            p = (base / v).resolve()
            if not p.exists():
                sys.exit(f"[render] no existe el asset de «{k}»: {p}")
            v = "/" + str(p.relative_to(ROOT))
        out[k] = v
    return out


def serve() -> tuple[http.server.ThreadingHTTPServer, int]:
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a: object) -> None:
            pass

    handler = functools.partial(Quiet, directory=str(ROOT))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("template", type=Path)
    ap.add_argument("--data", type=Path, required=True)
    ap.add_argument("--formats", default="feed,square,story,screen")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--scale", type=float, default=1.0, help="2 = PNG al doble de resolución")
    ap.add_argument("--debug", action="store_true", help="dibuja la zona segura")
    a = ap.parse_args()

    tpl = (a.template if a.template.is_absolute() else Path.cwd() / a.template).resolve()
    data_file = a.data.resolve()
    out = (a.out or data_file.parent / "out").resolve()
    out.mkdir(parents=True, exist_ok=True)
    data = resolve_assets(json.loads(data_file.read_text()), data_file.parent)
    fmts = [f.strip() for f in a.formats.split(",")]
    if bad := [f for f in fmts if f not in FORMATS]:
        sys.exit(f"[render] formato desconocido: {bad}. Válidos: {list(FORMATS)}")

    build_tokens_css()
    srv, port = serve()
    url = f"http://127.0.0.1:{port}/{(tpl / 'template.html').relative_to(ROOT)}"
    failed = False
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for f in fmts:
            w, h = FORMATS[f]
            page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=a.scale)
            page.add_init_script(
                f"window.__DATA = {json.dumps(data)}; window.__FORMAT = {json.dumps(f)};"
            )
            page.goto(url + ("?debug=1" if a.debug else ""))
            page.wait_for_selector("body[data-ready='1']", timeout=20000)
            rep = page.evaluate("window.__REPORT")
            png = out / f"{f}_{w}x{h}.png"
            page.screenshot(path=str(png), clip={"x": 0, "y": 0, "width": w, "height": h})
            status = "OK"
            if rep["overflow"]:
                status, failed = f"DESBORDA {rep['overflow']}", True
            elif rep["tooSmall"]:
                status = f"AVISO texto al mínimo {rep['tooSmall']}"
            print(f"[render] {f:7s} {w}x{h} → {png.relative_to(ROOT)}  {status}")
            page.close()
        browser.close()
    srv.shutdown()
    return 2 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
