#!/usr/bin/env python3
"""Librería de SONIDOS de JER Iglesia: música, ambientes y efectos para los videos (/jer-sonido).

Igual que assets/ para los objetos: cada sonido tiene versiones (v1, v2…, nunca se borra una), una FICHA con
vocabulario controlado (tipo, ánimo, uso, temporada, energía, si va debajo de una voz) y un catálogo que
usan /jer-short y /jer-pantalla para elegir. Se genera con ElevenLabs; ELEVENLABS_API_KEY sale de `.env` o del
entorno (ver .env.example). Lo que llama a la API va marcado con (API).

    S=tools/sonido.sh
    $S generar sonidos/lotes/<lote>.json [ids…]      # (API) genera los que no existen (ids = solo esos)
    $S generar sonidos/lotes/<lote>.json <id> --nueva   # (API) versión nueva (vN+1) con el prompt del lote
    $S vigente <tipo/slug> <N>                       # volver a una versión anterior
    $S catalogo                                      # CATALOG.md + catalog.jsonl + escuchar.html
    $S buscar [--tipo musica] [--uso intro] [--animo esperanza] [--temporada navidad]
    $S ruta <tipo/slug>                              # ruta del audio vigente (la usa tools/video.py)
    $S voz "<texto>" --out shorts/<id>/voz.mp3 [--voz <voice_id>]   # (API) voz en off con la voz de JER (JER_VOZ_ID)
    $S creditos                                      # (API) créditos de ElevenLabs usados / límite

Tipos: musica (camas instrumentales, 60–120 s) · ambiente (loops de 20–30 s sin costura) · sfx (efectos
cortos) · firma (logo sonoro de JER, 2–4 s). Niveles fijos al guardar, para que el volumen de un video sea
predecible: música −16 LUFS, ambiente −24 LUFS, sfx y firma con pico a −3 dBFS.

Carpetas: sonidos/<tipo>/<slug>/meta.json · vN/original.mp3 (lo que devolvió la API) · vN/audio.(mp3|wav)
(el normalizado; wav en los loops para que no se abra un hueco al repetir) · vN/onda.png (local; `catalogo` la rehace).
Binarios en Drive «JER/Sonidos/<tipo>/» (tools/drive.sh), meta en git.
"""
from __future__ import annotations

import array
import datetime as dt
import json
import math
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from jer_env import clave  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
S = ROOT / "sonidos"
API = "https://api.elevenlabs.io"
MODELO_SFX = "eleven_text_to_sound_v2"
TIPOS = ("musica", "ambiente", "sfx", "firma")
OBJETIVO = {"musica": ("lufs", -16.0), "ambiente": ("lufs", -24.0), "sfx": ("pico", -3.0), "firma": ("pico", -3.0)}
VOCAB = {
    "animo": {"esperanza", "reflexion", "intimo", "celebracion", "alegria", "divertido", "energia", "epico",
              "solemne", "tierno", "calido", "misterio", "paz", "urgencia"},
    "uso": {"intro", "gancho", "cama-predica", "cama-testimonio", "cama-anuncio", "cama-evento", "oracion",
            "transicion", "titulo", "revelacion", "cierre", "humor", "cuenta-regresiva", "recap", "ambiente-escena",
            "pantalla", "texto", "boton", "foto", "navidad"},
    "temporada": {"todo-el-ano", "navidad", "semana-santa", "aniversario", "verano", "jovenes", "ninos"},
}


# ───────────────────────────── utilidades ─────────────────────────────

def _key() -> str:
    return clave("ELEVENLABS_API_KEY", "generar sonidos y voz con ElevenLabs")


def _api(path: str, body: dict | None = None, timeout: int = 600) -> bytes:
    req = urllib.request.Request(API + path, data=json.dumps(body).encode() if body is not None else None,
                                 method="POST" if body is not None else "GET",
                                 headers={"xi-api-key": _key(), "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        sys.exit(f"[sonido] ElevenLabs {e.code} en {path}: {e.read().decode(errors='replace')[:400]}")


def _creditos() -> tuple[int, int]:
    d = json.loads(_api("/v1/user/subscription"))
    return d["character_count"], d["character_limit"]


def _ff(args: list[str]) -> str:
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *args], capture_output=True, text=True, check=False).stderr


def _dur(p: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                         capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def medir(p: Path) -> dict:
    """Sonoridad integrada (LUFS), pico verdadero aproximado (dBFS) y canales."""
    err = _ff(["-i", str(p), "-af", "ebur128=peak=true", "-f", "null", "-"])
    lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
    pico = re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", err)
    ch = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=channels",
                         "-of", "csv=p=0", str(p)], capture_output=True, text=True, check=False).stdout.strip()
    return {"lufs": float(lufs[-1]) if lufs else None,
            "pico": max((float(x) for x in pico if x != "-inf"), default=-99.0),
            "canales": int(ch or 1)}


def normalizar(src: Path, dst: Path, tipo: str, loop: bool) -> dict:
    """Ganancia LINEAL (no loudnorm dinámico: deforma los loops y los ataques) hacia el objetivo del tipo,
    sin pasar el pico de −1 dBFS (limitador a −2 dB en música y ambientes). En efectos recorta el silencio del inicio (el ataque cae en el cuadro exacto)."""
    m = medir(src)
    clase, meta_obj = OBJETIVO[tipo]
    if clase == "lufs" and m["lufs"] is not None and m["lufs"] > -70:
        gan = meta_obj - m["lufs"]
    else:
        gan = meta_obj - m["pico"]
    af = [f"volume={gan:.2f}dB"]
    if clase == "lufs" and gan > -1.0 - m["pico"]:
        # Llegar al nivel sin recortar: un limitador con el retardo compensado (no corre el loop ni el ataque).
        af.append("alimiter=limit=0.79:level=false:latency=true")
    else:
        gan = min(gan, -1.0 - m["pico"])
        af = [f"volume={gan:.2f}dB"]
    if tipo in ("sfx", "firma") and not loop:
        af += ["silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.02",
               "areverse,silenceremove=start_periods=1:start_threshold=-60dB:start_silence=0.15,areverse"]
    codec = ["-c:a", "pcm_s16le"] if dst.suffix == ".wav" else ["-c:a", "libmp3lame", "-b:a", "256k"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", ",".join(af), "-ar", "48000", *codec,
                    str(dst)], check=True)
    out = medir(dst)
    out["dur"] = round(_dur(dst), 3)
    out["ganancia_db"] = round(gan, 2)
    return out


def onda(src: Path, dst: Path) -> None:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-filter_complex",
                    "aformat=channel_layouts=mono,showwavespic=s=900x120:colors=#c9a46a:scale=sqrt",
                    "-frames:v", "1", str(dst)], check=True)


def _envolvente(p: Path, n: int = 4000) -> list[float]:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    a = array.array("h", raw)
    return [20 * math.log10(max(1e-9, math.sqrt(sum(v * v for v in a[k:k + n]) / n) / 32768))
            for k in range(0, len(a) - n + 1, n)]


def costura(p: Path) -> tuple[float, float]:
    """Salto de nivel al repetir el loop (último → primer cuarto de segundo), en dB y relativo a cómo varía el
    sonido por dentro (p90 de los saltos entre cuartos de segundo consecutivos). Relativo > 1,2 = se oye el corte."""
    w = _envolvente(p)
    salto = abs(w[-1] - w[0])
    d = sorted(abs(w[k + 1] - w[k]) for k in range(len(w) - 1))
    p90 = max(0.5, d[int(0.9 * (len(d) - 1))])
    return round(salto, 1), round(salto / p90, 2)


def cerrar_loop(p: Path, cruce: float = 1.0) -> None:
    """Cierra un loop a mano: el último segundo se funde (potencia constante) con el primero, y el archivo
    empieza donde terminaba el cruce. Pierde `cruce` segundos y la costura queda inaudible."""
    tmp = p.with_suffix(".cerrar.wav")
    fc = (f"[0]atrim=start={cruce},asetpts=PTS-STARTPTS[cuerpo];[1]atrim=end={cruce},asetpts=PTS-STARTPTS[cabeza];"
          f"[cuerpo][cabeza]acrossfade=d={cruce}:c1=qsin:c2=qsin")       # dos entradas: con asplit sale vacío
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(p), "-i", str(p), "-filter_complex", fc,
                    "-c:a", "pcm_s16le", str(tmp)], check=True)
    if _dur(tmp) < 1:
        sys.exit(f"[sonido] cerrar_loop dejó vacío {p}")
    tmp.replace(p)


def bpm(p: Path) -> float | None:
    code = ("import sys,librosa,numpy as np;y,sr=librosa.load(sys.argv[1],sr=22050,mono=True);"
            "t,b=librosa.beat.beat_track(y=y,sr=sr,units='time');"
            "k=np.round((b-b[0])/(60/float(np.atleast_1d(t)[0])));s,i=np.polyfit(k,b,1);print(f'{60/s:.2f} {i%s:.4f}')")
    r = subprocess.run(["uv", "run", "--quiet", "--no-project", "--with", "librosa", "python", "-I", "-c", code,
                        str(p)], capture_output=True, text=True, check=False)
    try:
        return float(r.stdout.split()[0])
    except (IndexError, ValueError):
        return None


# ───────────────────────────── meta y catálogo ─────────────────────────────

def leer_meta(ident: str) -> dict:
    m = S / ident / "meta.json"
    return json.loads(m.read_text()) if m.exists() else {}


def guardar_meta(ident: str, meta: dict) -> None:
    (S / ident / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n")


def audio_vigente(ident: str) -> Path:
    meta = leer_meta(ident)
    if not meta:
        sys.exit(f"[sonido] no existe «{ident}» (tools/sonido.sh buscar)")
    v = next(x for x in meta["versiones"] if x["v"] == meta["actual"])
    return S / ident / f"v{v['v']}" / v["archivo"]


def validar_ficha(ident: str, f: dict) -> list[str]:
    malos = []
    for campo, vocab in VOCAB.items():
        for x in f.get(campo, []):
            if x not in vocab:
                malos.append(f"{ident}: {campo} «{x}» fuera del vocabulario")
    return malos


def todos() -> list[dict]:
    return [json.loads(m.read_text()) for m in sorted(S.glob("*/*/meta.json"))]


# ───────────────────────────── generar ─────────────────────────────

def generar_uno(e: dict, nueva: bool) -> dict | None:
    tipo, slug = e["tipo"], e["slug"]
    if tipo not in TIPOS:
        sys.exit(f"[sonido] tipo «{tipo}» (válidos: {', '.join(TIPOS)})")
    ident = f"{tipo}/{slug}"
    meta = leer_meta(ident)
    if meta and not nueva:
        return None
    n = (max(v["v"] for v in meta["versiones"]) + 1) if meta else 1
    vdir = S / ident / f"v{n}"
    vdir.mkdir(parents=True, exist_ok=True)
    loop = bool(e.get("loop"))
    raw = vdir / "original.mp3"
    if tipo == "musica":
        body = {"prompt": e["prompt"], "music_length_ms": int(e["dur"] * 1000), "force_instrumental": True}
        raw.write_bytes(_api("/v1/music?output_format=mp3_44100_192", body))
    else:
        body = {"text": e["prompt"], "duration_seconds": e["dur"], "prompt_influence": e.get("influencia", 0.5),
                "model_id": MODELO_SFX}
        if loop:
            body["loop"] = True
        raw.write_bytes(_api("/v1/sound-generation?output_format=mp3_44100_192", body))
    archivo = "audio.wav" if loop else "audio.mp3"
    med = normalizar(raw, vdir / archivo, tipo, loop)
    onda(vdir / archivo, vdir / "onda.png")
    (vdir / "prompt.txt").write_text(e["prompt"] + "\n")
    ver = {"v": n, "fecha": dt.date.today().isoformat(), "archivo": archivo, "modelo":
           "eleven_music" if tipo == "musica" else MODELO_SFX, "prompt": e["prompt"], "dur_pedida": e["dur"],
           **med}
    if loop:
        ver["costura_db"], rel = costura(vdir / archivo)
        if rel > 1.2:
            cerrar_loop(vdir / archivo)
            ver["costura_original_db"] = ver["costura_db"]
            ver["costura_db"], rel = costura(vdir / archivo)
            ver["cerrado_a_mano"] = True
            ver["dur"] = round(_dur(vdir / archivo), 3)
        ver["costura_rel"] = rel
    if tipo == "musica":
        ver["bpm"] = bpm(vdir / archivo)
    ficha = e["ficha"]
    meta = meta or {"id": ident, "tipo": tipo, "slug": slug, "versiones": []}
    meta.update({"actual": n, "loop": loop, "ficha": ficha})
    meta["versiones"].append(ver)
    guardar_meta(ident, meta)
    return ver


def cmd_generar(args: list[str]) -> None:
    lote = json.loads(Path(args[0]).read_text())
    ids = [a for a in args[1:] if not a.startswith("--")]
    nueva = "--nueva" in args
    if nueva and not ids:
        sys.exit("[sonido] --nueva necesita los ids que se rehacen")
    errores = [m for e in lote["sonidos"] for m in validar_ficha(f"{e['tipo']}/{e['slug']}", e["ficha"])]
    if errores:
        sys.exit("[sonido] fichas inválidas:\n  " + "\n  ".join(errores))
    c0, lim = _creditos()
    hechos = 0
    for e in lote["sonidos"]:
        ident = f"{e['tipo']}/{e['slug']}"
        if ids and ident not in ids and e["slug"] not in ids:
            continue
        ver = generar_uno(e, nueva)
        if ver is None:
            continue
        hechos += 1
        extra = (f" · costura {ver['costura_db']} dB (×{ver['costura_rel']})"
                 + (f" cerrada a mano, era {ver['costura_original_db']} dB" if ver.get("cerrado_a_mano") else "")
                 if "costura_db" in ver else "")
        extra += f" · {ver['bpm']} BPM" if ver.get("bpm") else ""
        lufs = f"{ver['lufs']:.1f}" if ver.get("lufs") is not None else "—"
        print(f"[sonido] {ident:34} v{ver['v']} {ver['dur']:6.2f} s · {lufs} LUFS · pico {ver['pico']:.1f}"
              f"{extra}", flush=True)
    c1 = _creditos()[0]
    print(f"[sonido] {hechos} generados · {c1 - c0} créditos · quedan {lim - c1} de {lim}")
    if hechos:
        cmd_catalogo([])


def cmd_vigente(args: list[str]) -> None:
    ident, n = args[0], int(args[1])
    meta = leer_meta(ident)
    if not any(v["v"] == n for v in meta.get("versiones", [])):
        sys.exit(f"[sonido] {ident} no tiene v{n}")
    meta["actual"] = n
    guardar_meta(ident, meta)
    cmd_catalogo([])


# ───────────────────────────── catálogo ─────────────────────────────

def cmd_catalogo(_args: list[str]) -> None:
    filas, jl = [], []
    for meta in todos():
        v = next(x for x in meta["versiones"] if x["v"] == meta["actual"])
        f = meta["ficha"]
        rel = f"{meta['id']}/v{v['v']}/{v['archivo']}"
        vdir = S / meta["id"] / f"v{v['v']}"
        if (vdir / v["archivo"]).exists() and not (vdir / "onda.png").exists():
            onda(vdir / v["archivo"], vdir / "onda.png")   # no va en git: se rehace al bajar el audio de Drive
        jl.append({"id": meta["id"], "tipo": meta["tipo"], "src": f"sonido:{meta['id']}", "archivo": f"sonidos/{rel}",
                   "onda": f"{meta['id']}/v{v['v']}/onda.png", "rel": rel, "actual": meta["actual"],
                   "versiones": len(meta["versiones"]), "dur": v["dur"], "loop": meta.get("loop", False),
                   "bpm": v.get("bpm"), "lufs": v.get("lufs"), "costura_db": v.get("costura_db"), "ficha": f})
        filas.append(f"| `{meta['id']}` | {f['nombre_es']} | {v['dur']:.1f} s{' ⟳' if meta.get('loop') else ''}"
                     f"{' · ' + str(round(v['bpm'])) + ' BPM' if v.get('bpm') else ''} | {', '.join(f.get('animo', []))}"
                     f" | {', '.join(f.get('uso', []))} | {f.get('volumen', '')} | {f.get('calidad') or '—'} |")
    (S / "catalog.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in jl))
    md = ["# Catálogo de sonidos de JER", "",
          "Generado por `tools/sonido.sh catalogo` — no editar a mano. Escuchar: abrir `sonidos/escuchar.html`.",
          "Uso en un video: `sonido:<tipo>/<slug>` (kits de `shorts/_kit/kits.json`, `--musica`). ⟳ = loop.",
          "`volumen` = el sugerido cuando va con voz encima (0–1). `calidad` la pone el equipo al escuchar.", "",
          "| id | qué es | duración | ánimo | uso | volumen | calidad |", "|---|---|---|---|---|---|---|", *filas, ""]
    (S / "CATALOG.md").write_text("\n".join(md))
    datos = json.dumps(jl, ensure_ascii=False).replace("</", "<\\/")
    (S / "escuchar.html").write_text(ESCUCHAR.replace("__DATOS__", datos))
    print(f"[sonido] catálogo: {len(jl)} sonidos → sonidos/CATALOG.md · sonidos/escuchar.html")


ESCUCHAR = """<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>JER · Sonidos</title>
<style>
  body { margin: 0; background: #1b0f0f; color: #efe7dc; font: 15px/1.4 system-ui, sans-serif; }
  header { position: sticky; top: 0; background: #1b0f0fee; padding: 14px 18px; border-bottom: 1px solid #3a2424; z-index: 2; }
  h1 { margin: 0 0 8px; font: 600 20px Georgia, serif; }
  .chips { display: flex; flex-wrap: wrap; gap: 6px; }
  .chip { border: 1px solid #5a3a3a; border-radius: 99px; padding: 3px 10px; cursor: pointer; font-size: 13px; color: #d9c8b4; }
  .chip.on { background: #c9a46a; color: #1b0f0f; border-color: #c9a46a; }
  main { display: grid; grid-template-columns: repeat(auto-fill, minmax(330px, 1fr)); gap: 12px; padding: 16px 18px; }
  .card { background: #2a1717; border-radius: 10px; padding: 12px; }
  .card h2 { margin: 0; font-size: 15px; } .id { color: #a08a78; font: 12px ui-monospace, monospace; }
  .card img { width: 100%; height: 48px; object-fit: fill; opacity: .85; margin: 8px 0 4px; }
  audio { width: 100%; height: 32px; }
  .meta { font-size: 12px; color: #c0ab96; margin-top: 4px; } .evitar { color: #e3a08a; font-size: 12px; }
</style></head><body>
<header><h1>Sonidos de JER</h1><div class="chips" id="filtros"></div></header>
<main id="lista"></main>
<script>
const D = __DATOS__;
const filtros = new Set();
const etiquetas = [...new Set(D.flatMap(s => [s.tipo, ...(s.ficha.uso || []), ...(s.ficha.animo || [])]))];
const F = document.getElementById("filtros"), L = document.getElementById("lista");
for (const t of etiquetas) {
  const c = document.createElement("span"); c.className = "chip"; c.textContent = t;
  c.onclick = () => { filtros.has(t) ? filtros.delete(t) : filtros.add(t); c.classList.toggle("on"); pintar(); };
  F.append(c);
}
function pintar() {
  L.innerHTML = "";
  for (const s of D) {
    const tags = [s.tipo, ...(s.ficha.uso || []), ...(s.ficha.animo || [])];
    if ([...filtros].some(f => !tags.includes(f))) continue;
    const d = document.createElement("div"); d.className = "card";
    const f = s.ficha;
    d.innerHTML = `<h2>${f.nombre_es}</h2><div class="id">sonido:${s.id} · v${s.actual}/${s.versiones}</div>
      <img src="${s.onda}" alt=""><audio controls preload="none" ${s.loop ? "loop" : ""} src="${s.rel}"></audio>
      <div class="meta">${s.dur.toFixed(1)} s${s.loop ? " · loop" : ""}${s.bpm ? " · " + Math.round(s.bpm) + " BPM" : ""}
      · volumen con voz ${f.volumen ?? "—"} · ${(f.uso || []).join(", ")} · ${(f.animo || []).join(", ")}</div>
      ${f.evitar ? `<div class="evitar">Evitar: ${f.evitar}</div>` : ""}`;
    L.append(d);
  }
}
pintar();
document.addEventListener("play", e => { for (const a of document.querySelectorAll("audio")) if (a !== e.target) a.pause(); }, true);
</script></body></html>
"""


# ───────────────────────────── consulta ─────────────────────────────

def cmd_buscar(args: list[str]) -> None:
    q = {args[i][2:]: args[i + 1] for i in range(0, len(args) - 1, 2)}
    for meta in todos():
        f = meta["ficha"]
        if "tipo" in q and meta["tipo"] != q["tipo"]:
            continue
        if any(k in q and q[k] not in f.get(k, []) for k in ("uso", "animo", "temporada")):
            continue
        v = next(x for x in meta["versiones"] if x["v"] == meta["actual"])
        print(f"sonido:{meta['id']:32} {v['dur']:6.1f} s  {f['nombre_es']}  [{', '.join(f.get('uso', []))}]")


def cmd_voz(args: list[str]) -> None:
    """Voz en off con la voz de JER (ElevenLabs, eleven_multilingual_v2). No entra a la librería: es de la pieza."""
    import argparse
    ap = argparse.ArgumentParser(prog="sonido.sh voz")
    ap.add_argument("texto")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--voz", help="voice_id de ElevenLabs (por defecto JER_VOZ_ID de .env)")
    a = ap.parse_args(args)
    voz = a.voz or clave("JER_VOZ_ID", "la voz de JER en ElevenLabs; la elige la iglesia")
    mp3 = _api(f"/v1/text-to-speech/{voz}?output_format=mp3_44100_128",
               {"text": a.texto, "model_id": "eleven_multilingual_v2"})
    out = a.out if a.out.is_absolute() else ROOT / a.out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(mp3)
    print(f"[sonido] voz → {out.relative_to(ROOT)} ({len(a.texto)} caracteres)")


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "ruta":
        print(audio_vigente(args[0]).relative_to(ROOT))
    elif cmd == "creditos":
        c, lim = _creditos()
        print(f"usados {c} de {lim} · quedan {lim - c}")
    else:
        {"generar": cmd_generar, "vigente": cmd_vigente, "catalogo": cmd_catalogo, "buscar": cmd_buscar,
         "voz": cmd_voz}.get(
            cmd, lambda a: sys.exit(__doc__))(args)


if __name__ == "__main__":
    main()
