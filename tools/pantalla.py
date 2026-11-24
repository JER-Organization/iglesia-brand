#!/usr/bin/env python3
"""Pantalla del culto: arma, revisa y exporta las escenas vivas de un culto.

    tools/pantalla.sh build  <culto>                       deck.json → build/deck.js + build/tokens.css
    tools/pantalla.sh serve  [--port 8000]                 sirve el repo para abrir el deck y el control
    tools/pantalla.sh snap   <culto> [--slides a,b] [--at 1,fin,ciclo:0.5] [--debug]
                                                           capturas + hoja de contacto + QA de sala oscura
    tools/pantalla.sh video  <culto> <slide> [--modo ciclo|completo] [--res 3840x2160] [--fps 30]
                                                           MP4 (loop perfecto en modo ciclo)

<culto> es la carpeta cultos/<AAAA-MM-DD-slug>/ con su deck.json. Todo lo generado va a
cultos/<culto>/build/ (y revision/, videos/), que no se versionan.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import ROOT, asset_path, build_tokens_css, load_tokens, resolve_assets, serve  # noqa: E402

BASE_W, BASE_H = 1920, 1080
# Reglas de sala oscura (BRAND.md §Pantalla). Luminancia relativa 0–1.
LUM_MEDIA_MAX = 0.30      # la pantalla no debe iluminar el salón
CLARO_FRAC_MAX = 0.12     # fracción de píxeles casi blancos
LECTURA_MIN_U = 5.0       # texto de lectura ≥ 1/20 del alto
ETIQUETA_MIN_U = 3.0
MOV_DEFECTO = {"cuelga": "cuelga", "base": "base", "flota": "flota", "plano": "ninguno"}


def culto_dir(culto: str) -> Path:
    d = ROOT / "cultos" / culto
    if not (d / "deck.json").exists():
        sys.exit(f"[pantalla] no existe cultos/{culto}/deck.json")
    return d


def relativo(x):
    """Rutas del servidor («/assets/…») → relativas a pantalla/escenas/ (funciona en file://)."""
    if isinstance(x, dict):
        return {k: relativo(v) for k, v in x.items()}
    if isinstance(x, list):
        return [relativo(v) for v in x]
    if isinstance(x, str) and x.startswith("/assets/"):
        return "../.." + x
    return x


def build(culto: str) -> dict:
    d = culto_dir(culto)
    deck = json.loads((d / "deck.json").read_text())
    tok = ROOT / deck.get("tokens", "brand/tokens.json")
    out = d / "build"
    out.mkdir(exist_ok=True)
    build_tokens_css(tok, out / "tokens.css")
    css = (out / "tokens.css").read_text().replace('url("/brand/', 'url("../../../brand/')
    (out / "tokens.css").write_text(css)

    escenas = {p.stem for p in (ROOT / "pantalla/escenas").glob("*.html")}
    for s in deck["slides"]:
        if s["escena"] not in escenas:
            sys.exit(f"[pantalla] la diapositiva «{s['id']}» pide la escena «{s['escena']}», que no existe en pantalla/escenas/")
        for o in s.get("objetos", []):           # el movimiento sale de la física del objeto (ficha.anclaje)
            if "mov" not in o and str(o.get("src", "")).startswith("asset:"):
                _, ficha = asset_path(o["src"])
                o["mov"] = MOV_DEFECTO.get(ficha.get("anclaje"), "ninguno")
    res = relativo(resolve_assets(deck, d))
    res["campana"] = load_tokens(tok).get("campana", "jer")
    res["build"] = dt.datetime.now().strftime("%Y%m%d%H%M%S")
    (out / "deck.js").write_text("/* GENERADO por tools/pantalla.py build — no editar */\nwindow.__DECK = "
                                 + json.dumps(res, ensure_ascii=False, indent=1) + ";\n")
    print(f"[pantalla] {culto}: {len(res['slides'])} diapositivas → cultos/{culto}/build/")
    return res


def escena_url(port: int, culto: str, s: dict, extra: str = "") -> str:
    return f"http://127.0.0.1:{port}/pantalla/escenas/{s['escena']}.html?culto={culto}&s={s['id']}{extra}"


def abrir(page, url: str) -> dict:
    page.goto(url)
    page.wait_for_function("document.documentElement.dataset.listo === '1' || !!document.documentElement.dataset.error", timeout=30000)
    err = page.evaluate("document.documentElement.dataset.error || ''")
    if err:
        sys.exit(f"[pantalla] la escena falló: {err}")
    return page.evaluate("({entrada: __escena.entrada, ciclo: __escena.ciclo})")


def tiempo(spec: str, info: dict) -> float:
    if spec == "fin":
        return info["entrada"]
    if spec.startswith("ciclo:"):
        return info["entrada"] + float(spec[6:]) * info["ciclo"]
    return float(spec)


QA_JS = """(u) => {
  const canvas = document.querySelector('.canvas').getBoundingClientRect();
  const safe = document.querySelector('.safe').getBoundingClientRect();
  const out = [];
  for (const el of document.querySelectorAll('[data-slot]')) {
    if (getComputedStyle(el).display === 'none' || !el.textContent.trim()) continue;
    const r = el.getBoundingClientRect(), fs = parseFloat(getComputedStyle(el).fontSize);
    const lectura = el.classList.contains('lectura');
    const p = [];
    if (fs / u < (lectura ? %s : %s)) p.push(`texto chico: ${(fs/u).toFixed(1)}u`);
    if (r.left < safe.left - 1 || r.right > safe.right + 1 || r.top < safe.top - 1 || r.bottom > safe.bottom + 1) p.push('fuera de la zona segura');
    if (el.scrollWidth > el.clientWidth + 2) p.push('DESBORDA');
    out.push({slot: el.dataset.slot, u: +(fs/u).toFixed(1), problemas: p});
  }
  return out;
}""" % (LECTURA_MIN_U, ETIQUETA_MIN_U)


def luminancia(png: Path) -> tuple[float, float]:
    from PIL import Image
    im = Image.open(png).convert("RGB").resize((480, 270))
    px = list(im.getdata())
    lum = [(0.2126 * r + 0.7152 * g + 0.0722 * b) / 255 for r, g, b in px]
    return sum(lum) / len(lum), sum(1 for v in lum if v > 0.85) / len(lum)


def snap(culto: str, slides: list[str] | None, ats: list[str], debug: bool) -> int:
    from PIL import Image, ImageDraw
    from playwright.sync_api import sync_playwright

    deck = build(culto)
    rev = culto_dir(culto) / "revision"
    rev.mkdir(exist_ok=True)
    srv, port = serve()
    problemas, filas = 0, []
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        page = br.new_page(viewport={"width": BASE_W, "height": BASE_H})
        for s in deck["slides"]:
            if slides and s["id"] not in slides:
                continue
            info = abrir(page, escena_url(port, culto, s, "&export=1" + ("&debug=1" if debug else "")))
            fila = []
            for a in ats:
                t = tiempo(a, info)
                page.evaluate(f"__escena.tl.seek({t}, false)")
                png = rev / f"{s['id']}_{a.replace(':', '-')}.png"
                page.screenshot(path=str(png))
                fila.append((a, t, png))
            # QA al final de la entrada (todo el texto ya está en su lugar)
            page.evaluate(f"__escena.tl.seek({info['entrada']}, false)")
            qa = page.evaluate(QA_JS, BASE_H / 100)
            fin_png = rev / f"{s['id']}_qa.png"
            page.screenshot(path=str(fin_png))
            media, claro = luminancia(fin_png)
            # costura del loop: el último cuadro del ciclo tiene que ser igual al primero
            page.evaluate(f"__escena.tl.seek({info['entrada'] + info['ciclo']}, false)")
            fin2 = rev / f"{s['id']}_qa2.png"
            page.screenshot(path=str(fin2))
            from PIL import ImageChops
            diff = ImageChops.difference(Image.open(fin_png).convert("L"), Image.open(fin2).convert("L"))
            costura = sum(diff.getdata()) / (BASE_W * BASE_H * 255)
            fin2.unlink()
            avisos = [f"{q['slot']}: {', '.join(q['problemas'])}" for q in qa if q["problemas"]]
            if media > LUM_MEDIA_MAX:
                avisos.append(f"muy claro para sala oscura: luminancia media {media:.2f} (máx {LUM_MEDIA_MAX})")
            if claro > CLARO_FRAC_MAX:
                avisos.append(f"{claro:.0%} de la imagen casi blanca (máx {CLARO_FRAC_MAX:.0%})")
            if costura > 0.004:
                avisos.append(f"el loop salta: diferencia {costura:.4f} entre el inicio y el final del ciclo")
            problemas += len(avisos)
            estado = "OK" if not avisos else "REVISAR"
            print(f"[{estado}] {s['id']:<14} entrada {info['entrada']:.1f}s · ciclo {info['ciclo']:.0f}s · "
                  f"luz {media:.2f} · textos " + " ".join(f"{q['slot']}={q['u']}u" for q in qa))
            for a in avisos:
                print(f"        ⚠ {a}")
            filas.append((s["id"], fila))
        br.close()
    srv.shutdown()
    # hoja de contacto: una fila por diapositiva, una columna por tiempo
    tw, th = 480, 270
    cols = max(len(f) for _, f in filas)
    hoja = Image.new("RGB", (cols * (tw + 8) + 8, len(filas) * (th + 34) + 8), (18, 18, 18))
    dr = ImageDraw.Draw(hoja)
    for r, (sid, fila) in enumerate(filas):
        for c, (a, t, png) in enumerate(fila):
            x, y = 8 + c * (tw + 8), 8 + r * (th + 34)
            hoja.paste(Image.open(png).convert("RGB").resize((tw, th)), (x, y))
            dr.text((x, y + th + 6), f"{sid} · {a} ({t:.1f}s)", fill=(220, 220, 220))
    hoja.save(rev / "hoja.jpg", quality=88)
    print(f"[pantalla] hoja: cultos/{culto}/revision/hoja.jpg")
    return 1 if problemas else 0


def video(culto: str, sid: str, modo: str, res: str, fps: int) -> int:
    from playwright.sync_api import sync_playwright

    deck = build(culto)
    s = next((x for x in deck["slides"] if x["id"] == sid), None)
    if not s:
        sys.exit(f"[pantalla] no hay diapositiva «{sid}»")
    w, h = (int(v) for v in res.lower().split("x"))
    escala = w / BASE_W
    if abs(h / BASE_H - escala) > 1e-6:
        sys.exit("[pantalla] por ahora solo 16:9 (1920×1080 × N). Otra proporción → ajustar las escenas primero.")
    outd = culto_dir(culto) / "videos"
    outd.mkdir(exist_ok=True)
    mp4 = outd / f"{sid}-{modo}-{w}x{h}.mp4"
    srv, port = serve()
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        page = br.new_page(viewport={"width": BASE_W, "height": BASE_H}, device_scale_factor=escala)
        info = abrir(page, escena_url(port, culto, s, "&export=1"))
        t0 = info["entrada"] if modo == "ciclo" else 0.0
        dur = info["ciclo"] if modo == "ciclo" else info["entrada"] + info["ciclo"]
        n = round(dur * fps)
        ff = subprocess.Popen(
            ["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(fps), "-i", "-",
             "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-tune", "grain", "-pix_fmt", "yuv420p",
             "-movflags", "+faststart", str(mp4)], stdin=subprocess.PIPE)
        for i in range(n):              # el cuadro n (= t0 + dur) es igual al 0: no se incluye → loop perfecto
            page.evaluate(f"__escena.tl.seek({t0 + i / fps}, false)")
            ff.stdin.write(page.screenshot(type="png"))
            if i % (fps * 5) == 0:
                print(f"  {i}/{n} cuadros", flush=True)
        ff.stdin.close()
        ff.wait()
        br.close()
    srv.shutdown()
    print(f"[pantalla] {mp4.relative_to(ROOT)} · {dur:.1f}s · {w}×{h} · {fps} fps")
    return ff.returncode


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build"); b.add_argument("culto")
    sv = sub.add_parser("serve"); sv.add_argument("--port", type=int, default=8000)
    sn = sub.add_parser("snap"); sn.add_argument("culto"); sn.add_argument("--slides")
    sn.add_argument("--at", default="0.8,1.8,fin,ciclo:0.5"); sn.add_argument("--debug", action="store_true")
    v = sub.add_parser("video"); v.add_argument("culto"); v.add_argument("slide")
    v.add_argument("--modo", choices=["ciclo", "completo"], default="ciclo")
    v.add_argument("--res", default="1920x1080"); v.add_argument("--fps", type=int, default=30)
    a = ap.parse_args()
    if a.cmd == "build":
        build(a.culto)
        return 0
    if a.cmd == "serve":
        import functools
        import http.server
        h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
        print(f"[pantalla] http://127.0.0.1:{a.port}/pantalla/control.html?culto=<culto>")
        http.server.ThreadingHTTPServer(("127.0.0.1", a.port), h).serve_forever()
    if a.cmd == "snap":
        return snap(a.culto, a.slides.split(",") if a.slides else None, a.at.split(","), a.debug)
    if a.cmd == "video":
        return video(a.culto, a.slide, a.modo, a.res, a.fps)
    return 0


if __name__ == "__main__":
    sys.exit(main())
