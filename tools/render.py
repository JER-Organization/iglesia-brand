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
import os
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


def load_tokens(path: Path) -> dict:
    """Lee tokens con herencia: `"$extends": "<ruta relativa>"` mezcla (en profundidad) sobre el padre.

    Así una campaña (series/navidad-2026/tokens.json) solo declara lo que cambia de la marca madre.
    """
    t = json.loads(path.read_text())
    parent = t.pop("$extends", None)
    if not parent:
        return t
    base = load_tokens((path.parent / parent).resolve())

    def merge(a: dict, b: dict) -> dict:
        out = dict(a)
        for k, v in b.items():
            out[k] = merge(a[k], v) if isinstance(v, dict) and isinstance(a.get(k), dict) else v
        return out
    return merge(base, t)


def build_tokens_css(tokens: Path, out: Path) -> None:
    """tokens.json → CSS.

    - `color`: la paleta, por nombre (`--c-bordo`).
    - `rol`: qué color cumple cada función (`--c-fondo: var(--c-bordo)`). Las plantillas usan SOLO
      roles, por eso la misma plantilla sirve todo el año y en cada campaña.
    - `font`: una fuente puede declarar `files` (normal + italic) y `stretch`.
    - `campana`: nombre de la capa activa → `body[data-campana]` (lo pone runtime.js).
    """
    t = load_tokens(tokens)
    lines, seen = [], set()
    for f in t["font"].values():
        files = f.get("files") or {"normal": f["file"]}
        for style, file in files.items():
            if (f["family"], file) in seen:
                continue
            seen.add((f["family"], file))
            stretch = f"font-stretch: {f['stretch']}; " if f.get("stretch") else ""
            lines.append(
                f'@font-face {{ font-family: "{f["family"]}"; src: url("/brand/{file}"); '
                f'font-weight: {f["weight"]}; font-style: {style}; {stretch}font-display: block; }}'
            )
    v = [f"--c-{k}: {val};" for k, val in t["color"].items()]
    for role, ref in t.get("rol", {}).items():
        v.append(f"--c-{role}: {ref if ref.startswith(('#', 'rgb')) else f'var(--c-{ref})'};")
    v += [f'--f-{k}: "{f["family"]}";' for k, f in t["font"].items()]
    v += [f"--t-{k.replace('_', '-')}: {val};" for k, val in t["type"].items()]
    v += [f"--s-{k.replace('_', '-')}: {val};" for k, val in t["space"].items()]
    v += [f"--r-{k}: {val};" for k, val in t.get("radius", {}).items()]
    v.append(f'--campana: "{t.get("campana", "jer")}";')
    css = f"/* GENERADO por tools/render.py desde {tokens.name} (con herencia) — no editar */\n"
    css += "\n".join(lines) + "\n:root {\n  " + "\n  ".join(v) + "\n}\n"
    out.write_text(css)


FOTO_ARCHIVOS = {"": "foto.jpg", "recorte": "recorte.png", "original": "original.jpg"}


def foto_path(ref: str) -> tuple[Path, dict]:
    """«foto:<evento>/<slug>[@N][#recorte|#original]» → foto real tratada (/jer-foto) + su ficha.

    Sin consentimiento («consentimiento": "si") no se renderiza, salvo JER_PRUEBA=1 (no se publica).
    """
    body, _, var = ref[len("foto:"):].partition("#")
    ident, _, ver = body.partition("@")
    d = ROOT / "fotos" / ident
    meta_p = d / "meta.json"
    if not meta_p.exists():
        sys.exit(f"[render] no existe la foto «{ident}» (fotos/{ident}/meta.json)")
    meta = json.loads(meta_p.read_text())
    ficha = meta.get("ficha") or {}
    if ficha.get("consentimiento") != "si" and os.environ.get("JER_PRUEBA") != "1":
        sys.exit(f"[render] la foto «{ident}» no tiene consentimiento confirmado "
                 f"(ficha.consentimiento = {ficha.get('consentimiento')!r}); JER_PRUEBA=1 para una prueba que no se publica")
    prueba = os.environ.get("JER_PRUEBA") == "1"
    if ficha.get("origen") == "ia" and not prueba:
        sys.exit(f"[render] la foto «{ident}» es de IA: solo pruebas (JER_PRUEBA=1), nunca se publica")
    if ficha.get("menores") and ficha.get("consentimiento_por") != "representante" and not prueba:
        sys.exit(f"[render] la foto «{ident}» tiene menores sin consentimiento del representante")
    if not prueba and not set(ficha.get("uso_permitido") or []) & {"redes", "pantalla"}:
        print(f"[render] aviso: la foto «{ident}» no tiene uso_permitido redes/pantalla", file=sys.stderr)
    n = int(ver) if ver else meta.get("actual", 1)
    f = d / f"v{n}" / FOTO_ARCHIVOS.get(var, var)
    if not f.exists():
        sys.exit(f"[render] la foto «{ident}» no tiene {f.relative_to(ROOT)}")
    ficha = dict(ficha)
    ficha.setdefault("sombra", "apoyo" if var == "recorte" else "ninguna")
    return f, ficha


def asset_path(ref: str) -> tuple[Path, dict]:
    """«asset:<tema>/<slug>[@N]» → archivo de la versión N (o la actual) + su ficha.

    Objetos → vN/cutout.png · texturas (vista «textura») → vN/original.*
    «foto:…» (fotos reales de /jer-foto) se resuelve con foto_path.
    """
    if ref.startswith("foto:"):
        return foto_path(ref)
    ident, _, ver = ref[len("asset:"):].partition("@")
    d = ROOT / "assets" / ident
    meta_p = d / "meta.json"
    if not meta_p.exists():
        sys.exit(f"[render] no existe el asset «{ident}» (assets/{ident}/meta.json)")
    meta = json.loads(meta_p.read_text())
    n = int(ver) if ver else meta.get("actual", 1)
    vdir = d / f"v{n}"
    f = vdir / "cutout.png"
    if meta.get("vista") == "textura" or not f.exists():
        f = next(iter(sorted(vdir.glob("original.*[gG]"))), f)
    if not f.exists():
        sys.exit(f"[render] el asset «{ident}» no tiene la versión v{n} renderizable")
    return f, meta.get("ficha") or {}


def resolve_assets(data, base: Path):
    """Rutas del data.json → URL absolutas del servidor local (también dentro de listas/objetos).

    - «asset:<tema>/<slug>[@N]» → la versión N (o la actual) de la librería.
    - «./…», «../…», «assets/…» → relativas a la carpeta del data.json.
    - En `objetos`, si un objeto no declara `sombra`, se toma la de su ficha (la física del objeto).
    """
    if isinstance(data, dict):
        out = {k: resolve_assets(v, base) for k, v in data.items()}
        src = data.get("src")
        if isinstance(src, str) and src.startswith(("asset:", "foto:")):
            _, ficha = asset_path(src)
            out.setdefault("sombra", ficha.get("sombra", "flotante"))
            out.setdefault("asset", src)
        return out
    if isinstance(data, list):
        return [resolve_assets(v, base) for v in data]
    if isinstance(data, str) and data.startswith(("asset:", "foto:")):
        f, _ = asset_path(data)
        return "/" + str(f.relative_to(ROOT))
    if isinstance(data, str) and data.startswith(("./", "../", "assets/")):
        p = (base / data).resolve()
        if not p.exists():
            sys.exit(f"[render] no existe el asset: {p}")
        return "/" + str(p.relative_to(ROOT))
    return data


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
    ap.add_argument("--report", type=Path, help="escribe el QA por formato en JSON (lo usa tools/arte.py)")
    ap.add_argument("--tokens", type=Path, default=ROOT / "brand/tokens.json",
                    help="tokens alternativos (direcciones visuales, campañas en series/)")
    a = ap.parse_args()

    tpl = (a.template if a.template.is_absolute() else Path.cwd() / a.template).resolve()
    data_file = a.data.resolve()
    out = (a.out or data_file.parent / "out").resolve()
    out.mkdir(parents=True, exist_ok=True)
    data = resolve_assets(json.loads(data_file.read_text()), data_file.parent)
    fmts = [f.strip() for f in a.formats.split(",")]
    if bad := [f for f in fmts if f not in FORMATS]:
        sys.exit(f"[render] formato desconocido: {bad}. Válidos: {list(FORMATS)}")

    # Con --tokens distinto al de marca, el CSS va junto a ese tokens.json y la plantilla lo
    # recibe por ?tokens=; sin él, lib/tokens.css como siempre.
    tok = a.tokens.resolve()
    if tok == (ROOT / "brand/tokens.json").resolve():
        build_tokens_css(tok, ROOT / "lib/tokens.css")
        tok_q = ""
    else:
        css_out = tok.with_suffix(".css")
        build_tokens_css(tok, css_out)
        tok_q = "/" + str(css_out.relative_to(ROOT))
    srv, port = serve()
    url = f"http://127.0.0.1:{port}/{(tpl / 'template.html').relative_to(ROOT)}"
    failed = False
    report: dict = {}
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for f in fmts:
            w, h = FORMATS[f]
            page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=a.scale)
            page.add_init_script(
                f"window.__DATA = {json.dumps(data)}; window.__FORMAT = {json.dumps(f)};"
            )
            qs = "&".join(x for x in ("debug=1" if a.debug else "", f"tokens={tok_q}" if tok_q else "") if x)
            errors: list[str] = []
            page.on("pageerror", lambda e: errors.append(f"JS: {e}"))
            page.on("console", lambda m: errors.append(f"console.{m.type}: {m.text}") if m.type == "error" else None)
            page.on("requestfailed", lambda r: errors.append(f"404/red: {r.url}"))
            page.goto(url + ("?" + qs if qs else ""))
            try:
                page.wait_for_selector("body[data-ready='1']", state="attached", timeout=20000)
            except Exception:
                sys.exit(f"[render] {f}: la plantilla no terminó de cargar.\n  " + "\n  ".join(errors or ["(sin errores capturados)"]))
            for e in errors:
                print(f"[render] {f}: {e}")
            rep = page.evaluate("window.__REPORT")
            png = out / f"{f}_{w}x{h}.png"
            page.screenshot(path=str(png), clip={"x": 0, "y": 0, "width": w, "height": h})
            status = "OK"
            if rep["overflow"]:
                status, failed = f"DESBORDA {rep['overflow']}", True
            elif rep["tooSmall"]:
                status = f"AVISO texto al mínimo {rep['tooSmall']}"
            shown = png.relative_to(ROOT) if png.is_relative_to(ROOT) else png
            print(f"[render] {f:7s} {w}x{h} → {shown}  {status}")
            report[f] = {"png": str(shown), "size": [w, h], "status": status, "overflow": rep["overflow"],
                         "tooSmall": rep["tooSmall"], "errors": errors, "textos": rep.get("textos", []),
                         "objetos": rep.get("objetos", []), "tapado": rep.get("tapado", []),
                         "zonaSegura": rep.get("zonaSegura", [])}
            for t in rep.get("tapado", []):
                print(f"[render] {f}: «{t['slot']}» tapado {t['pct']}% por {t['objeto']}")
            page.close()
        browser.close()
    srv.shutdown()
    if a.report:
        a.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    return 2 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
