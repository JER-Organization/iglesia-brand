#!/usr/bin/env python3
"""Gráficas de TRANSMISIÓN en vivo (/jer-directo): claquetas, tema, cita, redes, oración, mosca, inicio, pausa,
ofrenda, fin y miniatura de YouTube, con la línea gráfica de la campaña.

    tools/directo.sh build  <kit> [--maqueta]            kit.json + datos → directo/kits/<kit>/build/ (datos.js, tokens.css)
    tools/directo.sh render <kit> [--maqueta] [--piezas a,b] [--video] [--fondo foto.jpg] [--nota "…"]
                                                        PNG (alfa) de cada pieza + hoja de revisión + QA;
                                                        --video: .mov (QuickTime Animation, alfa: Premiere/vMix),
                                                        .webm (VP9 alfa: OBS) y .mp4 en loop de las de pantalla completa
    tools/directo.sh urls   <kit>                        las URL para OBS (fuente de navegador, archivo local)

--maqueta: acepta [EJEMPLO], [POR CONFIRMAR] y personas de ejemplo (se ven con recuadro punteado) y escribe en
directo/kits/<kit>/maqueta/ (no es versión, no va a Drive). Sin --maqueta: una pieza con datos sin confirmar
queda FUERA del kit (se avisa) y el resto sale como versión nueva directo/kits/<kit>/vN/ (manifest.json →
vigente = N). Nada se borra: rehacer = vN+1. A Drive (JER/Directo/<kit>/) va solo la vigente (tools/drive.sh).
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import ROOT, asset_path, build_tokens_css, load_tokens, serve  # noqa: E402

DIR = ROOT / "directo"
W, H = 1920, 1080
FPS = 30
FALTA = re.compile(r"\[(POR CONFIRMAR|EJEMPLO)", re.IGNORECASE)
OVERLAY = {"claqueta", "tema", "cita", "redes", "oracion", "mosca"}
# qué datos de la iglesia usa cada pieza (para saber si le falta algo por confirmar)
USA = {"redes": ["redes"], "oracion": ["whatsapp"], "ofrenda": ["ofrenda"], "fin": ["redes", "culto"], "inicio": ["lema"]}


def kit_dir(kit: str) -> Path:
    d = DIR / "kits" / kit
    if not (d / "kit.json").exists():
        sys.exit(f"[directo] no existe directo/kits/{kit}/kit.json")
    return d


def rel(ref: str) -> str:
    """asset:… → ruta relativa a directo/ (funciona en file:// y en OBS)."""
    f, _ = asset_path(ref)
    return "../" + str(f.relative_to(ROOT))


def qr_uri(url: str | None) -> str | None:
    if not url:
        return None
    import segno
    return segno.make(url, error="m").svg_data_uri(dark="#121417", light="#ffffff", border=1, scale=10)


def piezas(k: dict, personas: dict) -> list[dict]:
    out = []
    for p in k["piezas"]:
        if p["pieza"] == "claqueta" and p.get("persona") == "*":
            for slug, per in personas.items():
                if per.get("activo", True):
                    out.append({**p, "id": f"claqueta-{slug}", "texto": {**p.get("texto", {}), "persona": slug}})
        elif p["pieza"] == "claqueta" and p.get("persona"):
            out.append({**p, "texto": {**p.get("texto", {}), "persona": p["persona"]}})
        else:
            out.append({**p, "texto": p.get("texto", {})})
    return out


def faltantes(p: dict, personas: dict, iglesia: dict) -> list[str]:
    """Lo que impide que una pieza salga en el kit final."""
    t = p.get("texto", {})
    mal = []
    if FALTA.search(json.dumps(t, ensure_ascii=False)):
        mal.append("texto con [EJEMPLO] o [POR CONFIRMAR]")
    for k in ("persona", "predicador"):
        per = personas.get(t.get(k) or "")
        if t.get(k) and not per:
            mal.append(f"no existe la persona «{t[k]}» en directo/datos/personas.json")
        elif per and per.get("ejemplo"):
            mal.append(f"«{t[k]}» es una persona de ejemplo")
    for campo in USA.get(p["pieza"], []):
        if FALTA.search(json.dumps(iglesia.get(campo), ensure_ascii=False)):
            mal.append(f"iglesia.json → {campo} sin confirmar")
    return mal


def build(kit: str, maqueta: bool) -> dict:
    d = kit_dir(kit)
    k = json.loads((d / "kit.json").read_text())
    personas = {x["slug"]: x for x in json.loads((DIR / "datos/personas.json").read_text())["personas"]}
    iglesia = json.loads((DIR / "datos/iglesia.json").read_text())
    tok = ROOT / k.get("tokens", "brand/tokens.json")
    out = d / "build"
    out.mkdir(exist_ok=True)
    build_tokens_css(tok, out / "tokens.css")
    css = (out / "tokens.css").read_text().replace('url("/brand/', 'url("../../../../brand/')
    svg = (ROOT / "brand/logo/jer.svg").read_text()      # el logo incrustado: en file:// una máscara a otro archivo no carga
    css += f':root {{ --logo-jer: url("data:image/svg+xml;base64,{base64.b64encode(svg.encode()).decode()}"); }}\n'
    (out / "tokens.css").write_text(css)

    lista, fuera = [], []
    for p in piezas(k, personas):
        mal = faltantes(p, personas, iglesia)
        if mal and not maqueta:
            fuera.append((p["id"], mal))
            continue
        lista.append(p)
    ig = json.loads(json.dumps(iglesia))
    ig["whatsapp"]["qr"] = qr_uri(ig["whatsapp"].get("qr_url"))
    ig["ofrenda"]["qr"] = qr_uri(ig["ofrenda"].get("qr_url"))
    full = dict(k.get("full", {}))
    full["objetos"] = [{**o, "src": rel(o["src"])} for o in full.get("objetos", [])]
    datos = {
        "kit": kit, "estilo": k.get("estilo", "jer"), "campana": load_tokens(tok).get("campana", "jer"),
        "maqueta": maqueta, "build": dt.datetime.now().strftime("%Y%m%d%H%M%S"),
        "textura": rel(k["textura"]) if k.get("textura") else None,
        "adorno": {**k["adorno"], "src": rel(k["adorno"]["src"])} if k.get("adorno") else None,
        "full": full, "iglesia": ig, "personas": personas, "piezas": lista,
    }
    (out / "datos.js").write_text("/* GENERADO por tools/directo.py build — no editar */\nwindow.__DIRECTO = "
                                  + json.dumps(datos, ensure_ascii=False, indent=1) + ";\n")
    print(f"[directo] {kit}: {len(lista)} piezas → directo/kits/{kit}/build/" + (" (MAQUETA)" if maqueta else ""))
    for pid, mal in fuera:
        print(f"        ⚠ {pid}: fuera del kit — {'; '.join(mal)}")
    return datos


def abrir(page, url: str) -> dict:
    page.goto(url)
    page.wait_for_function("document.documentElement.dataset.listo === '1' || !!document.documentElement.dataset.error", timeout=30000)
    err = page.evaluate("document.documentElement.dataset.error || ''")
    if err:
        sys.exit(f"[directo] {url}: {err}")
    return page.evaluate("({tipo: __grafica.tipo, entra: __grafica.entra, sale: __grafica.sale, dur: __grafica.dur, ciclo: __grafica.ciclo})")


def seek(page, t: float) -> None:
    page.evaluate("t => { __grafica.seek(t); }", t)       # nunca devolver la línea de tiempo (Playwright se cuelga)


def encode(frames: Path, dst: Path, alfa: bool, fps: int = FPS) -> None:
    src = ["ffmpeg", "-v", "error", "-y", "-framerate", str(fps), "-i", str(frames / "%05d.png")]
    if alfa:
        subprocess.run(src + ["-c:v", "qtrle", "-pix_fmt", "argb", str(dst.with_suffix(".mov"))], check=True)
        subprocess.run(src + ["-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "28", "-row-mt", "1",
                              "-auto-alt-ref", "0", str(dst.with_suffix(".webm"))], check=True)
    else:
        subprocess.run(src + ["-c:v", "libx264", "-preset", "slow", "-crf", "16", "-tune", "grain", "-pix_fmt", "yuv420p",
                              "-movflags", "+faststart", str(dst.with_suffix(".mp4"))], check=True)


def render(kit: str, maqueta: bool, solo: list[str] | None, video: bool, fondo: Path | None, nota: str) -> int:
    from PIL import Image, ImageDraw
    from playwright.sync_api import sync_playwright

    datos = build(kit, maqueta)
    d = kit_dir(kit)
    man_p = d / "manifest.json"
    man = json.loads(man_p.read_text()) if man_p.exists() else {"kit": kit, "vigente": None, "versiones": []}
    if maqueta:
        outd = d / "maqueta"
        shutil.rmtree(outd, ignore_errors=True)
    else:
        n = max((v["v"] for v in man["versiones"]), default=0) + 1
        outd = d / f"v{n}"
    outd.mkdir(parents=True)
    srv, port = serve()
    hoja, problemas, archivos = [], 0, {}
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        for p in datos["piezas"]:
            if solo and p["id"] not in solo:
                continue
            mini = p["pieza"] == "miniatura"
            vw, vh = (1280, 720) if mini else (W, H)
            page = br.new_page(viewport={"width": vw, "height": vh})
            url = f"http://127.0.0.1:{port}/directo/grafica.html?kit={kit}&p={p['id']}&export=1"
            info = abrir(page, url)
            alfa = info["tipo"] in ("overlay", "mosca")
            seek(page, info["entra"] + (0.6 if alfa else 0))
            qa = page.evaluate("__grafica.qa()")
            png = outd / (f"{p['id']}.png" if not mini else "miniatura_1280x720.png")
            page.screenshot(path=str(png), omit_background=alfa)
            if mini:                                     # YouTube: JPG < 2 MB
                jpg = png.with_suffix(".jpg")
                Image.open(png).convert("RGB").save(jpg, quality=92)
                png.unlink()
                png = jpg
            archivos[png.name] = str(png.relative_to(ROOT))
            avisos = [f"{q['slot']}: {', '.join(q['problemas'])}" for q in qa if q["problemas"]]
            problemas += len(avisos)
            print(f"[{'OK' if not avisos else 'REVISAR'}] {p['id']:<26} {info['tipo']:<8} entra {info['entra']:.1f}s · "
                  + " ".join(f"{q['slot']}={q['u']}u" for q in qa))
            for a in avisos:
                print(f"        ⚠ {a}")
            if video and p["pieza"] not in ("mosca", "miniatura"):
                with tempfile.TemporaryDirectory() as tmp:
                    t0, dur = (0.0, info["dur"]) if alfa else (info["entra"], info["ciclo"])
                    for i in range(round(dur * FPS)):
                        seek(page, t0 + i / FPS)
                        page.screenshot(path=f"{tmp}/{i:05d}.png", omit_background=alfa)
                    encode(Path(tmp), outd / p["id"], alfa)
                for ext in ((".mov", ".webm") if alfa else (".mp4",)):
                    f = (outd / p["id"]).with_suffix(ext)
                    archivos[f.name] = str(f.relative_to(ROOT))
                print(f"        video: {', '.join(e for e in ((p['id'] + '.mov', p['id'] + '.webm') if alfa else (p['id'] + '.mp4',)))}")
            hoja.append((p["id"], png, alfa))
            page.close()
        br.close()
    srv.shutdown()

    # hoja de revisión: cada overlay SOBRE una toma de cámara (si no hay, un gris medio), 3 columnas
    cam = Image.open(fondo).convert("RGB").resize((W, H)) if fondo and fondo.exists() else Image.new("RGB", (W, H), (70, 70, 74))
    tw, th, cols = 640, 360, 3
    filas = (len(hoja) + cols - 1) // cols
    lam = Image.new("RGB", (cols * (tw + 10) + 10, filas * (th + 34) + 10), (16, 16, 16))
    dr = ImageDraw.Draw(lam)
    for i, (pid, png, alfa) in enumerate(hoja):
        im = Image.open(png).convert("RGBA")
        if alfa:
            base = cam.copy().convert("RGBA")
            base.alpha_composite(im.resize((W, H)))
            im = base
        x, y = 10 + (i % cols) * (tw + 10), 10 + (i // cols) * (th + 34)
        lam.paste(im.convert("RGB").resize((tw, th)), (x, y))
        dr.text((x, y + th + 8), pid, fill=(225, 225, 225))
    lam.save(outd / "hoja.jpg", quality=88)
    print(f"[directo] hoja: {(outd / 'hoja.jpg').relative_to(ROOT)}")

    if not maqueta:
        man["versiones"].append({"v": n, "fecha": dt.date.today().isoformat(), "nota": nota or "", "archivos": archivos, "drive": {}})
        man["vigente"] = n
        man_p.write_text(json.dumps(man, ensure_ascii=False, indent=2) + "\n")
        print(f"[directo] {kit} v{n} vigente · {len(archivos)} archivos → subir con tools/drive.sh pendientes (JER/Directo/{kit})")
    return 1 if problemas else 0


def urls(kit: str) -> int:
    datos = build(kit, maqueta=False)
    g = (DIR / "grafica.html").resolve()
    print(f"# OBS → Fuente → Navegador → «Archivo local»: {g}\n#   ancho 1920 · alto 1080 · «Actualizar el navegador cuando la escena se active»")
    print("# En «URL» (desmarcando «Archivo local») va la ruta con parámetros:")
    for p in datos["piezas"]:
        print(f"file://{g}?kit={kit}&p={p['id']}")
    print(f"# Pieza al vuelo (un invitado que no está en personas.json):\nfile://{g}?kit={kit}&pieza=claqueta&nombre=Nombre%20Apellido&cargo=Invitado")
    print("# &salida=8 → la claqueta sale sola a los 8 s")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build"); b.add_argument("kit"); b.add_argument("--maqueta", action="store_true")
    r = sub.add_parser("render"); r.add_argument("kit"); r.add_argument("--maqueta", action="store_true")
    r.add_argument("--piezas"); r.add_argument("--video", action="store_true"); r.add_argument("--fondo", type=Path)
    r.add_argument("--nota", default="")
    u = sub.add_parser("urls"); u.add_argument("kit")
    a = ap.parse_args()
    if a.cmd == "build":
        build(a.kit, a.maqueta)
        return 0
    if a.cmd == "render":
        return render(a.kit, a.maqueta, a.piezas.split(",") if a.piezas else None, a.video, a.fondo, a.nota)
    return urls(a.kit)


if __name__ == "__main__":
    sys.exit(main())
