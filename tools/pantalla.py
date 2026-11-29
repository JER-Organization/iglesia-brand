#!/usr/bin/env python3
"""Pantalla del culto: arma, revisa y exporta las escenas vivas de un culto.

    tools/pantalla.sh plan   <campaña> --culto AAAA-MM-DD  deck.json del domingo desde el plan (filas con canal «pantalla»)
    tools/pantalla.sh build  <culto>                       deck.json → build/deck.js + build/tokens.css
    tools/pantalla.sh serve  [--port 8000]                 sirve el repo para abrir el deck y el control
    tools/pantalla.sh snap   <culto> [--slides a,b] [--at 1,fin,ciclo:0.5] [--debug]
                                                           capturas + hoja de contacto + QA de sala oscura
    tools/pantalla.sh video  <culto> <slide> [--modo ciclo|completo] [--res 3840x2160] [--fps 30]
                                                           MP4 (loop perfecto en modo ciclo)

<culto> es la carpeta cultos/<AAAA-MM-DD-slug>/ con su deck.json. Todo lo generado va a
cultos/<culto>/build/ (y revision/, videos/), que no se versionan.

Integración con los artes: una diapositiva con "desde_arte": "<campaña>/<id>" hereda texto, fondo y
objetos del data.json VIGENTE de ese arte (/jer-arte). Lo que la diapositiva declara manda. Un fondo
claro (ficha.tono_fondo sin «oscuro») se cambia por uno oscuro: es una sala oscura (BRAND §12).
"""
from __future__ import annotations

import argparse
import base64
import csv
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import (
    ROOT,
    asset_path,
    build_tokens_css,
    load_tokens,
    resolve_assets,
    serve,
)

BASE_W, BASE_H = 1920, 1080
# Reglas de sala oscura (BRAND.md §Pantalla). Luminancia relativa 0–1.
LUM_MEDIA_MAX = 0.30      # la pantalla no debe iluminar el salón
CLARO_FRAC_MAX = 0.12     # fracción de píxeles casi blancos
LECTURA_MIN_U = 5.0       # texto de lectura ≥ 1/20 del alto
ETIQUETA_MIN_U = 3.0
MOV_DEFECTO = {"cuelga": "cuelga", "base": "base", "flota": "flota", "plano": "ninguno"}
FONDO_OSCURO = "asset:texturas/terciopelo-bordo"
# pieza del plan (vocabulario de /jer-plan) → escena, cuando el brief no dice otra (sección «Pantalla en vivo»).
# Las demás piezas (anuncio, invitacion, recordatorio, meta, historia, agradecimiento, cierre, cuenta-regresiva…)
# van a la escena «anuncio». Las escenas versiculo y bienvenida no salen de una pieza: se ponen a mano en el deck.
ESCENA_POR_PIEZA = {"lanzamiento": "titulo", "predica": "titulo"}
ESCENA_DEFECTO = "anuncio"
POR_CONFIRMAR = re.compile(r"\[POR CONFIRMAR", re.IGNORECASE)
# Versículos en la pantalla grande (BRAND §12): hasta 24 palabras por pantalla. Un pasaje más largo se parte
# en fragmentos que el operador avanza con el clicker; la referencia lleva «1/3».
VERSICULO_MAX = 24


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
    if isinstance(x, str) and x.startswith(("/assets/", "/fotos/")):
        return "../.." + x
    return x


# ---------- integración con /jer-arte y /jer-plan ----------

def arte_vigente(ref: str) -> tuple[dict, int]:
    """«<campaña>/<id>» → (data.json de la versión vigente, N). Sin manifest: el data.json de trabajo."""
    d = ROOT / "artes" / ref
    man = d / "manifest.json"
    if man.exists():
        n = json.loads(man.read_text()).get("vigente")
        f = d / f"v{n}" / "data.json"
        if n and f.exists():
            return json.loads(f.read_text()), n
    if (d / "data.json").exists():
        return json.loads((d / "data.json").read_text()), 0
    sys.exit(f"[pantalla] desde_arte: no existe el arte artes/{ref}/ (¿falta /jer-arte?)")


def texto_desde_arte(a: dict, escena: str) -> dict:
    """Slots de la plantilla de artes (titulo, titulo2, script, subtitulo, fecha, lugar…) → slots de la escena."""
    tit = [t for t in (a.get("titulo"), a.get("titulo2")) if t]
    dato = " · ".join(t for t in (a.get("fecha"), a.get("lugar")) if t)
    if escena == "titulo":
        return {"etiqueta": a.get("etiqueta"), "titulo": tit, "script": a.get("script"), "fecha": dato}
    if escena == "bienvenida":
        return {"titulo": " ".join(tit), "script": a.get("script"), "pie": a.get("subtitulo")}
    if escena == "versiculo":
        return {"cita": a.get("subtitulo") or " ".join(tit), "ref": dato}
    if escena == "reposo":
        return {"lema": a.get("script") or " ".join(tit)}
    return {"etiqueta": a.get("etiqueta") or a.get("script"), "titulo": " ".join(tit),
            "subtitulo": a.get("subtitulo"), "fecha": dato}


def es_oscuro(fondo: str | None) -> bool:
    if not fondo or not str(fondo).startswith("asset:"):
        return True                                   # fotos y colores: los decide quien arma el deck
    _, ficha = asset_path(fondo)
    return "oscuro" in (ficha.get("tono_fondo") or [])


def aplicar_desde_arte(s: dict) -> dict:
    ref = s["desde_arte"]
    a, n = arte_vigente(ref)
    escena = s.get("escena") or ESCENA_DEFECTO
    objetos = []
    for o in a.get("objetos_screen") or a.get("objetos") or []:
        o = dict(o)
        if "brillo" in o:                             # en artes: resplandor → en pantalla: luz que titila
            o.pop("brillo")
            o.setdefault("luz", {"x": 50, "y": 45, "r": 55})
        objetos.append(o)
    fondo = a.get("fondo_screen") or a.get("fondo")
    avisos = []
    if not es_oscuro(fondo):
        avisos.append(f"fondo del arte «{fondo}» es claro → {FONDO_OSCURO} (sala oscura)")
        fondo = FONDO_OSCURO
    base = {"escena": escena, "texto": texto_desde_arte(a, escena), "fondo": fondo, "objetos": objetos,
            "particulas": 20, "notas": f"Desde el arte {ref} v{n}."}
    out = {**base, **{k: v for k, v in s.items() if k != "texto"}}
    out["texto"] = {k: v for k, v in {**base["texto"], **s.get("texto", {})}.items() if v not in (None, "", [])}
    for av in avisos:
        print(f"[pantalla] {s.get('id', ref)}: {av}")
    return out


def escena_del_brief(brief: Path) -> str | None:
    """Lee la escena de la sección «## Pantalla en vivo» del brief (/jer-brief), si existe."""
    if not brief.exists():
        return None
    m = re.search(r"^##\s*Pantalla en vivo\s*$(.*?)(?=^##\s|\Z)", brief.read_text(), re.MULTILINE | re.DOTALL | re.IGNORECASE)
    if not m:
        return None
    escenas = {p.stem for p in (ROOT / "pantalla/escenas").glob("*.html")}
    e = re.search(r"escena\W+(?:`)?([a-z-]+)", m.group(1), re.IGNORECASE)
    return e.group(1).lower() if e and e.group(1).lower() in escenas else None


def plan(campana: str | None, culto_fecha: str, slug: str | None, forzar: bool) -> int:
    """Filas con canal «pantalla» de la semana que termina en ese domingo → deck.json. Lee TODAS las campañas
    (plan/*.csv): un domingo puede juntar la campaña del mes (jer-AAAA-MM) y una de temporada. `campana` solo
    elige los tokens; si falta, los de la campaña con más filas esa semana."""
    dia = dt.date.fromisoformat(culto_fecha)
    desde = dia - dt.timedelta(days=6)
    filas = []
    for csvp in sorted((ROOT / "plan").glob("*.csv")):
        for r in csv.DictReader(csvp.open(encoding="utf-8")):
            try:
                f = dt.date.fromisoformat(r.get("fecha", ""))
            except ValueError:
                continue
            if "pantalla" in r.get("canales", "") and desde <= f <= dia:
                filas.append({**r, "_campana": csvp.stem})
    if not filas and not campana:
        sys.exit(f"[pantalla] ninguna fila con canal «pantalla» entre {desde} y {dia} en plan/*.csv (/jer-plan)")
    filas.sort(key=lambda r: (r["fecha"], r["id"]))
    if not campana:
        cuenta: dict[str, int] = {}
        for r in filas:
            cuenta[r["_campana"]] = cuenta.get(r["_campana"], 0) + 1
        campana = max(cuenta, key=lambda c: cuenta[c])
    culto = f"{culto_fecha}-{slug or 'culto'}"
    d = ROOT / "cultos" / culto
    if (d / "deck.json").exists() and not forzar:
        sys.exit(f"[pantalla] ya existe cultos/{culto}/deck.json: no se pisa (--forzar para regenerarlo)")
    tok = ROOT / "series" / campana / "tokens.json"
    slides = [
        {"id": "reposo", "escena": "reposo", "notas": "Antes del culto y entre momentos (R).",
         "texto": {"lema": "Mi casa, mi familia"}, "fondo": FONDO_OSCURO, "particulas": 30},
        {"id": "bienvenida", "escena": "bienvenida", "notas": "[EJEMPLO] Confirmar la frase de bienvenida.",
         "texto": {"titulo": "Bienvenidos", "script": "a casa", "pie": "Mi casa, mi familia"},
         "fondo": FONDO_OSCURO, "particulas": 22},
    ]
    pendientes = []
    for r in filas:
        camp_r = r["_campana"]
        brief = ROOT / "artes" / camp_r / r["id"] / "brief.md"
        escena = escena_del_brief(brief) or ESCENA_POR_PIEZA.get(r.get("pieza", ""), ESCENA_DEFECTO)
        s = {"id": r["id"], "escena": escena, "notas": f"Plan: {r['id']} ({r.get('pieza', '')}, {r['fecha']})."}
        if (ROOT / "artes" / camp_r / r["id"]).exists():
            s["desde_arte"] = f"{camp_r}/{r['id']}"
        else:                                          # sin arte todavía: texto del plan, tal cual
            partes = [t.strip() for t in r.get("texto_arte", "").split("·") if t.strip()]
            s["texto"] = {"titulo": r.get("titulo_arte"), "subtitulo": partes[0] if partes else None,
                          "fecha": " · ".join(partes[1:]) or None}
            s["fondo"] = FONDO_OSCURO
            s["notas"] += " Sin arte en artes/: texto del plan, sin objetos (/jer-arte primero)."
        if POR_CONFIRMAR.search(r.get("titulo_arte", "") + r.get("texto_arte", "")):
            s["pendiente"] = True
            s["notas"] += " PENDIENTE: el plan tiene [POR CONFIRMAR]; no se proyecta hasta confirmarlo."
            pendientes.append(r["id"])
        slides.append(s)
    camps = sorted({r["_campana"] for r in filas})
    deck = {"culto": culto, "titulo": f"Culto del {culto_fecha} — {' + '.join(camps) or campana}",
            "tokens": str(tok.relative_to(ROOT)) if tok.exists() else "brand/tokens.json",
            "reposo": "reposo", "campana_plan": camps or [campana], "slides": slides}
    d.mkdir(parents=True, exist_ok=True)
    (d / "deck.json").write_text(json.dumps(deck, ensure_ascii=False, indent=2) + "\n")
    print(f"[pantalla] cultos/{culto}/deck.json: {len(filas)} filas de {', '.join(camps) or '—'} ({desde} → {dia}) "
          f"+ reposo + bienvenida · tokens de {campana}")
    for p in pendientes:
        print(f"        ⚠ {p}: [POR CONFIRMAR] en el plan → queda fuera del deck hasta confirmarlo")
    return 0


def partir_cita(cita: str, maximo: int = VERSICULO_MAX) -> list[str]:
    """Parte un pasaje en fragmentos de ≤ `maximo` palabras, parejos, cortando en la puntuación (. ; : , ! ?)."""
    import math
    palabras = cita.split()
    if len(palabras) <= maximo:
        return [cita]
    objetivo = math.ceil(len(palabras) / math.ceil(len(palabras) / maximo))
    clausulas, act = [], []
    for w in palabras:
        act.append(w)
        if re.search(r"[.;:,!?»\u201d]$", w):
            clausulas.append(act)
            act = []
    if act:
        clausulas.append(act)
    piezas = []                                       # una cláusula más larga que el máximo se corta por palabras
    for c in clausulas:
        while len(c) > maximo:
            piezas.append(c[:objetivo])
            c = c[objetivo:]
        if c:
            piezas.append(c)
    out, cur = [], []
    for c in piezas:
        if cur and (len(cur) + len(c) > maximo or len(cur) >= objetivo):
            out.append(cur)
            cur = []
        cur = cur + c
    if cur:
        out.append(cur)
    return [" ".join(x) for x in out]


def expandir(s: dict) -> list[dict]:
    """Una diapositiva → varias: un versículo largo en fragmentos; una lista de `puntos` en un punto por pantalla."""
    t = s.get("texto", {})
    if s.get("escena") == "versiculo" and t.get("cita"):
        partes = t["cita"] if isinstance(t["cita"], list) else partir_cita(t["cita"])
        if len(partes) > 1:
            return [{**s, "id": s["id"] if i == 0 else f"{s['id']}-{i + 1}",
                     "texto": {**t, "cita": c, "paso": f"{i + 1}/{len(partes)}"},
                     "notas": (s.get("notas", "") + f" Fragmento {i + 1}/{len(partes)}.").strip()}
                    for i, c in enumerate(partes)]
        return [{**s, "texto": {**t, "cita": partes[0]}}]
    if s.get("escena") == "puntos" and s.get("puntos"):
        out = []
        for i, p in enumerate(s["puntos"]):
            p = p if isinstance(p, dict) else {"punto": p}
            out.append({**{k: v for k, v in s.items() if k != "puntos"}, "id": f"{s['id']}-{i + 1}",
                        "texto": {**t, "numero": str(i + 1), **p}})
        return out
    return [s]


def qr_svg(url: str) -> str:
    import segno
    return segno.make(url, error="m").svg_data_uri(dark="#121417", light="#ffffff", border=1, scale=10)


def build(culto: str) -> dict:
    d = culto_dir(culto)
    deck = json.loads((d / "deck.json").read_text())
    tok = ROOT / deck.get("tokens", "brand/tokens.json")
    out = d / "build"
    out.mkdir(exist_ok=True)
    build_tokens_css(tok, out / "tokens.css")
    css = (out / "tokens.css").read_text().replace('url("/brand/', 'url("../../../brand/')
    # El logo va incrustado: en file:// Chrome bloquea una máscara CSS que apunte a otro archivo.
    svg = (ROOT / "brand/logo/jer.svg").read_text()
    css += f':root {{ --logo-jer: url("data:image/svg+xml;base64,{base64.b64encode(svg.encode()).decode()}"); }}\n'
    (out / "tokens.css").write_text(css)

    escenas = {p.stem for p in (ROOT / "pantalla/escenas").glob("*.html")}
    fuera = [s["id"] for s in deck["slides"] if s.get("pendiente")]
    deck["slides"] = [aplicar_desde_arte(s) if s.get("desde_arte") else s
                      for s in deck["slides"] if not s.get("pendiente")]
    deck["slides"] = [x for s in deck["slides"] for x in expandir(s)]
    for s in deck["slides"]:
        if s.get("qr"):                               # escena qr: el código se genera aquí (sin internet en el culto)
            s["qr_img"] = qr_svg(s["qr"])
    for f in fuera:
        print(f"[pantalla] {f}: pendiente (texto sin confirmar) → no entra al deck")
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


def seek(page, t: float) -> None:
    # Ojo: tl.seek() devuelve la línea de tiempo; si se devuelve a Playwright, intenta serializarla y se cuelga.
    page.evaluate("t => { __escena.tl.seek(t, false); }", t)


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
    const r = el.getBoundingClientRect(), fs = Math.max(...[el, ...el.querySelectorAll('*')].map(n => parseFloat(getComputedStyle(n).fontSize)));
    const lectura = el.classList.contains('lectura');
    const p = [];
    if (fs / u < (lectura ? %s : %s) - 0.05) p.push(`texto chico: ${(fs/u).toFixed(1)}u`);
    if (r.left < safe.left - 1 || r.right > safe.right + 1 || r.top < safe.top - 1 || r.bottom > safe.bottom + 1) p.push('fuera de la zona segura');
    if (el.scrollWidth > el.clientWidth + 2) p.push('DESBORDA');
    out.push({slot: el.dataset.slot, u: +(fs/u).toFixed(1), problemas: p});
  }
  return out;
}""" % (LECTURA_MIN_U, ETIQUETA_MIN_U)  # noqa: UP031 — el JS lleva llaves: % es más legible que un f-string


def luminancia(png: Path) -> tuple[float, float]:
    from PIL import Image
    im = Image.open(png).convert("RGB").resize((480, 270))
    px = list(im.get_flattened_data() if hasattr(im, 'get_flattened_data') else im.getdata())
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
                seek(page, t)
                png = rev / f"{s['id']}_{a.replace(':', '-')}.png"
                page.screenshot(path=str(png))
                fila.append((a, t, png))
            # QA al final de la entrada (todo el texto ya está en su lugar)
            seek(page, info['entrada'])
            qa = page.evaluate(QA_JS, BASE_H / 100)
            fin_png = rev / f"{s['id']}_qa.png"
            page.screenshot(path=str(fin_png))
            media, claro = luminancia(fin_png)
            # costura del loop: el último cuadro del ciclo tiene que ser igual al primero
            seek(page, info['entrada'] + info['ciclo'])
            fin2 = rev / f"{s['id']}_qa2.png"
            page.screenshot(path=str(fin2))
            from PIL import ImageChops
            diff = ImageChops.difference(Image.open(fin_png).convert("L"), Image.open(fin2).convert("L"))
            costura = sum(diff.get_flattened_data() if hasattr(diff, 'get_flattened_data') else diff.getdata()) / (BASE_W * BASE_H * 255)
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
            seek(page, t0 + i / fps)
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
    sv.add_argument("--host", default="127.0.0.1", help="0.0.0.0 = visible en la red local (para verlo en el teléfono)")
    sn = sub.add_parser("snap"); sn.add_argument("culto"); sn.add_argument("--slides")
    sn.add_argument("--at", default="0.8,1.8,fin,ciclo:0.5"); sn.add_argument("--debug", action="store_true")
    pl = sub.add_parser("plan"); pl.add_argument("campana", nargs="?", help="solo elige los tokens; las filas salen de todas las campañas"); pl.add_argument("--culto", required=True, help="AAAA-MM-DD del domingo")
    pl.add_argument("--slug"); pl.add_argument("--forzar", action="store_true")
    v = sub.add_parser("video"); v.add_argument("culto"); v.add_argument("slide")
    v.add_argument("--modo", choices=["ciclo", "completo"], default="ciclo")
    v.add_argument("--res", default="1920x1080"); v.add_argument("--fps", type=int, default=30)
    a = ap.parse_args()
    if a.cmd == "plan":
        return plan(a.campana, a.culto, a.slug, a.forzar)
    if a.cmd == "build":
        build(a.culto)
        return 0
    if a.cmd == "serve":
        import functools
        import http.server
        h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
        print(f"[pantalla] http://127.0.0.1:{a.port}/pantalla/control.html?culto=<culto>", flush=True)
        if a.host != "127.0.0.1":
            print(f"[pantalla] en el teléfono (misma red): http://<IP de esta máquina>:{a.port}/pantalla/ver.html?culto=<culto>", flush=True)
        http.server.ThreadingHTTPServer((a.host, a.port), h).serve_forever()
    if a.cmd == "snap":
        return snap(a.culto, a.slides.split(",") if a.slides else None, a.at.split(","), a.debug)
    if a.cmd == "video":
        return video(a.culto, a.slide, a.modo, a.res, a.fps)
    return 0


if __name__ == "__main__":
    sys.exit(main())
