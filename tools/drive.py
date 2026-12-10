#!/usr/bin/env python3
"""Binarios en Google Drive, conocimiento en git.

git guarda el «qué» (meta.json con fichas, manifest.json, briefs, data.json, plan); los binarios pesados
(recortes, originales, texturas, PNG de artes) viven en Google Drive y se referencian por su ID.

    tools/drive.sh pendientes            # JSON: binarios locales sin ID de Drive (para subirlos con el conector)
    tools/drive.sh sobrantes                     # versiones viejas que siguen en Drive → papelera
    tools/drive.sh olvidar <fileId>              # quita el ID tras mandarlo a la papelera
    tools/drive.sh registrar <ruta-local> <fileId>   # anota el ID en el meta.json / manifest.json que corresponde
    tools/drive.sh pull [--dry]          # otra máquina: baja todo lo que falta por enlace público (curl)
    tools/drive.sh estado                # cuántos binarios hay, cuántos con ID, cuántos faltan en local

Carpetas en Drive (IDs en plan/drive.json):
    JER/Assets/<tema>/<slug>_v<N>_<cutout|original>.<ext>     (compartida: cualquiera con el enlace, lector)
    JER/Artes/<campaña>/<id>/<id>_v<N>_<formato>.png          (la campaña compartida igual)
    JER/Fotos/<evento>/<evento>_<slug>_v<N>_<original|foto|recorte>   (PRIVADA: personas reales, nunca por enlace)
    JER/Videos/<campaña>/<short>-drive.mp4                        (PRIVADA: personas reales; shorts/<id>/drive.json)
    JER/Sonidos/<tipo>/<slug>_v<N>.<mp3|wav>                    (compartida por enlace, como los assets)
    JER/Directo/<kit>/<kit>_v<N>_<archivo>                      (gráficas de transmisión, /jer-directo; por enlace)

La SUBIDA la hace Claude con el conector Google Drive (create_file con referencia «sha256:<hex>:<ruta>»).
La BAJADA no usa el conector (devolvería base64 a la conversación): usa el enlace público con curl.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
A = ROOT / "assets"
CACHE = ROOT / "plan" / "drive.json"
MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".mp3": "audio/mpeg", ".wav": "audio/wav",
        ".mp4": "video/mp4", ".mov": "video/quicktime", ".webm": "video/webm"}
FIRMAS = (b"\x89PNG", b"\xff\xd8", b"ID3", b"\xff\xfb", b"\xff\xf3", b"RIFF")   # png, jpg, mp3, wav
ES_MP4 = b"ftyp"                                   # mp4 y mov: «ftyp» en los bytes 4–8
FIRMAS += (b"\x1a\x45\xdf\xa3",)                     # webm (EBML)
DL = "https://drive.usercontent.google.com/download?id={id}&export=download&confirm=t"


def cache() -> dict:
    return json.loads(CACHE.read_text()) if CACHE.exists() else {"carpetas": {}, "hojas": {}}


def binarios():
    """Cada binario conocido por un meta.json o manifest.json, con `vigente` (¿es la versión en uso?)."""
    for b in _binarios():
        if b["tipo"] == "video":
            b["vigente"] = True
        else:
            data = json.loads(b["json"].read_text())
            b["vigente"] = b["v"] == (data.get("vigente") or max((x["v"] for x in data.get("versiones", [])), default=b["v"]))
        yield b


def _binarios():
    for m in sorted(A.glob("*/*/meta.json")):
        meta = json.loads(m.read_text())
        tema, slug = m.parent.parent.name, m.parent.name
        for v in meta.get("versiones", []):
            vdir = m.parent / f"v{v['v']}"
            ids = v.get("drive", {})
            files = {"cutout": vdir / "cutout.png"}
            orig = next(iter(sorted(vdir.glob("original.*[gG]"))), None) or vdir / "original.jpg"
            files["original"] = orig
            for kind, f in files.items():
                if kind == "cutout" and meta.get("vista") == "textura":
                    continue
                yield {"tipo": "asset", "json": m, "v": v["v"], "clave": kind, "ruta": f, "id": ids.get(kind),
                       "nombre": f"{slug}_v{v['v']}_{kind}{f.suffix}", "carpeta": f"JER/Assets/{tema}"}
    for m in sorted((ROOT / "fotos").glob("*/*/meta.json")):      # fotos reales (/jer-foto): PRIVADAS
        meta = json.loads(m.read_text())
        if (meta.get("ficha") or {}).get("origen") == "ia":       # fotos de prueba generadas con IA: nunca a Drive
            continue
        evento, slug = m.parent.parent.name, m.parent.name
        for v in meta.get("versiones", []):
            vdir = m.parent / f"v{v['v']}"
            for kind, name in (("original", "original.jpg"), ("foto", "foto.jpg"), ("recorte", "recorte.png")):
                f = vdir / name
                if kind == "recorte" and not f.exists() and not v.get("drive", {}).get(kind):
                    continue
                yield {"tipo": "foto", "json": m, "v": v["v"], "clave": kind, "ruta": f,
                       "id": v.get("drive", {}).get(kind), "privado": True,
                       "nombre": f"{evento}_{slug}_v{v['v']}_{kind}{f.suffix}", "carpeta": f"JER/Fotos/{evento}"}
    for m in sorted((ROOT / "sonidos").glob("*/*/meta.json")):    # librería de sonidos (/jer-sonido)
        meta = json.loads(m.read_text())
        tipo, slug = m.parent.parent.name, m.parent.name
        for v in meta.get("versiones", []):
            f = m.parent / f"v{v['v']}" / v["archivo"]
            yield {"tipo": "sonido", "json": m, "v": v["v"], "clave": "audio", "ruta": f,
                   "id": v.get("drive", {}).get("audio"), "nombre": f"{slug}_v{v['v']}{f.suffix}",
                   "carpeta": f"JER/Sonidos/{tipo}"}
    for sj in sorted((ROOT / "shorts").glob("*/short.json")):      # reels renderizados (/jer-short): PRIVADOS
        sid = sj.parent.name
        f = sj.parent / "renders" / f"{sid}-drive.mp4"     # copia ≤ 7 MB (video.sh render/entrega)
        if not f.exists() and not (sj.parent / "drive.json").exists():
            continue
        info = json.loads(sj.read_text())
        camp = (info.get("short") or {}).get("campana") or info.get("campana") or "sin-campana"
        dj = sj.parent / "drive.json"
        ids = json.loads(dj.read_text()) if dj.exists() else {}
        yield {"tipo": "video", "json": dj, "v": 1, "clave": "mp4", "ruta": f, "id": ids.get("mp4"),
               "privado": True, "nombre": f.name, "carpeta": f"JER/Videos/{camp}"}
    for m in sorted((ROOT / "directo").glob("kits/*/manifest.json")):   # transmisión (/jer-directo)
        man = json.loads(m.read_text())
        kit = m.parent.name
        for v in man.get("versiones", []):
            for nombre, rel in v.get("archivos", {}).items():
                yield {"tipo": "directo", "json": m, "v": v["v"], "clave": nombre, "ruta": ROOT / rel,
                       "id": v.get("drive", {}).get(nombre), "nombre": f"{kit}_v{v['v']}_{nombre}",
                       "carpeta": f"JER/Directo/{kit}"}
    for m in sorted((ROOT / "artes").glob("*/*/manifest.json")):
        man = json.loads(m.read_text())
        camp, ident = m.parent.parent.name, m.parent.name
        for v in man.get("versiones", []):
            for f, rel in v.get("archivos", {}).items():
                url = v.get("drive", {}).get(f, "")
                fid = url.split("/d/")[1].split("/")[0] if "/d/" in url else None
                yield {"tipo": "arte", "json": m, "v": v["v"], "clave": f, "ruta": ROOT / rel, "id": fid,
                       "nombre": f"{ident}_v{v['v']}_{f}.png", "carpeta": f"JER/Artes/{camp}/{ident}"}


def cmd_pendientes() -> int:
    c = cache()
    out = []
    for b in binarios():
        if b["id"] or not b["ruta"].exists() or not b["vigente"]:   # a Drive va solo la versión vigente
            continue
        out.append({"ruta": str(b["ruta"]), "nombre": b["nombre"], "carpeta": b["carpeta"],
                    "carpeta_id": c["carpetas"].get(b["carpeta"]),
                    "mime": MIME.get(b["ruta"].suffix.lower(), "image/jpeg"),
                    "ref": f"sha256:{hashlib.sha256(b['ruta'].read_bytes()).hexdigest()}:{b['ruta']}"})
    print(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"# {len(out)} pendientes", file=sys.stderr)
    return 0


def cmd_sobrantes() -> int:
    """Versiones que ya no son la vigente pero siguen en Drive: van a la papelera (`olvidar` quita su ID)."""
    out = [{"id": b["id"], "nombre": b["nombre"], "ruta": str(b["ruta"].relative_to(ROOT))}
           for b in binarios() if b["id"] and not b["vigente"]]
    print(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"# {len(out)} sobrantes en Drive", file=sys.stderr)
    return 0


def cmd_olvidar(fid: str) -> int:
    """Quita un ID de Drive de su meta.json/manifest.json (después de mandarlo a la papelera)."""
    for b in binarios():
        if b["id"] != fid:
            continue
        if b["tipo"] == "video":
            b["json"].unlink(missing_ok=True)
            return 0
        data = json.loads(b["json"].read_text())
        v = next(x for x in data["versiones"] if x["v"] == b["v"])
        v.get("drive", {}).pop(b["clave"], None)
        b["json"].write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
        return 0
    sys.exit(f"[drive] {fid} no está registrado")


def cmd_registrar(ruta: str, fid: str) -> int:
    p = Path(ruta).resolve()
    for b in binarios():
        if b["ruta"].resolve() != p:
            continue
        if b["tipo"] == "video":                   # un mp4 por short: el ID va en shorts/<id>/drive.json
            b["json"].write_text(json.dumps({"mp4": fid}, indent=2) + "\n")
            return 0
        data = json.loads(b["json"].read_text())
        v = next(x for x in data["versiones"] if x["v"] == b["v"])
        if b["tipo"] in ("asset", "foto", "sonido", "directo"):
            v.setdefault("drive", {})[b["clave"]] = fid
        else:
            v.setdefault("drive", {})[b["clave"]] = f"https://drive.google.com/file/d/{fid}/view"
        b["json"].write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
        return 0
    sys.exit(f"[drive] {ruta} no corresponde a ningún meta.json/manifest.json")


def cmd_pull(dry: bool) -> int:
    todos = list(binarios())
    privadas = [b for b in todos if b.get("privado") and b["id"] and not b["ruta"].exists()]
    if privadas:
        print(f"[drive] {len(privadas)} fotos de personas son PRIVADAS (no tienen enlace público): bajar la carpeta "
              f"«JER/Fotos» desde Drive con una cuenta con acceso (dueña: jermedios) y copiarla a fotos/ (misma estructura), o con el conector.")
    falta = [b for b in todos if b["id"] and not b["ruta"].exists() and not b.get("privado")]  # Drive = solo vigentes
    sin_id = [b for b in binarios() if not b["id"] and not b["ruta"].exists()]
    print(f"[drive] {len(falta)} por bajar" + (f" · {len(sin_id)} sin ID en Drive (no se pueden bajar)" if sin_id else ""))
    for b in falta:
        print(f"  {b['ruta'].relative_to(ROOT)}")
        if dry:
            continue
        b["ruta"].parent.mkdir(parents=True, exist_ok=True)
        tmp = b["ruta"].with_suffix(b["ruta"].suffix + ".part")
        r = subprocess.run(["curl", "-sSfL", "-o", str(tmp), DL.format(id=b["id"])])
        head = tmp.read_bytes()[:16] if tmp.exists() else b""
        if r.returncode or not (head.startswith(FIRMAS) or head[4:8] == ES_MP4):
            tmp.unlink(missing_ok=True)
            print(f"    ✗ no se pudo bajar (¿la carpeta de Drive sigue compartida por enlace?)")
            continue
        tmp.rename(b["ruta"])
    return 0


def cmd_estado() -> int:
    bs = list(binarios())
    con = sum(1 for b in bs if b["id"])
    loc = sum(1 for b in bs if b["ruta"].exists())
    pend = sum(1 for b in bs if b["vigente"] and not b["id"] and b["ruta"].exists())
    sob = sum(1 for b in bs if b["id"] and not b["vigente"])
    print(f"[drive] {len(bs)} binarios · {con} con ID en Drive · {loc} en esta máquina · "
          f"{pend} vigentes por subir · {sob} versiones viejas en Drive (sobrantes)")
    return 0


def main() -> int:
    a = sys.argv[1:]
    if not a:
        print(__doc__)
        return 1
    if a[0] == "pendientes":
        return cmd_pendientes()
    if a[0] == "registrar" and len(a) == 3:
        return cmd_registrar(a[1], a[2])
    if a[0] == "pull":
        return cmd_pull("--dry" in a)
    if a[0] == "sobrantes":
        return cmd_sobrantes()
    if a[0] == "olvidar" and len(a) == 2:
        return cmd_olvidar(a[1])
    if a[0] == "estado":
        return cmd_estado()
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main())
