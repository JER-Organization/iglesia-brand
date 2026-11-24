#!/usr/bin/env python3
"""Fotos REALES de la comunidad (/jer-foto): de la carpeta del equipo a fotos tratadas, fichadas y listas.

    tools/foto.sh ingesta <carpeta> <evento>          # → fotos/_entrada/<evento>/NNN.jpg + medidas.json
    tools/foto.sh hoja <evento> [--out x.jpg]         # hoja de contacto NUMERADA con medidas y ⚠
    tools/foto.sh elegir <evento> <n> <slug> [--nota …] [--actual] [--origen ia]
                                                      # → fotos/<evento>/<slug>/vN/original.jpg + meta.json
    tools/foto.sh tratar <evento>/<slug>[@N] [--brillo 1.05] [--calidez 0.03] [--contraste 1.0] [--sin-auto]
                                                      # → vN/foto.jpg (2560 px, q90, sin EXIF) + antes-despues.jpg
    tools/foto.sh recortar <evento>/<slug>[@N]        # → vN/recorte.png (BiRefNet, UN proceso a la vez)
    tools/foto.sh ficha <evento>/<slug> '<json>'      # fusiona y VALIDA la ficha (vocabulario de la skill)
    tools/foto.sh encuadre <evento>/<slug>[@N]        # «--pos» por formato para que el sujeto quede arriba
    tools/foto.sh actual <evento>/<slug> <N>          # cambia la versión vigente
    tools/foto.sh estado                              # por evento: sin ficha, sin consentimiento, sin subir…
    tools/foto.sh catalogo                            # fotos/catalog.jsonl + fotos/CATALOG.md (solo texto)

<evento> = AAAA-MM-DD-<slug> del culto o evento. Las fotos (jpg/png/heic) NUNCA van a git (.gitignore):
viven en la carpeta PRIVADA «JER/Fotos/<evento>» de Drive; git guarda meta.json (ficha + IDs).
Uso en un data.json: «foto:<evento>/<slug>[@N][#recorte|#original]» (render.py exige consentimiento "si").
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
F = ROOT / "fotos"
ENTRADA = F / "_entrada"
EXTS = {".jpg", ".jpeg", ".png", ".heic", ".heif", ".webp", ".tif", ".tiff"}
MAX_LADO = 2560
EVENTO_RE = re.compile(r"\d{4}-\d{2}-\d{2}-[a-z0-9-]+")
SLUG_RE = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")

# Umbrales de aviso (calibrados con fotos de celular a 1600 px de lado largo).
NITIDEZ_MIN = 120.0      # varianza del laplaciano en la zona más nítida
# Exposición: una foto en clave baja (salón oscuro, sujeto iluminado) NO es subexpuesta. Se mira el
# percentil 95 (¿hay luces bien expuestas?) y no solo la media.
P95_MIN = 120            # subexpuesta: ni las luces llegan a medios-altos
P05_MAX = 150            # sobreexpuesta: ni las sombras bajan de medios
CLIP_MAX = 0.06          # fracción de píxeles quemados (>250)
NEGRO_MAX = 0.35         # fracción empastada (<6) con media baja → subexpuesta
LADO_MIN = 1600

# Vocabulario controlado de la ficha (espejo de skills/jer/jer-foto/references/ficha-foto.md).
VOCAB = {
    "momento": {"alabanza", "predica", "oracion", "mesa", "servicio", "retrato", "grupo", "ninos", "jovenes",
                "familia", "bautizo", "santa-cena", "bienvenida", "celebracion", "ensayo", "detalle"},
    "consentimiento": {"si", "pendiente", "no"},
    "consentimiento_por": {"persona", "representante", "ninguno"},
    "uso_permitido": {"redes", "pantalla", "interno"},
    "encuadre": {"retrato", "medio", "general", "detalle"},
    "orientacion": {"vertical", "horizontal", "cuadrada"},
    "luz": {"natural-calida", "natural-fria", "interior-calida", "interior-mixta", "escenario", "contraluz",
            "flash", "baja"},
    "zona_libre": {"arriba", "abajo", "izquierda", "derecha", "ninguna"},
    "puede_salir_por": {"arriba", "abajo", "izquierda", "derecha"},
    "origen": {"real", "ia"},
    "sirve_para": {"lanzamiento", "anuncio", "meta", "historia", "agradecimiento", "recordatorio",
                   "cuenta-regresiva", "invitacion", "cierre", "predica", "domingo", "testimonio", "pantalla",
                   "bienvenida"},
}
LISTAS = {"momento", "uso_permitido", "zona_libre", "puede_salir_por", "sirve_para", "personas"}
OBLIGATORIOS = ["evento", "origen", "momento", "personas", "consentimiento", "menores", "uso_permitido",
                "encuadre", "sujeto", "orientacion", "luz", "calidad", "sirve_para"]


def font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", size)
    except OSError:
        return ImageFont.load_default()


def heic_ok() -> bool:
    try:
        import pillow_heif  # noqa: PLC0415
        pillow_heif.register_heif_opener()
        return True
    except ImportError:
        return False


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def rel(p: Path) -> str:
    return str(p.relative_to(ROOT))


def load_json(p: Path, default):
    return json.loads(p.read_text()) if p.exists() else default


def save_json(p: Path, data) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def orientacion(w: int, h: int) -> str:
    r = w / h
    return "cuadrada" if 0.92 <= r <= 1.08 else ("horizontal" if r > 1 else "vertical")


def laplaciano(g: np.ndarray) -> np.ndarray:
    return (g[:-2, 1:-1] + g[2:, 1:-1] + g[1:-1, :-2] + g[1:-1, 2:] - 4 * g[1:-1, 1:-1])


def medir(im: Image.Image) -> dict:
    """Nitidez (laplaciano por zonas: la más nítida = el sujeto enfocado aunque el fondo esté desenfocado),
    exposición (luminancia media, recortes) y una huella dHash para detectar ráfagas."""
    small = im.copy()
    small.thumbnail((1600, 1600))
    g = np.asarray(small.convert("L"), dtype=np.float32)
    lap = laplaciano(g)
    h, w = lap.shape
    tiles = [lap[y:y + h // 4, x:x + w // 4].var() for y in range(0, h - h // 4 + 1, h // 4)
             for x in range(0, w - w // 4 + 1, w // 4)]
    d = np.asarray(im.convert("L").resize((9, 8)), dtype=np.int16)
    dhash = int("".join("1" if b else "0" for b in (d[:, 1:] > d[:, :-1]).flatten()), 2)
    return {
        "nitidez": round(float(np.percentile(tiles, 90)), 1),
        "nitidez_global": round(float(lap.var()), 1),
        "luminancia": round(float(g.mean()), 1),
        "lum_p05": round(float(np.percentile(g, 5)), 1),
        "lum_p50": round(float(np.percentile(g, 50)), 1),
        "lum_p95": round(float(np.percentile(g, 95)), 1),
        "clip_bajo": round(float((g < 6).mean()), 4),
        "clip_alto": round(float((g > 250).mean()), 4),
        "dhash": f"{dhash:016x}",
    }


def avisos(m: dict) -> list[str]:
    a = []
    if m["nitidez"] < NITIDEZ_MIN:
        a.append("borrosa")
    if m["lum_p95"] < P95_MIN or (m["clip_bajo"] > NEGRO_MAX and m["luminancia"] < 60):
        a.append("subexpuesta")
    if m["lum_p05"] > P05_MAX or m["clip_alto"] > CLIP_MAX:
        a.append("sobreexpuesta")
    if max(m["ancho"], m["alto"]) < LADO_MIN:
        a.append("chica")
    return a


def fecha_toma(im: Image.Image) -> str | None:
    try:
        ex = im.getexif()
        v = ex.get_ifd(0x8769).get(0x9003) or ex.get(0x0132)
        return str(v).replace(":", "-", 2) if v else None
    except Exception:  # noqa: BLE001 — EXIF roto: no es motivo para rechazar la foto
        return None


# ───────────────────────── ingesta / hoja ─────────────────────────

def cmd_ingesta(carpeta: Path, evento: str) -> int:
    if not EVENTO_RE.fullmatch(evento):
        sys.exit(f"[foto] evento «{evento}» no es AAAA-MM-DD-<slug>")
    if not carpeta.is_dir():
        sys.exit(f"[foto] no existe la carpeta {carpeta}")
    dest = ENTRADA / evento
    dest.mkdir(parents=True, exist_ok=True)
    med_p = dest / "medidas.json"
    med = load_json(med_p, {"evento": evento, "fotos": []})
    vistos = {f["sha256"] for f in med["fotos"]}
    n = max([f["n"] for f in med["fotos"]] or [0])
    heic = heic_ok()
    files = sorted(p for p in carpeta.rglob("*") if p.is_file() and p.suffix.lower() in EXTS)
    nuevas = dup = sin_heic = 0
    for p in files:
        if p.suffix.lower() in (".heic", ".heif") and not heic:
            sin_heic += 1
            print(f"  ⚠ {p.name}: HEIC sin soporte (falta pillow-heif) — se salta")
            continue
        h = sha(p)
        if h in vistos:
            dup += 1
            continue
        try:
            im = Image.open(p)
            im.load()
        except Exception as e:  # noqa: BLE001 — archivo corrupto del equipo: avisar y seguir
            print(f"  ⚠ {p.name}: no se pudo abrir ({e})")
            continue
        tomada = fecha_toma(im)
        im = ImageOps.exif_transpose(im).convert("RGB")      # orientación real; el EXIF (GPS) no se copia
        n += 1
        out = dest / f"{n:03d}.jpg"
        im.save(out, quality=95, subsampling=0)
        m = {"n": n, "archivo": out.name, "origen": p.name, "sha256": h, "ancho": im.width, "alto": im.height,
             "orientacion": orientacion(im.width, im.height), "tomada": tomada, **medir(im)}
        m["avisos"] = avisos(m)
        med["fotos"].append(m)
        vistos.add(h)
        nuevas += 1
    # Ráfagas: dHash a ≤ 6 bits de otra foto del evento → «parecida a #k» (no se borra: se elige mirando).
    fotos = med["fotos"]
    for i, a in enumerate(fotos):
        a["parecida_a"] = [b["n"] for b in fotos[:i]
                           if bin(int(a["dhash"], 16) ^ int(b["dhash"], 16)).count("1") <= 6]
    save_json(med_p, med)
    print(f"[foto] {evento}: {nuevas} nuevas · {dup} duplicadas (mismo archivo) · {len(fotos)} en total"
          + (f" · {sin_heic} HEIC sin convertir" if sin_heic else ""))
    print(f"  → {rel(med_p)}   siguiente: tools/foto.sh hoja {evento}")
    return 0


def cmd_hoja(evento: str, out: Path | None, cols: int) -> int:
    med = load_json(ENTRADA / evento / "medidas.json", None)
    if not med:
        sys.exit(f"[foto] no hay ingesta de «{evento}» (tools/foto.sh ingesta <carpeta> {evento})")
    cell, lab = 420, 74
    fotos = med["fotos"]
    rows = max((len(fotos) + cols - 1) // cols, 1)
    sh = Image.new("RGB", (cols * cell, rows * (cell + lab) + 60), "#141414")
    d = ImageDraw.Draw(sh)
    d.text((12, 16), f"{evento} · {len(fotos)} fotos · ⚠ revisar · nit<{NITIDEZ_MIN:.0f} borrosa · lum mediana/p95 · ▼negro ▲quemado",
           fill="#bbb", font=font(22))
    big, small = font(34), font(17, bold=False)
    for i, f in enumerate(fotos):
        x, y = (i % cols) * cell, 60 + (i // cols) * (cell + lab)
        im = Image.open(ENTRADA / evento / f["archivo"])
        im.thumbnail((cell - 12, cell - 12))
        sh.paste(im, (x + (cell - im.width) // 2, y + (cell - im.height) // 2))
        warn = bool(f["avisos"])
        d.rectangle((x + 10, y + 10, x + 82, y + 56), fill="#c0392b" if warn else "#111")
        d.text((x + 16, y + 12), f"{f['n']}", fill="#fff", font=big)
        l1 = (f"{f['ancho']}×{f['alto']} · nit {f['nitidez']:.0f} · lum {f['lum_p50']:.0f}/{f['lum_p95']:.0f}"
              f" · {f['clip_bajo'] * 100:.0f}%▼ {f['clip_alto'] * 100:.0f}%▲")
        l2 = ("⚠ " + ", ".join(f["avisos"]) if warn else "ok")
        if f.get("parecida_a"):
            l2 += f" · ≈#{','.join(map(str, f['parecida_a'][-2:]))}"
        d.text((x + 8, y + cell + 4), l1, fill="#ddd", font=small)
        d.text((x + 8, y + cell + 30), l2, fill="#ff8a7a" if warn else "#9c9", font=font(19))
    out = out or ENTRADA / evento / "hoja.jpg"
    out.parent.mkdir(parents=True, exist_ok=True)
    sh.save(out, quality=85)
    print(f"[foto] hoja → {out}   (mírala con Read y elige por número)")
    return 0


# ───────────────────────── elegir / versiones ─────────────────────────

def parse_ref(ref: str) -> tuple[str, str, int | None]:
    body = ref.removeprefix("foto:").split("#")[0]
    ident, _, ver = body.partition("@")
    evento, _, slug = ident.partition("/")
    if not (EVENTO_RE.fullmatch(evento) and SLUG_RE.fullmatch(slug)):
        sys.exit(f"[foto] referencia «{ref}» no es <AAAA-MM-DD-evento>/<slug>[@N]")
    return evento, slug, int(ver) if ver else None


def load_meta(evento: str, slug: str) -> tuple[Path, dict]:
    p = F / evento / slug / "meta.json"
    if not p.exists():
        sys.exit(f"[foto] no existe fotos/{evento}/{slug} (tools/foto.sh elegir …)")
    return p, json.loads(p.read_text())


def vdir_de(evento: str, slug: str, ver: int | None, meta: dict) -> tuple[int, Path]:
    n = ver or max(v["v"] for v in meta["versiones"])      # por defecto: la última (la que se está trabajando)
    d = F / evento / slug / f"v{n}"
    if not d.is_dir():
        sys.exit(f"[foto] no existe {rel(d)}")
    return n, d


def cmd_elegir(evento: str, n: int, slug: str, nota: str, actual: bool, origen: str) -> int:
    if not SLUG_RE.fullmatch(slug):
        sys.exit(f"[foto] slug «{slug}» inválido (minúsculas-con-guiones)")
    med = load_json(ENTRADA / evento / "medidas.json", None)
    if not med:
        sys.exit(f"[foto] no hay ingesta de «{evento}»")
    f = next((x for x in med["fotos"] if x["n"] == n), None)
    if not f:
        sys.exit(f"[foto] no hay foto #{n} en {evento}")
    d = F / evento / slug
    meta_p = d / "meta.json"
    nueva = not meta_p.exists()
    meta = load_json(meta_p, {"versiones": [], "actual": 1, "ficha": {
        "evento": evento, "origen": origen, "consentimiento": "pendiente", "consentimiento_por": "ninguno",
        "uso_permitido": [], "personas": [], "menores": None, "orientacion": f["orientacion"]}})
    v = max([x["v"] for x in meta["versiones"]] or [0]) + 1
    (d / f"v{v}").mkdir(parents=True)
    shutil.copy(ENTRADA / evento / f["archivo"], d / f"v{v}" / "original.jpg")
    meta["versiones"].append({"v": v, "fecha": dt.date.today().isoformat(), "nota": nota or ("elegida" if nueva else ""),
                              "entrada": {"n": n, "origen": f["origen"], "sha256": f["sha256"]},
                              "size": [f["ancho"], f["alto"]], "medidas": {k: f[k] for k in
                              ("nitidez", "luminancia", "clip_bajo", "clip_alto")}, "drive": {}})
    if nueva or actual:
        meta["actual"] = v
    save_json(meta_p, meta)
    print(f"[foto] #{n} → fotos/{evento}/{slug}/v{v}/original.jpg"
          + ("" if nueva or actual else f"  (vigente sigue v{meta['actual']}: --actual o `foto.sh actual`)"))
    if f["avisos"]:
        print(f"  ⚠ {', '.join(f['avisos'])}: anotarlo en notas_calidad")
    return 0


def cmd_actual(ref: str, n: int) -> int:
    evento, slug, _ = parse_ref(ref)
    p, meta = load_meta(evento, slug)
    if n not in [v["v"] for v in meta["versiones"]]:
        sys.exit(f"[foto] no existe v{n}")
    meta["actual"] = n
    save_json(p, meta)
    print(f"[foto] {evento}/{slug} vigente = v{n}")
    return 0


# ───────────────────────── tratar ─────────────────────────

def tratar(im: Image.Image, auto: bool, brillo: float, calidez: float, contraste: float) -> tuple[Image.Image, dict]:
    """Tratamiento de marca, suave y sin estilo (BRAND §7): la plantilla ya pone saturate .92, contrast 1.04
    y el grano. Aquí solo se corrige: niveles, exposición de los medios, balance hacia neutro-cálido."""
    a = np.asarray(im, dtype=np.float32) / 255.0
    info: dict = {}
    if auto:
        Y = np.array([0.2126, 0.7152, 0.0722], np.float32)
        # 1. Niveles: solo quita un velo (negro lavado o blanco gris). No estira una foto ya contrastada.
        lo, hi = np.percentile(a @ Y, [0.5, 99.7])
        lo = float(lo) * 0.6 if lo > 0.06 else 0.0          # solo un negro lavado de verdad
        hi = float(hi) if hi < 0.85 else 1.0
        hi = 1 - (1 - hi) * 0.6                           # a mitad de camino
        a = np.clip((a - lo) / max(hi - lo, 1e-3), 0, 1)
        # 2. Balance: NUNCA enfría (la luz cálida del salón es la de la marca). Calienta una foto fría hacia
        #    R/B ≈ 1,06 y corrige a medias un tinte verde o magenta. Medido en los medios tonos.
        lum = a @ Y
        mid = (lum > 0.15) & (lum < 0.85)
        m = a[mid].mean(axis=0) if mid.sum() > 1000 else a.reshape(-1, 3).mean(axis=0)
        rb = float(m[0] / max(m[2], 1e-3))
        k = (1.06 / rb) ** 0.25 if rb < 1.06 else 1.0     # √ de la corrección, repartida entre R y B
        # Tinte verde/magenta: solo en los píxeles casi neutros (una pared oliva no es un tinte).
        neu = mid & ((a.max(axis=2) - a.min(axis=2)) < 0.10)
        gG = 1.0
        if neu.sum() > 0.08 * neu.size:
            n_ = a[neu].mean(axis=0)
            gG = float(np.clip(((n_[0] + n_[2]) / 2 / max(n_[1], 1e-3)) ** 0.5, 0.98, 1.02))
        gains = np.clip(np.array([k, gG, 1 / k], np.float32), 0.94, 1.06)
        a = np.clip(a * gains, 0, 1)
        # 3. Exposición por las LUCES DE INTERÉS (p98), no por la media: una foto en clave baja sigue en clave
        #    baja; solo se levanta si ni el sujeto iluminado llega a 0,75. Gamma acotada, nada de HDR.
        p05, p98 = (float(x) for x in np.percentile(a @ Y, [5, 98]))
        gamma = 1.0
        if p98 < 0.75 or p05 > 0.45:                      # oscurece solo una foto lavada entera, no una ventana
            gamma = float(np.clip(np.log(0.85) / np.log(min(max(p98, 0.05), 0.99)), 0.8, 1.15))
            gamma = 1 + (gamma - 1) * 0.6
            a = a ** gamma
        info = {"niveles": [round(lo, 3), round(hi, 3)], "rb": round(rb, 3),
                "ganancias": [round(float(x), 3) for x in gains], "p98": round(p98, 3), "gamma": round(gamma, 3)}
    calidez_total = calidez + (0.02 if auto else 0.0)      # un toque cálido de marca
    a = a * np.array([1 + calidez_total, 1 + calidez_total * 0.3, 1 - calidez_total], np.float32)
    a = a * brillo
    if contraste != 1.0:
        a = (a - 0.5) * contraste + 0.5
    out = Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype("uint8"), "RGB")
    info.update({"calidez": round(calidez_total, 3), "brillo": brillo, "contraste": contraste})
    return out, info


def cmd_tratar(ref: str, auto: bool, brillo: float, calidez: float, contraste: float, nueva: bool, nota: str) -> int:
    evento, slug, ver = parse_ref(ref)
    p, meta = load_meta(evento, slug)
    v, d = vdir_de(evento, slug, ver, meta)
    vm = next(x for x in meta["versiones"] if x["v"] == v)
    if vm.get("drive", {}).get("foto") or (vm.get("drive", {}).get("recorte") and not nueva):
        nueva = True
    if nueva and (d / "foto.jpg").exists():
        # foto.jpg ya subida (o pedida aparte): no se pisa. vN+1 con el mismo original y su propio tratamiento.
        n2 = max(x["v"] for x in meta["versiones"]) + 1
        d2 = d.parent / f"v{n2}"
        d2.mkdir()
        shutil.copy(d / "original.jpg", d2 / "original.jpg")
        meta["versiones"].append({**{k: vm[k] for k in ("entrada", "size", "medidas") if k in vm}, "v": n2,
                                  "fecha": dt.date.today().isoformat(), "nota": nota or f"retratada desde v{v}",
                                  "drive": {}})
        save_json(p, meta)
        print(f"[foto] v{v} ya tiene foto.jpg en uso → v{n2} (la vigente sigue v{meta['actual']}; `foto.sh actual`)")
        v, d = n2, d2
    src = Image.open(d / "original.jpg").convert("RGB")
    im = src.copy()
    im.thumbnail((MAX_LADO, MAX_LADO), Image.LANCZOS)
    out, info = tratar(im, auto, brillo, calidez, contraste)
    out.save(d / "foto.jpg", quality=90, optimize=True, progressive=True)      # sin exif=: no se copia GPS
    # Antes/después lado a lado para mirar (no se sube a Drive ni va a git).
    a, b = src.copy(), out.copy()
    a.thumbnail((900, 900))
    b.thumbnail((900, 900))
    cmp_ = Image.new("RGB", (a.width + b.width + 12, max(a.height, b.height) + 44), "#141414")
    cmp_.paste(a, (0, 44))
    cmp_.paste(b, (a.width + 12, 44))
    dr = ImageDraw.Draw(cmp_)
    dr.text((8, 10), "original", fill="#ccc", font=font(22))
    dr.text((a.width + 20, 10), "foto.jpg (tratada)", fill="#ccc", font=font(22))
    cmp_.save(d / "antes-despues.jpg", quality=85)
    ver_m = next(x for x in meta["versiones"] if x["v"] == v)
    ver_m.pop("size_recorte", None)
    if (d / "recorte.png").exists():
        print("  ⚠ el recorte.png de esta versión es del tratamiento anterior: volver a `recortar`")
    ver_m["tratamiento"] = {"auto": auto, **info}
    ver_m["size_foto"] = list(out.size)
    ver_m.get("drive", {}).pop("foto", None)          # foto.jpg cambió: hay que volver a subirla
    save_json(p, meta)
    print(f"[foto] {rel(d / 'foto.jpg')} {out.width}×{out.height}  {json.dumps(info)}")
    print(f"  mirar: {d / 'antes-despues.jpg'}")
    return 0


# ───────────────────────── recortar ─────────────────────────

def recortando() -> list[str]:
    # Anclado al ejecutable python: un shell cuyo texto menciona «cutout.py» no es un recorte.
    r = subprocess.run(["pgrep", "-af", r"^\S*python[0-9.]* \S*(cutout\.py|foto\.py _recorte)"],
                       capture_output=True, text=True)
    return [x for x in r.stdout.splitlines() if str(os.getpid()) != x.split()[0]]


def cmd_recortar(ref: str) -> int:
    evento, slug, ver = parse_ref(ref)
    _, meta = load_meta(evento, slug)
    _, d = vdir_de(evento, slug, ver, meta)
    if not (d / "foto.jpg").exists():
        sys.exit(f"[foto] primero `tools/foto.sh tratar {evento}/{slug}`: el recorte sale de foto.jpg")
    if otros := recortando():
        sys.exit("[foto] ya hay un recorte corriendo (BiRefNet: pico medido ~9 GB de RAM; dos a la vez = OOM):\n  " + "\n  ".join(otros))
    cmd = ["uv", "run", "--quiet", "--no-project", "--with", "rembg[cpu]==2.0.67", "--with", "pillow", "--with",
           "numpy", "python", str(Path(__file__)), "_recorte", str(d)]
    return subprocess.run(cmd).returncode


def _recorte(d: Path, pad: int = 12) -> int:
    """Corre DENTRO del entorno con rembg. Reusa el modelo y la máscara suave de tools/cutout.py; la
    descontaminación no puede asumir el gris de la receta (una foto tiene fondo real), así que estima el
    fondo LOCAL alrededor del borde y despeja F = (I − (1−a)·B) / a con ese B."""
    from PIL import ImageFilter  # noqa: PLC0415
    from rembg import new_session, remove  # noqa: PLC0415
    sys.path.insert(0, str(Path(__file__).parent))
    from cutout import MODEL  # noqa: PLC0415 — el mismo modelo que la librería de assets

    rgb = Image.open(d / "foto.jpg").convert("RGB")
    mask = remove(rgb, session=new_session(MODEL), only_mask=True, post_process_mask=False)
    I = np.asarray(rgb, dtype=np.float32)
    al = np.asarray(mask, dtype=np.float32) / 255.0
    al = np.where(al < 0.04, 0.0, np.where(al > 0.97, 1.0, al))
    # Fondo local: promedio desenfocado de lo que NO es sujeto (normalizado por el peso).
    r = max(rgb.width, rgb.height) // 60
    w = Image.fromarray(((1 - al) * 255).astype("uint8"), "L")
    bgp = Image.fromarray((I * (1 - al)[..., None]).astype("uint8"), "RGB")
    wb = np.asarray(w.filter(ImageFilter.GaussianBlur(r)), dtype=np.float32)[..., None] / 255.0
    bb = np.asarray(bgp.filter(ImageFilter.GaussianBlur(r)), dtype=np.float32)
    B = bb / np.maximum(wb, 0.02)
    a3 = al[..., None]
    Fg = np.where((a3 > 0.05) & (a3 < 1), (I - (1 - a3) * B) / np.maximum(a3, 0.05), I)
    im = Image.fromarray(np.dstack([np.clip(Fg, 0, 255), al * 255]).astype("uint8"), "RGBA")
    box = im.getchannel("A").getbbox()
    if not box:
        print(f"VACÍO {d}", file=sys.stderr)
        return 1
    # Bordes donde la persona queda CORTADA por el encuadre de la foto (hombros, piernas): en el arte esos
    # bordes tienen que salir del lienzo, o se ve un corte recto flotando.
    solid = al > 0.5
    corta = [lado for lado, borde in (("arriba", solid[0]), ("abajo", solid[-1]), ("izquierda", solid[:, 0]),
                                      ("derecha", solid[:, -1])) if borde.mean() > 0.02]
    l, t, rr, b = box
    im = im.crop((max(l - pad, 0), max(t - pad, 0), min(rr + pad, im.width), min(b + pad, im.height)))
    im.save(d / "recorte.png", optimize=True)
    meta_p = d.parent / "meta.json"
    meta = json.loads(meta_p.read_text())
    for v in meta["versiones"]:
        if f"v{v['v']}" == d.name:
            v["size_recorte"] = list(im.size)
            v["recorte_corta"] = corta
            v.get("drive", {}).pop("recorte", None)
    save_json(meta_p, meta)
    # Vista de control sobre oscuro y sobre claro (los halos se ven en uno u otro).
    prev = Image.new("RGB", (im.width * 2 + 20, im.height), "#f1e8d8")
    prev.paste(Image.new("RGB", im.size, "#3b1a1f"), (0, 0))
    prev.paste(im, (0, 0), im)
    prev.paste(im, (im.width + 20, 0), im)
    prev.thumbnail((1600, 1600))
    prev.save(d / "recorte-control.jpg", quality=85)
    print(f"ok {rel(d / 'recorte.png')}  {im.width}×{im.height}   control: {d / 'recorte-control.jpg'}")
    if corta:
        print(f"  cortada por: {', '.join(corta)} → en el arte esos bordes salen del lienzo (ficha.puede_salir_por)")
    return 0


# ───────────────────────── ficha ─────────────────────────

def validar(ficha: dict) -> list[str]:
    e = []
    for k in OBLIGATORIOS:
        if ficha.get(k) in (None, "", []) and not (k == "personas" and ficha.get(k) == []) and not (
                k == "menores" and ficha.get(k) is False):
            e.append(f"falta «{k}»")
    for k, vocab in VOCAB.items():
        v = ficha.get(k)
        if v in (None, "", []):
            continue
        vals = v if isinstance(v, list) else [v]
        if k in LISTAS and not isinstance(v, list):
            e.append(f"«{k}» va como lista")
        if bad := [x for x in vals if x not in vocab]:
            e.append(f"«{k}»: {bad} fuera del vocabulario")
    if "menores" in ficha and ficha["menores"] not in (True, False, None):
        e.append("«menores» es true/false")
    if (c := ficha.get("calidad")) is not None and c not in (1, 2, 3, 4, 5):
        e.append("«calidad» es 1–5")
    s = ficha.get("sujeto")
    if s is not None and not (isinstance(s, dict) and all(isinstance(s.get(k), (int, float)) and 0 <= s[k] <= 100
                                                         for k in ("x", "y", "w", "h"))):
        e.append("«sujeto» es {x,y,w,h} en % (0–100)")
    # Reglas duras.
    if ficha.get("consentimiento") == "si":
        if ficha.get("origen") == "ia":
            e.append("una foto de IA nunca tiene consentimiento «si»: no se publica")
        if ficha.get("menores") and ficha.get("consentimiento_por") != "representante":
            e.append("hay menores: el consentimiento es del representante (consentimiento_por: representante)")
        if ficha.get("consentimiento_por") not in ("persona", "representante"):
            e.append("consentimiento «si» necesita consentimiento_por (persona|representante)")
        if not ficha.get("consentimiento_nota"):
            e.append("consentimiento «si» necesita consentimiento_nota (quién lo dio, cuándo, cómo)")
    if ficha.get("origen") == "ia" and set(ficha.get("uso_permitido") or []) - {"interno"}:
        e.append("una foto de IA solo tiene uso_permitido [interno]")
    if ficha.get("consentimiento") != "si" and set(ficha.get("uso_permitido") or []) - {"interno"}:
        e.append("sin consentimiento «si», uso_permitido solo puede ser [interno]")
    return e


def cmd_ficha(ref: str, js: str) -> int:
    evento, slug, _ = parse_ref(ref)
    p, meta = load_meta(evento, slug)
    try:
        cambios = json.loads(js)
    except json.JSONDecodeError as ex:
        sys.exit(f"[foto] JSON inválido: {ex}")
    ficha = {**(meta.get("ficha") or {}), **cambios}
    ficha["evento"] = evento
    if errs := validar(ficha):
        print("[foto] ficha NO guardada:\n  - " + "\n  - ".join(errs))
        return 2
    meta["ficha"] = ficha
    save_json(p, meta)
    print(f"[foto] ficha de {evento}/{slug} ok · consentimiento={ficha['consentimiento']} · uso={ficha['uso_permitido']}")
    return 0


# ───────────────────────── encuadre ─────────────────────────

FORMATOS = {"feed": (1080, 1350), "square": (1080, 1080), "story": (1080, 1920), "screen": (1920, 1080)}


def cmd_encuadre(ref: str, alto_obj: float) -> int:
    """background-position (--pos) para que el centro del sujeto caiga en el centro horizontal y a `alto_obj`
    del alto (BRAND §7: sujeto en la mitad superior). Con `background-size: cover`."""
    evento, slug, ver = parse_ref(ref)
    _, meta = load_meta(evento, slug)
    s = (meta.get("ficha") or {}).get("sujeto")
    if not s:
        sys.exit("[foto] la ficha no tiene «sujeto» {x,y,w,h}")
    v = ver or meta.get("actual", 1)
    W, H = next(x for x in meta["versiones"] if x["v"] == v).get("size_foto") or \
        Image.open(F / evento / slug / f"v{v}" / "foto.jpg").size
    cx, cy = (s["x"] + s["w"] / 2) / 100, (s["y"] + s["h"] / 2) / 100
    out = {}
    for f, (cw, ch) in FORMATOS.items():
        k = max(cw / W, ch / H)
        sw, sh = W * k, H * k
        px = 50.0 if abs(cw - sw) < 1 else float(np.clip((cw * 0.5 - cx * sw) / (cw - sw), 0, 1) * 100)
        py = 50.0 if abs(ch - sh) < 1 else float(np.clip((ch * alto_obj - cy * sh) / (ch - sh), 0, 1) * 100)
        top = (py / 100 * (ch - sh) + (s["y"] / 100) * sh) / ch * 100
        out[f] = {"--pos": f"{px:.0f}% {py:.0f}%", "sujeto_arriba_en": f"{top:.0f}%"}
    print(json.dumps(out, ensure_ascii=False, indent=1))
    print("# en el data.json: \"css_<formato>\": {\"--pos\": …} (la plantilla tiene que usar var(--pos))")
    return 0


# ───────────────────────── estado / catálogo ─────────────────────────

def fotos_todas() -> list[dict]:
    items = []
    for m in sorted(F.glob("*/*/meta.json")):
        if m.parts[-3] == "_entrada":
            continue
        meta = json.loads(m.read_text())
        evento, slug = m.parent.parent.name, m.parent.name
        cur = meta.get("actual", 1)
        vd = m.parent / f"v{cur}"
        ver = next((v for v in meta["versiones"] if v["v"] == cur), {})
        ficha = meta.get("ficha") or {}
        sin_subir = []
        for v in meta["versiones"]:
            for k, name in (("original", "original.jpg"), ("foto", "foto.jpg"), ("recorte", "recorte.png")):
                if (m.parent / f"v{v['v']}" / name).exists() and not v.get("drive", {}).get(k):
                    sin_subir.append(f"v{v['v']}/{name}")
        items.append({
            "id": f"{evento}/{slug}", "evento": evento, "src": f"foto:{evento}/{slug}", "actual": cur,
            "versiones": len(meta["versiones"]), "size": ver.get("size_foto") or ver.get("size"),
            "tratada": (vd / "foto.jpg").exists(), "recorte": (vd / "recorte.png").exists() or
            bool(ver.get("drive", {}).get("recorte")), "ficha": ficha, "errores_ficha": validar(ficha),
            "publicable": ficha.get("consentimiento") == "si" and ficha.get("origen") != "ia" and not validar(ficha),
            "sin_subir": sin_subir,
        })
    return items


def cmd_estado() -> int:
    items = fotos_todas()
    entradas = sorted(p.parent.name for p in ENTRADA.glob("*/medidas.json"))
    eventos = sorted({i["evento"] for i in items} | set(entradas))
    if not eventos:
        print("[foto] no hay fotos todavía (tools/foto.sh ingesta <carpeta> <evento>)")
        return 0
    print(f"{'evento':34} {'entr':>4} {'fotos':>5} {'s/trat':>6} {'ficha!':>6} {'consent':>14} {'publ':>4} {'s/subir':>7}")
    for ev in eventos:
        its = [i for i in items if i["evento"] == ev]
        med = load_json(ENTRADA / ev / "medidas.json", {"fotos": []})
        c = {k: sum(1 for i in its if i["ficha"].get("consentimiento") == k) for k in ("si", "pendiente", "no")}
        print(f"{ev:34} {len(med['fotos']):>4} {len(its):>5} {sum(not i['tratada'] for i in its):>6} "
              f"{sum(bool(i['errores_ficha']) for i in its):>6} {'s%d p%d n%d' % (c['si'], c['pendiente'], c['no']):>14} "
              f"{sum(i['publicable'] for i in its):>4} {sum(len(i['sin_subir']) for i in its):>7}")
    for i in items:
        if i["errores_ficha"]:
            print(f"  ficha {i['id']}: {'; '.join(i['errores_ficha'][:4])}")
    print("entr = en _entrada · s/trat = sin foto.jpg · ficha! = ficha incompleta o inválida · "
          "publ = consentimiento si + ficha válida · s/subir = binarios sin ID de Drive")
    return 0


def cmd_catalogo() -> int:
    items = fotos_todas()
    F.mkdir(exist_ok=True)
    with (F / "catalog.jsonl").open("w") as fh:
        for it in items:
            fh.write(json.dumps({k: v for k, v in it.items() if k != "sin_subir"}, ensure_ascii=False) + "\n")
    lines = ["# Fotos reales de JER — GENERADO por tools/foto.py catalogo, no editar", "",
             "Solo texto: las fotos viven en la carpeta PRIVADA «JER/Fotos/<evento>» de Drive, nunca en git.",
             "Uso: `\"fondo\": \"foto:<evento>/<slug>\"` · objeto `{\"src\": \"foto:<evento>/<slug>#recorte\", …}`.",
             "Solo se publica lo que tiene **publ = sí** (consentimiento «si» + ficha válida). Ficha: skill jer-foto.", "",
             "| foto | v | publ | consent. | uso | momento | encuadre | orient. | luz | cal. | menores | personas | recorte | sirve para |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for it in items:
        f = it["ficha"]
        lines.append(
            f"| `{it['id']}` | {it['actual']}/{it['versiones']} | {'sí' if it['publicable'] else 'NO'} | "
            f"{f.get('consentimiento', '')} | {', '.join(f.get('uso_permitido') or [])} | {', '.join(f.get('momento') or [])} | "
            f"{f.get('encuadre', '')} | {f.get('orientacion', '')} | {f.get('luz', '')} | {f.get('calidad', '')} | "
            f"{'sí' if f.get('menores') else ('no' if f.get('menores') is False else '?')} | {len(f.get('personas') or [])} | "
            f"{'sí' if it['recorte'] else ''} | {', '.join(f.get('sirve_para') or [])} |")
    malas = [it for it in items if it["errores_ficha"]]
    if malas:
        lines += ["", f"## Ficha incompleta o inválida ({len(malas)})", ""] + \
                 [f"- `{it['id']}`: {'; '.join(it['errores_ficha'])}" for it in malas]
    (F / "CATALOG.md").write_text("\n".join(lines) + "\n")
    print(f"[foto] {len(items)} fotos ({sum(i['publicable'] for i in items)} publicables, {len(malas)} con ficha "
          f"incompleta) → fotos/catalog.jsonl · fotos/CATALOG.md")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("ingesta"); p.add_argument("carpeta", type=Path); p.add_argument("evento")
    p = sub.add_parser("hoja"); p.add_argument("evento"); p.add_argument("--out", type=Path)
    p.add_argument("--cols", type=int, default=5)
    p = sub.add_parser("elegir"); p.add_argument("evento"); p.add_argument("n", type=int); p.add_argument("slug")
    p.add_argument("--nota", default=""); p.add_argument("--actual", action="store_true")
    p.add_argument("--origen", choices=["real", "ia"], default="real")
    p = sub.add_parser("tratar"); p.add_argument("ref"); p.add_argument("--brillo", type=float, default=1.0)
    p.add_argument("--calidez", type=float, default=0.0); p.add_argument("--contraste", type=float, default=1.0)
    p.add_argument("--sin-auto", action="store_true")
    p.add_argument("--nueva", action="store_true", help="no pisar foto.jpg: versión nueva con el mismo original")
    p.add_argument("--nota", default="")
    p = sub.add_parser("recortar"); p.add_argument("ref")
    p = sub.add_parser("_recorte"); p.add_argument("vdir", type=Path)
    p = sub.add_parser("ficha"); p.add_argument("ref"); p.add_argument("json")
    p = sub.add_parser("encuadre"); p.add_argument("ref"); p.add_argument("--alto", type=float, default=0.33,
                                                                          help="dónde cae el centro del sujeto (0–1)")
    p = sub.add_parser("actual"); p.add_argument("ref"); p.add_argument("n", type=int)
    sub.add_parser("estado")
    sub.add_parser("catalogo")
    a = ap.parse_args()
    match a.cmd:
        case "ingesta": return cmd_ingesta(a.carpeta.resolve(), a.evento)
        case "hoja": return cmd_hoja(a.evento, a.out, a.cols)
        case "elegir": return cmd_elegir(a.evento, a.n, a.slug, a.nota, a.actual, a.origen)
        case "tratar": return cmd_tratar(a.ref, not a.sin_auto, a.brillo, a.calidez, a.contraste, a.nueva, a.nota)
        case "recortar": return cmd_recortar(a.ref)
        case "_recorte": return _recorte(a.vdir.resolve())
        case "ficha": return cmd_ficha(a.ref, a.json)
        case "encuadre": return cmd_encuadre(a.ref, a.alto)
        case "actual": return cmd_actual(a.ref, a.n)
        case "estado": return cmd_estado()
        case "catalogo": return cmd_catalogo()
    return 1


if __name__ == "__main__":
    sys.exit(main())
