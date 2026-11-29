#!/usr/bin/env python3
"""Motor de ARTES de JER: versiones, planificación, mosaicos y publicación. Lo usan las skills jer-*.

    tools/arte.sh render   <campaña>/<id> [--nota "…"] [--formatos feed,story] [--no-vigente]
    tools/arte.sh vigente  <campaña>/<id> <N>                 # vuelve a (o elige) la versión N
    tools/arte.sh inspeccionar <campaña>/<id> [--v N]           # lupa: móvil real + recortes de textos y bordes
    tools/arte.sh estado   <campaña>                          # plan vs artes: qué falta, qué cambió
    tools/arte.sh mosaico  <campaña> [--ids a,b | --desde AAAA-MM-DD --hasta AAAA-MM-DD] [--titulo "…"]
    Drive (lo sube Claude con el conector de Google Drive; estos comandos preparan y registran):
    tools/arte.sh pendientes <campaña>[/<id>] [--todas]       # JSON: qué falta subir (ruta, sha256, carpeta)
    tools/arte.sh carpeta "JER/Artes/<c>/<id>" <folderId>     # recuerda el ID de una carpeta creada
    tools/arte.sh registrar <campaña>/<id> <v> <formato> <url> [--carpeta <url>]   # enlace → manifest + plan
    tools/arte.sh hoja-id <campaña> <id>                       # ID de la hoja (la escribe tools/publicar.sh hoja)

Estructura (nunca se borra trabajo: cada render es una versión nueva):

    artes/<campaña>/<id>/
      brief.md          ← jer-brief: el «sueño» del arte (concepto, composición, tipografía, objetos)
      data.json         ← jer-arte: la composición vigente de trabajo
      template.html     ← opcional: plantilla propia si el brief pide algo que templates/ no hace
      manifest.json     ← versiones, vigente, QA, enlaces de Drive
      v1/ v2/ …         ← PNG por formato + snapshot de data.json (y template.html) + qa.json
    artes/<campaña>/mosaicos/<AAAA-MM-DD-HHMM>.jpg
    plan/<campaña>.csv  ← la planificación (esquema en la skill jer-plan)
"""
from __future__ import annotations

import argparse
import contextlib
import csv
import datetime as dt
import fcntl
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORMATS = {"feed": (1080, 1350), "square": (1080, 1080), "story": (1080, 1920), "screen": (1920, 1080)}
# Esquema del plan (genai-resources/skills/jer/jer-plan/references/esquema-plan.md). Las 5 primeras después
# del id son las que llena quien planifica (a mano en la hoja o por Claude); luego las del equipo; luego las de Claude.
COLS = ["id", "fecha", "tipo", "tematica", "canales", "fuente",          # quien planifica
        "estado", "url_post", "notas",                                    # el equipo (estado desde aprobado)
        "titulo_arte", "texto_arte", "caption", "url_arte",               # Claude, visibles para revisar
        "serie", "pieza", "formatos", "cta", "alt", "version", "publicado_el"]   # Claude (y publicado_el: equipo)
TIPOS = ("imagen", "reel", "video", "pantalla")
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]


def now() -> str:
    return dt.datetime.now().strftime("%Y-%m-%d %H:%M")


# ── Plan ─────────────────────────────────────────────────────────────────────────────────────────
def plan_path(camp: str) -> Path:
    return ROOT / "plan" / f"{camp}.csv"


def plan_read(camp: str) -> list[dict]:
    p = plan_path(camp)
    if not p.exists():
        return []
    with p.open(newline="", encoding="utf-8") as f:
        rows = [{c: r.get(c, "") or "" for c in COLS} for r in csv.DictReader(f)]
    for r in rows:                      # derivada (no se guarda): el día de la semana sale de la fecha
        r["dia"] = dia_de(r["fecha"])
    return rows


def dia_de(fecha: str) -> str:
    try:
        return DIAS[dt.date.fromisoformat(fecha.strip()[:10]).weekday()]
    except ValueError:
        return ""


@contextlib.contextmanager
def plan_lock(camp: str):
    """Candado del CSV: varios procesos (subagentes de un lote) leen-modifican-escriben el mismo plan."""
    lk = plan_path(camp).with_suffix(".lock")
    with lk.open("w") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)


def plan_write(camp: str, rows: list[dict]) -> None:
    """Escritura atómica (archivo temporal + rename): un proceso que lee a la vez nunca ve medio CSV."""
    p = plan_path(camp)
    tmp = p.with_suffix(".csv.tmp")
    with tmp.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp, p)


def plan_update(camp: str, ident: str, **kv) -> None:
    with plan_lock(camp):
        rows = plan_read(camp)
        for r in rows:
            if r["id"] == ident:
                r.update({k: str(v) for k, v in kv.items()})
                plan_write(camp, rows)
                return
    print(f"[arte] aviso: «{ident}» no está en plan/{camp}.csv (arte aislado)")


# ── Manifest ─────────────────────────────────────────────────────────────────────────────────────
def art_dir(ref: str) -> tuple[str, str, Path]:
    camp, _, ident = ref.partition("/")
    if not ident:
        sys.exit("[arte] uso: <campaña>/<id>")
    return camp, ident, ROOT / "artes" / camp / ident


def manifest(d: Path) -> dict:
    p = d / "manifest.json"
    return json.loads(p.read_text()) if p.exists() else {"versiones": [], "vigente": None}


def save_manifest(d: Path, m: dict) -> None:
    (d / "manifest.json").write_text(json.dumps(m, ensure_ascii=False, indent=2) + "\n")


def tokens_for(camp: str, data: dict | None = None) -> Path:
    """Capa de tokens: «tokens» del data.json (una serie de /jer-serie) > series/<campaña> > marca madre."""
    for slug in ((data or {}).get("tokens"), camp):
        if slug:
            t = ROOT / "series" / slug / "tokens.json"
            if t.exists():
                return t
    if (data or {}).get("tokens"):
        sys.exit(f"[arte] no existe series/{data['tokens']}/tokens.json")
    return ROOT / "brand/tokens.json"


# ── Comandos ─────────────────────────────────────────────────────────────────────────────────────
def cmd_render(a) -> int:
    camp, ident, d = art_dir(a.ref)
    data_f = d / "data.json"
    if not data_f.exists():
        sys.exit(f"[arte] falta {data_f.relative_to(ROOT)} (lo escribe jer-arte a partir del brief)")
    data = json.loads(data_f.read_text())
    row = next((r for r in plan_read(camp) if r["id"] == ident), {})
    fmts = a.formatos or data.get("formatos") or row.get("formatos") or "feed"
    fmts = ",".join(f.strip() for f in str(fmts).replace(" ", "").split(",") if f.strip())
    m = manifest(d)
    n = max([v["v"] for v in m["versiones"]] or [0]) + 1
    vdir = d / f"v{n}"
    vdir.mkdir(parents=True)
    tpl = d if (d / "template.html").exists() else ROOT / "templates" / data.get("plantilla", "escena")
    # Snapshot con cada «asset:x» fijado a su versión actual («asset:x@N»): una versión nueva de un asset
    # no cambia en silencio un arte ya hecho; re-renderizar una versión vieja da el mismo PNG.
    def pin(v):
        if isinstance(v, dict):
            return {k: pin(x) for k, x in v.items()}
        if isinstance(v, list):
            return [pin(x) for x in v]
        if isinstance(v, str) and v.startswith(("asset:", "foto:")) and "@" not in v:
            kind, _, rest = v.partition(":")
            ident, hash_, var = rest.partition("#")
            meta = json.loads((ROOT / ("assets" if kind == "asset" else "fotos") / ident / "meta.json").read_text())
            return f"{kind}:{ident}@{meta.get('actual', 1)}{hash_}{var}"
        return v
    (vdir / "data.json").write_text(json.dumps(pin(data), ensure_ascii=False, indent=2) + "\n")
    if tpl == d:
        shutil.copy(d / "template.html", vdir / "template.html")
    cmd = [str(ROOT / "tools/render.sh"), str(tpl), "--data", str(data_f), "--tokens", str(tokens_for(camp, data)),
           "--formats", fmts, "--out", str(vdir), "--report", str(vdir / "qa.json")]
    rc = subprocess.run(cmd).returncode
    qa = json.loads((vdir / "qa.json").read_text()) if (vdir / "qa.json").exists() else {}
    archivos = {}
    for f, info in qa.items():                     # nombre estable: <formato>.png
        src = ROOT / info["png"]
        dst = vdir / f"{f}.png"
        if src.exists() and src != dst:
            src.rename(dst)
        archivos[f] = str(dst.relative_to(ROOT))
    ok = rc == 0 and qa and all(i["status"] == "OK" or i["status"].startswith("AVISO") for i in qa.values())
    m.update({"id": ident, "campana": camp})
    m["versiones"].append({"v": n, "fecha": now(), "nota": a.nota or "", "formatos": fmts.split(","),
                           "plantilla": "propia" if tpl == d else tpl.name, "archivos": archivos,
                           "qa": {f: i["status"] for f, i in qa.items()}, "drive": {}})
    if ok and not a.no_vigente:
        m["vigente"] = n
    save_manifest(d, m)
    if ok and not a.no_vigente:
        # `notas` es del equipo: la nota del render queda solo en manifest.json. Un arte ya publicado no
        # vuelve a «generado» (el post ya salió); uno aprobado sí, porque la versión nueva hay que aprobarla.
        est = row.get("estado", "")
        if est == "publicado":
            print(f"[arte] ⚠ {ident} ya está publicado: v{n} queda vigente pero el estado no cambia")
            plan_update(camp, ident, version=f"v{n}", url_arte="")
        else:
            if est == "aprobado":
                print(f"[arte] ⚠ {ident} estaba aprobado (v anterior): v{n} vuelve a «generado» y necesita aprobación")
            plan_update(camp, ident, estado="generado", version=f"v{n}", url_arte="")
    print(f"[arte] {camp}/{ident} → v{n} {'OK' if ok else 'CON PROBLEMAS (no queda vigente)'}")
    for f, p in archivos.items():
        print(f"        {f:7s} {p}")
    return 0 if ok else 2


def cmd_vigente(a) -> int:
    camp, ident, d = art_dir(a.ref)
    m = manifest(d)
    if a.n not in [v["v"] for v in m["versiones"]]:
        sys.exit(f"[arte] no existe v{a.n}. Hay: {[v['v'] for v in m['versiones']]}")
    m["vigente"] = a.n
    save_manifest(d, m)
    v = next(v for v in m["versiones"] if v["v"] == a.n)
    url = " · ".join(f"{f}: {u}" for f, u in v.get("drive", {}).items() if f != "carpeta")
    plan_update(camp, ident, version=f"v{a.n}", url_arte=url)
    print(f"[arte] {camp}/{ident}: vigente = v{a.n}")
    return 0


def cmd_inspeccionar(a) -> int:
    """Hojas de QA para mirar con la vista, por formato (vN/lupa_<formato>.jpg):
    1. el arte al tamaño real de un móvil (390 px de ancho) — ¿se lee? ¿se entiende en 1 segundo?
    2. cada texto al 100 % con su entorno — ortografía, tildes, kerning, qué lo tapa
    3. cada objeto al 100 % — halos, bordes duros, manchas del fondo gris, sombra coherente
    """
    from PIL import Image, ImageDraw, ImageFont
    camp, ident, d = art_dir(a.ref)
    m = manifest(d)
    n = a.v or m.get("vigente") or max(v["v"] for v in m["versiones"])
    vdir = d / f"v{n}"
    qa = json.loads((vdir / "qa.json").read_text())
    font = ImageFont.truetype(str(ROOT / "brand/fonts/Archivo.ttf"), 22)
    outs = []
    for f, info in qa.items():
        im = Image.open(vdir / f"{f}.png").convert("RGB")
        W, H = im.size
        phone = im.resize((390, int(H * 390 / W)))
        crops = []
        for t in info.get("textos", []):
            pad = 24
            box = (max(0, int(t["x"]) - pad), max(0, int(t["y"]) - pad), min(W, int(t["x"] + t["w"]) + pad), min(H, int(t["y"] + t["h"]) + pad))
            if box[2] - box[0] > 4 and box[3] - box[1] > 4:
                crops.append((f"texto «{t['slot']}» {t['px']:.0f}px", im.crop(box)))
        for o in info.get("objetos", []):
            box = (max(0, int(o["x"])), max(0, int(o["y"])), min(W, int(o["x"] + o["w"])), min(H, int(o["y"] + o["h"])))
            if box[2] - box[0] > 4 and box[3] - box[1] > 4:
                crops.append((f"objeto {o['src'].split('/')[-3]}", im.crop(box)))
        cw = 900
        tiles = []
        for lab, c in crops:
            if c.width > cw:
                c = c.resize((cw, int(c.height * cw / c.width)))
            tiles.append((lab, c))
        Ht = max(phone.height, 1) + 60 + sum(c.height + 44 for _, c in tiles)
        sheet = Image.new("RGB", (max(cw, 390) + 60, Ht), "#2a2a2a")
        dr = ImageDraw.Draw(sheet)
        dr.text((30, 14), f"{ident} v{n} · {f} · móvil (390 px)", fill="#eee", font=font)
        sheet.paste(phone, (30, 46))
        y = 46 + phone.height + 14
        for lab, c in tiles:
            dr.text((30, y), lab, fill="#eee", font=font)
            sheet.paste(c, (30, y + 32))
            y += c.height + 44
        out = vdir / f"lupa_{f}.jpg"
        sheet.save(out, quality=90)
        outs.append(out)
        flags = []
        if info.get("tapado"):
            flags += [f"«{t['slot']}» tapado {t['pct']}% por {t['objeto']}" for t in info["tapado"]]
        if info.get("zonaSegura"):
            flags.append(f"fuera de zona segura: {info['zonaSegura']}")
        small = [] if f == "screen" else [t["slot"] for t in info.get("textos", []) if t["px"] * 390 / W < 9]
        if small:
            flags.append(f"menos de 9 px en el móvil (no se lee): {small}")
        print(f"[arte] {f:7s} {out.relative_to(ROOT)}" + ("".join(f"\n        ⚠ {x}" for x in flags)))
    return 0


def cmd_estado(a) -> int:
    rows = plan_read(a.camp)
    if not rows:
        sys.exit(f"[arte] no hay plan/{a.camp}.csv")
    print(f"{'id':38s} {'estado':10s} {'plan':5s} {'arte':5s} {'drive':5s} formatos")
    for r in rows:
        d = ROOT / "artes" / a.camp / r["id"]
        m = manifest(d)
        vig = m.get("vigente")
        v = next((x for x in m["versiones"] if x["v"] == vig), {})
        print(f"{r['id']:38s} {r['estado']:10s} {r['version'] or '-':5s} {('v%s' % vig) if vig else '-':5s} "
              f"{'sí' if v.get('drive') else '-':5s} {r['formatos']}"
              + ("   ⚠ falta brief" if not (d / 'brief.md').exists() else ""))
    return 0


def cmd_mosaico(a) -> int:
    from PIL import Image, ImageDraw, ImageFont
    rows = plan_read(a.camp)
    if a.ids:
        want = a.ids.split(",")
        rows = [r for w in want for r in rows if r["id"] == w] or [{"id": w, "fecha": w[:10], "titulo_arte": ""} for w in want]
    else:
        rows = [r for r in rows if (not a.desde or r["fecha"] >= a.desde) and (not a.hasta or r["fecha"] <= a.hasta)]
    tiles = []
    for r in rows:
        m = manifest(ROOT / "artes" / a.camp / r["id"])
        v = next((x for x in m["versiones"] if x["v"] == m.get("vigente")), None)
        if not v:
            continue
        fmt = next((f for f in ("feed", "square", "story", "screen") if f in v["archivos"]), None)
        if fmt:
            tiles.append((r, v, ROOT / v["archivos"][fmt]))
    if not tiles:
        sys.exit("[arte] no hay artes con versión vigente en ese rango")
    H, pad, lab = 640, 28, 70
    ims = []
    for r, v, p in tiles:
        im = Image.open(p).convert("RGB")
        ims.append(im.resize((int(im.width * H / im.height), H)))
    cols = a.cols or min(4, len(ims))
    rws = [ims[i:i + cols] for i in range(0, len(ims), cols)]
    W = max(sum(i.width for i in rw) + pad * (len(rw) + 1) for rw in rws)
    head = 110
    sheet = Image.new("RGB", (W, head + len(rws) * (H + lab + pad) + pad), "#151413")
    d = ImageDraw.Draw(sheet)
    fb = ImageFont.truetype(str(ROOT / "brand/fonts/Archivo.ttf"), 40)
    fs = ImageFont.truetype(str(ROOT / "brand/fonts/Archivo.ttf"), 22)
    d.text((pad, 34), a.titulo or f"JER · {a.camp} · {len(ims)} artes", fill="#E2D7C3", font=fb)
    k = 0
    for ri, rw in enumerate(rws):
        x, y = pad, head + ri * (H + lab + pad)
        for im in rw:
            r, v, _ = tiles[k]
            sheet.paste(im, (x, y))
            d.text((x, y + H + 10), f"{r.get('fecha', '')} · v{v['v']}", fill="#9c9488", font=fs)
            d.text((x, y + H + 38), (r.get("titulo_arte") or r["id"])[:34], fill="#E2D7C3", font=fs)
            x += im.width + pad
            k += 1
    out = ROOT / "artes" / a.camp / "mosaicos" / f"{dt.datetime.now():%Y-%m-%d-%H%M}.jpg"
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=88)
    print(f"[arte] mosaico de {len(ims)} artes → {out.relative_to(ROOT)}")
    return 0


def drive_cache() -> dict:
    p = ROOT / "plan" / "drive.json"
    return json.loads(p.read_text()) if p.exists() else {"carpetas": {}, "hojas": {}}


def cmd_pendientes(a) -> int:
    """Lo que falta subir a Drive, en JSON, para que Claude lo suba con el conector de Google Drive.

    Por cada archivo: ruta absoluta, sha256 (la referencia de archivo del conector es
    «sha256:<hex>:<ruta absoluta>»), nombre en Drive y la carpeta destino (con su ID si ya existe).
    """
    import hashlib
    camp = a.ref.split("/")[0]
    ids = [a.ref.split("/", 1)[1]] if "/" in a.ref else [r["id"] for r in plan_read(camp)] or \
        [d.name for d in sorted((ROOT / "artes" / camp).iterdir()) if (d / "manifest.json").exists()]
    cache = drive_cache()
    out = []
    for ident in ids:
        d = ROOT / "artes" / camp / ident
        m = manifest(d)
        vs = [v for v in m["versiones"] if (a.todas or v["v"] == m.get("vigente"))]
        for v in vs:
            for f, rel in v["archivos"].items():
                if v.get("drive", {}).get(f):
                    continue
                fp = ROOT / rel
                out.append({"ref": f"{camp}/{ident}", "v": v["v"], "formato": f, "ruta": str(fp),
                            "sha256": hashlib.sha256(fp.read_bytes()).hexdigest(),
                            "nombre": f"{ident}_v{v['v']}_{f}.png",
                            "carpeta": f"JER/Artes/{camp}/{ident}",
                            "carpeta_id": cache["carpetas"].get(f"JER/Artes/{camp}/{ident}")})
    print(json.dumps({"carpetas_conocidas": cache["carpetas"], "archivos": out}, ensure_ascii=False, indent=2))
    return 0


def cmd_carpeta(a) -> int:
    """Recuerda el ID de Drive de una carpeta («JER/Artes/<campaña>/<id>») para no duplicarla."""
    c = drive_cache()
    c["carpetas"][a.ruta] = a.id
    (ROOT / "plan" / "drive.json").write_text(json.dumps(c, ensure_ascii=False, indent=2) + "\n")
    return 0


def cmd_registrar(a) -> int:
    """Anota en el manifest y en el plan el enlace público de un archivo ya subido a Drive."""
    camp, ident, d = art_dir(a.ref)
    m = manifest(d)
    v = next((x for x in m["versiones"] if x["v"] == a.v), None)
    if not v:
        sys.exit(f"[arte] {a.ref}: no existe v{a.v}")
    v.setdefault("drive", {})[a.formato] = a.url
    if a.carpeta:
        v["drive"]["carpeta"] = a.carpeta
    save_manifest(d, m)
    if a.v == m.get("vigente"):
        links = {f: u for f, u in v["drive"].items() if f != "carpeta"}
        plan_update(camp, ident, url_arte=" · ".join(f"{f}: {u}" for f, u in links.items()))
    print(f"[arte] {a.ref} v{a.v} {a.formato} → {a.url}")
    return 0


def cmd_hoja_id(a) -> int:
    c = drive_cache()
    c["hojas"][a.camp] = a.id
    (ROOT / "plan" / "drive.json").write_text(json.dumps(c, ensure_ascii=False, indent=2) + "\n")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("render"); p.add_argument("ref"); p.add_argument("--nota"); p.add_argument("--formatos")
    p.add_argument("--no-vigente", action="store_true")
    p = sub.add_parser("vigente"); p.add_argument("ref"); p.add_argument("n", type=int)
    p = sub.add_parser("inspeccionar"); p.add_argument("ref"); p.add_argument("--v", type=int)
    p = sub.add_parser("estado"); p.add_argument("camp")
    p = sub.add_parser("mosaico"); p.add_argument("camp"); p.add_argument("--ids"); p.add_argument("--desde")
    p.add_argument("--hasta"); p.add_argument("--titulo"); p.add_argument("--cols", type=int)
    p = sub.add_parser("pendientes"); p.add_argument("ref"); p.add_argument("--todas", action="store_true")
    p = sub.add_parser("carpeta"); p.add_argument("ruta"); p.add_argument("id")
    p = sub.add_parser("registrar"); p.add_argument("ref"); p.add_argument("v", type=int); p.add_argument("formato")
    p.add_argument("url"); p.add_argument("--carpeta")
    p = sub.add_parser("hoja-id"); p.add_argument("camp"); p.add_argument("id")
    a = ap.parse_args()
    sys.path.insert(0, str(Path(__file__).parent))
    return {"render": cmd_render, "vigente": cmd_vigente, "estado": cmd_estado, "inspeccionar": cmd_inspeccionar, "mosaico": cmd_mosaico,
            "pendientes": cmd_pendientes, "carpeta": cmd_carpeta,
            "registrar": cmd_registrar, "hoja-id": cmd_hoja_id}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
