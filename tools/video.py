#!/usr/bin/env python3
"""Videos cortos de JER (shorts/reels): de la grabación al MP4 listo para redes.

    tools/video.sh ingerir <archivo|carpeta>... --slug AAAA-MM-DD-slug [--tipo culto|evento|tomas] [--vocab "…"]
        Analiza la fuente SIN copiar el original: transcripción con tiempos por palabra (Whisper large-v3
        local), 1 fotograma por segundo, hojas de contacto con su tiempo, silencios, cortes de escena,
        rostros, nitidez, movimiento y volumen por segundo → shorts/fuentes/<slug>/
    tools/video.sh cortes <slug>
        Valida shorts/fuentes/<slug>/cortes.json (lo escribe /jer-clips): ajusta cada entrada y salida a
        la palabra (no corta una sílaba ni deja aire), completa el texto, mide y arma la lámina cortes.jpg
    tools/video.sh armar <slug> <short> [--formato 9x16|4x5|1x1|16x9] [--kit estandar|navidad|…] [--musica <id>]
        Proyecto HyperFrames editable en shorts/<short>/ (recortes con encuadre, transiciones del kit,
        subtítulos palabra por palabra, gancho, insertos, cierre con logo). El sonido sale de la librería
        sonidos/ (/jer-sonido): cama, efecto de transición y firma del kit, o los que pida cortes.json
    tools/video.sh render <short> [--borrador]
        Render HyperFrames → acabado fijo de JER (grano leve + color) y sonido a −14 LUFS → renders/<short>.mp4
    tools/video.sh revisar <short>
        Lámina de revisión (un cuadro cada 1,5 s) + QA: duración, volumen, picos, subtítulos en zona segura
    tools/video.sh portada <short>
        Mejores fotogramas (nítidos, con rostro) cerca de portada.t → shorts/<short>/portada/ para /jer-arte

Los originales (horas de culto) no se copian ni van a git: fuente.json guarda su ruta y su huella.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib
import itertools
import json
import math
import os
import re
import shutil
import statistics
import subprocess
import sys
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import ROOT, asset_path, build_tokens_css, load_tokens

SHORTS = ROOT / "shorts"
FUENTES = SHORTS / "fuentes"
KIT = SHORTS / "_kit"
HF = "0.8.148"                     # versión fija de HyperFrames (la misma de los videos de EVA)
VIDEO_EXT = {".mp4", ".mov", ".m4v", ".mkv", ".webm", ".avi", ".mts"}
FORMATOS = {"9x16": (1080, 1920), "4x5": (1080, 1350), "1x1": (1080, 1080), "16x9": (1920, 1080)}
FPS = 30
PAD = 0.6                          # margen de cada recorte para poder estirarlo en Studio
# Acabado FIJO de JER (el mismo en todos los videos; se cambia aquí y en ningún otro lado):
# contraste y saturación apenas arriba, negros levemente levantados, calidez mínima y grano fino.
LOOK = ("eq=contrast=1.04:saturation=1.06:gamma=0.98,"
        "curves=all='0/0.025 0.5/0.5 1/0.985',"
        "colorbalance=rm=0.015:bm=-0.015,"
        "noise=c0s=7:c0f=t+u:allf=t,"
        "format=yuv420p")
LUFS = -14.0
DUR_MAX = {"reel": 90, "short": 60, "story": 60}


def log(m: str) -> None:
    print(f"[video] {m}", flush=True)


def run(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, check=True, **kw)


def probe(p: Path) -> dict:
    out = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(p)],
                         check=True, capture_output=True, text=True).stdout
    j = json.loads(out)
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in j["streams"] if s["codec_type"] == "audio"), None)
    rot = 0
    if v:
        for sd in v.get("side_data_list", []):
            rot = int(sd.get("rotation", rot) or rot)
        rot = int(v.get("tags", {}).get("rotate", rot) or rot)
    w, h = (v["width"], v["height"]) if v else (0, 0)
    if abs(rot) in (90, 270):
        w, h = h, w
    num, den = (v.get("avg_frame_rate", "0/1") if v else "0/1").split("/")
    return {"duracion": round(float(j["format"]["duration"]), 3), "ancho": w, "alto": h,
            "fps": round(float(num) / float(den), 3) if float(den) else 0, "audio": bool(a),
            "creado": j["format"].get("tags", {}).get("creation_time")}


def huella(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        h.update(f.read(4 << 20))
    return f"{p.stat().st_size}:{h.hexdigest()[:16]}"


def hms(t: float) -> str:
    t = max(0.0, t)
    return f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def fuente_dir(slug: str) -> Path:
    d = FUENTES / slug
    if not (d / "fuente.json").exists():
        sys.exit(f"[video] no existe shorts/fuentes/{slug}/ (corre: tools/video.sh ingerir … --slug {slug})")
    return d


# ---------------------------------------------------------------------------------------- ingerir

def _cuda_reexec() -> None:
    """ctranslate2 abre cuBLAS/cuDNN con dlopen: LD_LIBRARY_PATH tiene que estar al arrancar el proceso."""
    if os.environ.get("_JER_VIDEO_REEXEC"):
        return
    dirs = []
    for mod in ("nvidia.cublas", "nvidia.cudnn"):
        try:
            pkg = importlib.import_module(mod)
        except ImportError:
            continue
        dirs += [str(Path(p) / "lib") for p in getattr(pkg, "__path__", []) if (Path(p) / "lib").is_dir()]
    if dirs:
        env = dict(os.environ, _JER_VIDEO_REEXEC="1")
        env["LD_LIBRARY_PATH"] = ":".join(dirs + [env.get("LD_LIBRARY_PATH", "")]).rstrip(":")
        os.execve(sys.executable, [sys.executable, *sys.argv], env)


def transcribir(wav: Path, vocab: str | None, modelo: str) -> dict:
    from faster_whisper import WhisperModel
    try:
        m, dev = WhisperModel(modelo, device="cuda", compute_type="float16"), "cuda"
    except Exception as e:  # noqa: BLE001 — sin GPU (o tras suspender) sigue en CPU
        log(f"GPU no disponible ({str(e)[:80]}); sigo en CPU")
        m, dev = WhisperModel(modelo, device="cpu", compute_type="int8"), "cpu"
    segs, info = m.transcribe(str(wav), language="es", word_timestamps=True, vad_filter=True,
                              vad_parameters={"min_silence_duration_ms": 500}, beam_size=5,
                              condition_on_previous_text=False, initial_prompt=vocab or None)
    out = []
    for s in segs:
        words = [{"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3), "p": round(w.probability, 2)}
                 for w in (s.words or []) if w.word.strip()]
        out.append({"s": round(s.start, 3), "e": round(s.end, 3), "texto": s.text.strip(), "palabras": words,
                    "no_voz": round(s.no_speech_prob, 2)})
    return {"modelo": modelo, "dispositivo": dev, "idioma": info.language, "segmentos": out}


def marcar_alucinaciones(tr: dict) -> int:
    """Whisper repite frases sobre música o silencio: se marcan (no se borran) para no usarlas en un corte."""
    n, prev = 0, None
    for s in tr["segmentos"]:
        txt = re.sub(r"\W+", " ", s["texto"].lower()).strip()
        conf = statistics.mean(w["p"] for w in s["palabras"]) if s["palabras"] else 0.0
        dudosa = (txt and txt == prev) or conf < 0.3 or (s["no_voz"] > 0.6 and conf < 0.5)
        if dudosa:
            s["dudoso"] = True
            n += 1
        prev = txt
    return n


def silencios(media: Path) -> list[list[float]]:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(media), "-vn", "-af",
                        "silencedetect=noise=-35dB:d=0.6", "-f", "null", "-"], capture_output=True, text=True, check=False)
    out, ini = [], None
    for line in r.stderr.splitlines():
        if m := re.search(r"silence_start: ([\d.]+)", line):
            ini = float(m.group(1))
        elif (m := re.search(r"silence_end: ([\d.]+)", line)) and ini is not None:
            out.append([round(ini, 2), round(float(m.group(1)), 2)])
            ini = None
    return out


def cortes_escena(media: Path) -> list[float]:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(media), "-an", "-vf",
                        "scale=320:-2,select='gt(scene,0.32)',showinfo", "-f", "null", "-"], capture_output=True, text=True, check=False)
    return [round(float(m.group(1)), 2) for m in re.finditer(r"pts_time:([\d.]+)", r.stderr)]


def rms_por_segundo(wav: Path) -> list[float]:
    import numpy as np
    with wave.open(str(wav)) as w:
        sr = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    n = len(x) // sr
    if n == 0:
        return []
    r = np.sqrt((x[: n * sr].reshape(n, sr) ** 2).mean(axis=1) + 1e-12)
    return [round(float(20 * np.log10(v)), 1) for v in r]


def analizar_frames(frames: list[Path]) -> list[dict]:
    """Por segundo: nitidez (varianza del laplaciano), movimiento (diferencia con el anterior) y rostros."""
    import cv2
    det = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    out, prev = [], None
    for f in frames:
        img = cv2.imread(str(f))
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        h, w = g.shape
        nit = float(cv2.Laplacian(g, cv2.CV_64F).var())
        mov = float(cv2.absdiff(g, prev).mean()) if prev is not None and prev.shape == g.shape else 0.0
        caras = det.detectMultiScale(g, scaleFactor=1.15, minNeighbors=6, minSize=(max(14, w // 40),) * 2)
        rost = sorted(([round((x + cw / 2) / w, 3), round((y + ch / 2) / h, 3), round(cw / w, 3)]
                       for x, y, cw, ch in caras), key=lambda c: -c[2])[:4]
        out.append({"nitidez": round(nit, 1), "mov": round(mov, 2), "rostros": rost})
        prev = g
    return out


def hojas(frames: list[Path], destino: Path, prefijo: str, cada: int = 2, por_hoja: int = 60) -> list[str]:
    """Hojas de contacto de 10×6 (un cuadro cada `cada` s) con el tiempo en cada miniatura."""
    from PIL import Image, ImageDraw, ImageFont
    destino.mkdir(parents=True, exist_ok=True)
    sel = frames[::cada]
    try:
        fnt = ImageFont.truetype(str(ROOT / "brand/fonts/Archivo.ttf"), 15)
    except OSError:
        fnt = ImageFont.load_default()
    nombres = []
    for k in range(0, len(sel), por_hoja):
        lote = sel[k:k + por_hoja]
        tw = 240
        im0 = Image.open(lote[0])
        th = round(tw * im0.height / im0.width)
        cols = 10
        filas = math.ceil(len(lote) / cols)
        hoja = Image.new("RGB", (cols * tw, filas * (th + 20)), "#111")
        d = ImageDraw.Draw(hoja)
        for i, f in enumerate(lote):
            t = int(f.stem)
            x, y = (i % cols) * tw, (i // cols) * (th + 20)
            hoja.paste(Image.open(f).convert("RGB").resize((tw - 2, th)), (x + 1, y))
            d.text((x + 4, y + th + 2), hms(t)[:8], fill="#eee", font=fnt)
        n = f"{prefijo}_{int(lote[0].stem):05d}.jpg"
        hoja.save(destino / n, quality=82)
        nombres.append(n)
    return nombres


def transcripcion_md(tr: dict, titulo: str) -> str:
    nota = (f"Whisper {tr['modelo']} ({tr['dispositivo']}), local. Los tiempos son de la toma. "
            "`⚠` = segmento dudoso (repetición, música o baja confianza): no cortar ahí sin escucharlo.")
    lin = [f"# Transcripción — {titulo}", "", nota, ""]
    for s in tr["segmentos"]:                  # una línea por frase (los segmentos de Whisper duran hasta 30 s)
        frase: list[dict] = []
        for i, w in enumerate(s["palabras"]):
            frase.append(w)
            ultima = i + 1 == len(s["palabras"])
            if re.search(r"[.!?…]$", w["w"]) or ultima or (len(frase) > 18 and w["w"].endswith(",")):
                lin.append(f"[{hms(frase[0]['s'])} → {hms(frase[-1]['e'])}]{' ⚠' if s.get('dudoso') else ''} "
                           + " ".join(x["w"] for x in frase))
                frase = []
    return "\n".join(lin) + "\n"


def ingerir(entradas: list[str], slug: str, tipo: str, vocab: str | None, modelo: str, forzar: bool) -> None:
    archivos: list[Path] = []
    for e in entradas:
        p = Path(e).expanduser().resolve()
        if p.is_dir():
            archivos += sorted(q for q in p.iterdir() if q.suffix.lower() in VIDEO_EXT)
        elif p.exists():
            archivos.append(p)
        else:
            sys.exit(f"[video] no existe {p}")
    if not archivos:
        sys.exit("[video] no hay videos en la entrada")
    _cuda_reexec()
    d = FUENTES / slug
    d.mkdir(parents=True, exist_ok=True)
    previo = json.loads((d / "fuente.json").read_text()) if (d / "fuente.json").exists() else {}
    tomas = []
    for i, f in enumerate(archivos, 1):
        tid = f"t{i:02d}"
        td = d / "tomas" / tid
        td.mkdir(parents=True, exist_ok=True)
        meta = probe(f)
        hu = huella(f)
        hecho = any(t["huella"] == hu and t["id"] == tid for t in previo.get("tomas", [])) and \
            (td / "analisis.json").exists() and not forzar
        toma = {"id": tid, "archivo": str(f), "nombre": f.name, "huella": hu, **meta}
        tomas.append(toma)
        if hecho:
            log(f"{tid} {f.name}: ya analizada (--forzar para repetir)")
            continue
        log(f"{tid} {f.name}: {hms(meta['duracion'])} · {meta['ancho']}×{meta['alto']} · {meta['fps']} fps")
        tmp = td / "tmp"
        tmp.mkdir(exist_ok=True)
        wav = tmp / "audio.wav"
        fr = td / "frames"
        if fr.exists():
            shutil.rmtree(fr)
        fr.mkdir()
        run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-map", "0:v:0", "-vf", "fps=1,scale=480:-2",
             "-q:v", "4", "-start_number", "0", str(fr / "%05d.jpg")])
        frames = sorted(fr.glob("*.jpg"))
        tr = {"modelo": None, "dispositivo": None, "segmentos": []}
        rms: list[float] = []
        sil: list = []
        if meta["audio"]:
            run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-vn", "-ac", "1", "-ar", "16000", str(wav)])
            rms = rms_por_segundo(wav)
            sil = silencios(wav)
            if tipo != "tomas" or max(rms or [-90]) > -40:
                log(f"{tid}: transcribiendo ({modelo})…")
                tr = transcribir(wav, vocab, modelo)
                n = marcar_alucinaciones(tr)
                log(f"{tid}: {len(tr['segmentos'])} segmentos, {sum(len(s['palabras']) for s in tr['segmentos'])} "
                    f"palabras{f', {n} dudosos' if n else ''}")
        log(f"{tid}: analizando {len(frames)} fotogramas…")
        por_seg = analizar_frames(frames)
        for k, m in enumerate(por_seg):
            m["t"] = k
            m["db"] = rms[k] if k < len(rms) else None
        escenas = cortes_escena(f)
        (td / "transcripcion.json").write_text(json.dumps(tr, ensure_ascii=False, indent=1))
        (td / "transcripcion.md").write_text(transcripcion_md(tr, f"{slug} · {tid} ({f.name})"))
        (td / "analisis.json").write_text(json.dumps(
            {"silencios": sil, "escenas": escenas, "por_segundo": por_seg}, ensure_ascii=False))
        hojas(frames, d / "hojas", tid)
        shutil.rmtree(tmp, ignore_errors=True)
    fuente = {"slug": slug, "tipo": tipo, "analizado": dt.datetime.now().isoformat(timespec="seconds"),
              "tomas": tomas}
    (d / "fuente.json").write_text(json.dumps(fuente, ensure_ascii=False, indent=2) + "\n")
    resumen(d, fuente)


def resumen(d: Path, fuente: dict) -> None:
    """LEEME.md: lo que /jer-clips lee primero (tomas, duración, voz, momentos con rostro, hojas)."""
    lin = [f"# Fuente {fuente['slug']} ({fuente['tipo']})", "",
           "| toma | archivo | duración | formato | voz | rostros | hojas |", "|---|---|---|---|---|---|---|"]
    for t in fuente["tomas"]:
        td = d / "tomas" / t["id"]
        an = json.loads((td / "analisis.json").read_text())
        tr = json.loads((td / "transcripcion.json").read_text())
        pal = sum(len(s["palabras"]) for s in tr["segmentos"])
        con = sum(1 for s in an["por_segundo"] if s["rostros"])
        hj = sorted(p.name for p in (d / "hojas").glob(f"{t['id']}_*.jpg"))
        lin.append(f"| {t['id']} | {t['nombre']} | {hms(t['duracion'])[:8]} | {t['ancho']}×{t['alto']} | "
                   f"{pal} palabras | {round(100 * con / max(1, len(an['por_segundo'])))} % del tiempo | "
                   f"{len(hj)} ({hj[0] if hj else '—'}…) |")
    lin += ["", "Leer: `tomas/<id>/transcripcion.md` (texto con tiempos) y `hojas/<id>_<s>.jpg` (un cuadro cada 2 s).",
            ("Datos por segundo (nitidez, movimiento, rostros [x, y, ancho] en 0–1, volumen en dB): "
             "`tomas/<id>/analisis.json`. Tiempos de palabra: `tomas/<id>/transcripcion.json`."), ""]
    (d / "LEEME.md").write_text("\n".join(lin))
    log(f"listo → shorts/fuentes/{fuente['slug']}/LEEME.md")


# ---------------------------------------------------------------------------------------- cortes

def palabras_toma(d: Path, tid: str) -> list[dict]:
    tr = json.loads((d / "tomas" / tid / "transcripcion.json").read_text())
    return [w for s in tr["segmentos"] if not s.get("dudoso") for w in s["palabras"]]


PASO_VOZ = 0.01                    # ventana del medidor de voz (10 ms)


def nivel_voz(src: Path, a: float, b: float) -> list[float]:
    """dB por ventana de 10 ms en la banda de la voz (150 Hz–5 kHz), desde `a` hasta `b`."""
    import numpy as np
    a = max(0.0, a)
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", str(src), "-vn",
                        "-ac", "1", "-ar", "16000", "-af", "highpass=f=150,lowpass=f=5000", "-f", "s16le", "-"],
                       capture_output=True, check=False)
    x = np.frombuffer(r.stdout, dtype=np.int16).astype(np.float32) / 32768
    n = int(len(x) // 160)
    if not n:
        return []
    rms = np.sqrt((x[: n * 160].reshape(n, 160) ** 2).mean(axis=1) + 1e-10)
    return [float(v) for v in 20 * np.log10(rms)]


def borde_voz(src: Path, t: float, tope: float) -> tuple[float, float | None] | None:
    """Dónde termina de verdad la voz cerca del final `t` que da Whisper, y dónde vuelve después.

    Whisper cierra la última palabra de una frase antes de tiempo («futuro» 847,03–847,69, y la «ro»
    suena hasta 848,0) y pega la palabra siguiente a ese final aunque haya una pausa: cortar en sus tiempos
    se come la última sílaba. Aquí se mide el audio: el borde es el primer tramo de ≥ 60 ms 22 dB por
    debajo de la voz. Sin pausa (habla corrida) → el valle más hondo en los 350 ms siguientes.
    """
    a0 = max(0.0, t - 0.5)
    db = nivel_voz(src, a0, max(t + 0.05, tope))
    i_t = round((t - a0) / PASO_VOZ)
    if len(db) < i_t + 5 or i_t < 10:
        return None
    voz = sorted(db[max(0, i_t - 50):i_t])
    ref = voz[int(len(voz) * 0.9)]
    racha = 0
    for i in range(max(0, i_t - 5), len(db)):
        racha = racha + 1 if db[i] < ref - 22 else 0
        if racha >= 6:
            k = i - 5
            vuelve = next((a0 + j * PASO_VOZ for j in range(i, len(db)) if db[j] > ref - 16), None)
            return round(a0 + k * PASO_VOZ, 3), (round(vuelve, 3) if vuelve is not None else None)
    k = min(range(i_t, min(len(db), i_t + 35)), key=lambda j: db[j])
    return round(a0 + k * PASO_VOZ, 3), None


def ajustar(seg: dict, pal: list[dict], dur: float, src: Path | None = None) -> list[str]:
    """Entrada y salida a la palabra: nunca media sílaba, poco aire antes y un respiro después.

    Los tiempos de Whisper eligen QUÉ palabras entran; la SALIDA exacta sale del audio (`borde_voz`): Whisper
    cierra la última palabra antes de tiempo y el corte se comía su última sílaba («futu…»).
    """
    av = []
    a, b = float(seg["in"]), float(seg["out"])
    if pal and seg.get("ajustar", True):
        dentro = [w for w in pal if w["e"] > a + 0.05 and w["s"] < b - 0.05]
        if dentro:
            i0, i1 = pal.index(dentro[0]), pal.index(dentro[-1])
            na = dentro[0]["s"] - 0.12
            if i0 > 0:
                na = max(na, pal[i0 - 1]["e"] + 0.03)
            nb = dentro[-1]["e"] + 0.22
            if i1 + 1 < len(pal):
                nb = min(nb, pal[i1 + 1]["s"] - 0.03)
            if src and src.exists():
                # Fin: hasta donde de verdad calla (nunca más allá del final de la palabra siguiente).
                sig = pal[i1 + 1] if i1 + 1 < len(pal) else None
                tope = min(dentro[-1]["e"] + 0.9, sig["e"] - 0.1) if sig else dentro[-1]["e"] + 0.9
                if r := borde_voz(src, dentro[-1]["e"], tope):
                    fv, vuelve = r
                    nb = max(dentro[-1]["e"] - 0.1, fv + 0.12)     # un respiro tras la última sílaba
                    if vuelve is not None and vuelve > fv:
                        nb = min(nb, max(fv + 0.02, vuelve - 0.04))  # sin la primera sílaba de lo que sigue
            if src and src.exists():
                # Entrada en silencio: Whisper a veces ubica una palabra donde no suena nada (la compuerta de la
                # consola deja silencio digital en las pausas). La entrada va a donde de verdad empieza la voz.
                db = nivel_voz(src, na, min(nb, na + 6))
                if len(db) > 60:
                    ref = sorted(db)[int(len(db) * 0.9)]
                    mudo = [v < ref - 30 for v in db]
                    # el silencio puede venir tras la cola de la palabra anterior (≤ 0,4 s)
                    k0 = next((k for k in range(min(40, len(db))) if all(mudo[k:k + 50])), None)
                    on = 0.0
                    if k0 is not None:
                        on = next((k for k in range(k0, len(db)) if db[k] > ref - 20), 0) * PASO_VOZ
                    if on > 0.5:
                        av.append(f"entrada en silencio: {on:.1f} s mudos; movida a la voz (las palabras que Whisper "
                                  "puso ahí se reubican en los subtítulos: `reubicar`)")
                        na = na + on - 0.1
                        # Las palabras que Whisper puso en ese silencio suenan después: `armar` las reubica.
                        if huerf := [w["w"] for w in dentro if w["e"] <= na + 0.08]:
                            seg["reubicar"] = huerf
            for nom, v0, v1 in (("entrada", a, na), ("salida", b, nb)):
                if abs(v1 - v0) > 0.6:
                    av.append(f"{nom} movida {v1 - v0:+.2f} s (revisar que sea la frase pensada)")
            a, b = na, nb
            seg["texto"] = " ".join(w["w"] for w in dentro)
    seg["in"], seg["out"] = round(max(0.0, a), 2), round(min(dur, b), 2)
    if seg["out"] - seg["in"] < 0.8:
        av.append("segmento de menos de 0,8 s")
    return av


def leer_cortes(d: Path) -> dict:
    f = d / "cortes.json"
    if not f.exists():
        sys.exit(f"[video] falta {f.relative_to(ROOT)} (lo escribe /jer-clips)")
    return json.loads(f.read_text())


def cortes(slug: str) -> None:
    d = fuente_dir(slug)
    fuente = json.loads((d / "fuente.json").read_text())
    tomas = {t["id"]: t for t in fuente["tomas"]}
    c = leer_cortes(d)
    nota = ("Tiempos ajustados a la palabra por `tools/video.sh cortes`. "
            "Elegir, descartar o pedir cambios aquí; luego `tools/video.sh armar`.")
    md = [f"# Cortes propuestos — {slug}", "", nota, ""]
    total_av = 0
    for sh in c["shorts"]:
        av, dur = [], 0.0
        for seg in sh["segmentos"]:
            tid = seg.get("toma", "t01")
            if tid not in tomas:
                sys.exit(f"[video] {sh['id']}: la toma «{tid}» no existe en la fuente")
            av += [f"{tid} {hms(seg['in'])[:8]}: {a}" for a in ajustar(seg, palabras_toma(d, tid), tomas[tid]["duracion"],
                                                                     Path(tomas[tid]["archivo"]))]
            dur += seg["out"] - seg["in"]
        sh["duracion"] = round(dur, 1)
        tope = DUR_MAX.get(sh.get("tipo", "reel"), 90)
        if dur > tope:
            av.append(f"dura {dur:.0f} s (> {tope} s para {sh.get('tipo', 'reel')})")
        if not sh.get("gancho"):
            av.append("sin gancho (la frase de los primeros 2 s)")
        con = sh.get("consentimiento") or {}
        if not isinstance(con, dict):
            av.append("consentimiento debe ser un objeto {persona: si|no|pendiente|de_espaldas}")
            con = {}
        for per in sh.get("personas", []):
            v = con.get(per, "pendiente")
            if per not in ("predicador", "pastor", "alabanza") and v not in ("si", "de_espaldas"):
                av.append(f"«{per}»: consentimiento {v} → se arma pero NO se publica (/jer-foto, regla 4)")
        sh["avisos"] = av
        total_av += len(av)
        md += [f"## {sh['id']} — {sh.get('titulo', '')} ({dur:.0f} s)", "",
               f"**Gancho:** {sh.get('gancho', '—')}  ", f"**Por qué:** {sh.get('por_que', '—')}  ",
               f"**Portada:** {sh.get('portada', {}).get('titulo', '—')}", ""]
        for k, seg in enumerate(sh["segmentos"], 1):
            md.append(f"{k}. `{seg.get('toma', 't01')}` {hms(seg['in'])} → {hms(seg['out'])} "
                      f"({seg['out'] - seg['in']:.1f} s): «{seg.get('texto', '(sin voz)')}»")
        md += [""] + [f"- ⚠ {a}" for a in av] + [""]
    (d / "cortes.json").write_text(json.dumps(c, ensure_ascii=False, indent=2) + "\n")
    (d / "cortes.md").write_text("\n".join(md))
    lamina_cortes(d, c, tomas)
    for sh in c["shorts"]:
        log(f"{sh['id']}: {sh['duracion']} s · {len(sh['segmentos'])} segmentos"
            + "".join(f"\n        ⚠ {a}" for a in sh["avisos"]))
    log(f"cortes.md + cortes.jpg en shorts/fuentes/{slug}/ ({total_av} avisos)")


def lamina_cortes(d: Path, c: dict, tomas: dict) -> None:
    """Una fila por short: entrada y salida de cada segmento, con su tiempo."""
    from PIL import Image, ImageDraw, ImageFont
    fnt = ImageFont.truetype(str(ROOT / "brand/fonts/Archivo.ttf"), 16)
    filas = []
    for sh in c["shorts"]:
        cel = []
        for seg in sh["segmentos"]:
            for t in (seg["in"] + 0.3, seg["out"] - 0.3):
                f = d / "tomas" / seg.get("toma", "t01") / "frames" / f"{int(t):05d}.jpg"
                if f.exists():
                    cel.append((Image.open(f).convert("RGB"), f"{seg.get('toma', 't01')} {hms(t)[:8]}"))
        filas.append((sh, cel[:12]))
    tw, th = 200, 113
    W = 12 * tw
    H = sum(th + 48 for _ in filas)
    im = Image.new("RGB", (W, max(H, 10)), "#141110")
    dr = ImageDraw.Draw(im)
    y = 0
    for sh, cel in filas:
        dr.text((6, y + 4), f"{sh['id']} · {sh.get('duracion', 0)} s · {sh.get('titulo', '')}", fill="#e2a33c", font=fnt)
        for i, (img, lab) in enumerate(cel):
            r = img.copy()
            r.thumbnail((tw - 4, th))
            im.paste(r, (i * tw + 2, y + 26))
            dr.text((i * tw + 4, y + 26 + th - 18), lab, fill="#fff", font=fnt)
        y += th + 48
    im.save(d / "cortes.jpg", quality=85)


# ---------------------------------------------------------------------------------------- armar

def tokens_de(campana: str | None) -> tuple[Path, dict]:
    p = ROOT / "series" / campana / "tokens.json" if campana else None
    p = p if p and p.exists() else ROOT / "brand/tokens.json"
    return p, load_tokens(p)


def kit_de(nombre: str | None, campana: str | None, tok: dict) -> dict:
    """Kit de transiciones: explícito > tokens.video.kit de la campaña/serie > estándar."""
    k = nombre or (tok.get("video") or {}).get("kit") or ("navidad" if campana and "navidad" in campana else "estandar")
    kits = json.loads((KIT / "kits.json").read_text())
    if k not in kits:
        sys.exit(f"[video] kit «{k}» no existe en shorts/_kit/kits.json ({', '.join(kits)})")
    return {"nombre": k, **kits[k]}


SONIDOS = ROOT / "sonidos"


def sonido(ref: str | None) -> tuple[Path, dict] | None:
    """`sonido:<tipo>/<slug>` o `<tipo>/<slug>` → (audio vigente, ficha); una ruta a un archivo también vale."""
    if not ref:
        return None
    ident = ref.removeprefix("sonido:")
    m = SONIDOS / ident / "meta.json"
    if m.exists():
        meta = json.loads(m.read_text())
        v = next(x for x in meta["versiones"] if x["v"] == meta["actual"])
        return SONIDOS / ident / f"v{v['v']}" / v["archivo"], {**meta["ficha"], "loop": meta.get("loop"), "id": ident}
    if Path(ref).exists():
        return Path(ref), {"id": Path(ref).stem}
    log(f"AVISO: el sonido «{ref}» no está en sonidos/ (tools/sonido.sh buscar) → se arma sin él")
    return None


def copiar_sonido(s: tuple[Path, dict], destino: Path, dur_min: float = 0.0) -> str:
    """Copia el audio al proyecto. Si es más corto que el tramo que cubre, lo repite (los loops no tienen costura)."""
    src, f = s
    nombre = f["id"].replace("/", "-") + src.suffix
    out = destino / nombre
    if dur_min and float(probe(src).get("duracion", 0) or 0) < dur_min:
        out = out.with_suffix(".wav")
        run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "-1", "-i", str(src), "-t", f"{dur_min + 0.5:.2f}",
             "-c:a", "pcm_s16le", str(out)])
    else:
        shutil.copy2(src, out)
    return f"assets/audio/{out.name}"


def encuadre_x(d: Path, seg: dict, ratio_dst: float, ratio_src: float) -> float:
    """Centro horizontal del recorte: el rostro más grande y estable del segmento, si no el centro."""
    e = seg.get("encuadre", "auto")
    if isinstance(e, (int, float)):
        return float(e)
    if e == "centro" or ratio_dst >= ratio_src:
        return 0.5
    an = json.loads((d / "tomas" / seg.get("toma", "t01") / "analisis.json").read_text())["por_segundo"]
    xs = [s["rostros"][0][0] for s in an[int(seg["in"]):int(seg["out"]) + 1] if s["rostros"]]
    return round(statistics.median(xs), 3) if len(xs) >= 2 else 0.5


def seguir(src: Path, a: float, b: float, ratio_crop: float, fps: int = 5) -> list[tuple[float, float]]:
    """Cámara virtual que sigue al predicador dentro del tramo [a, b] del original: (t desde a, centro x 0–1).

    Las grabaciones de culto son en vivo y con varias cámaras: el plano cambia DENTRO de un segmento. Por eso:
    detecta los cortes de cámara (histograma), busca la cara cuadro a cuadro (frontal y de perfil, a 5 fps), si no
    hay cara usa el centro de lo que se mueve, y entre cortes mueve el encuadre suave con zona muerta (no persigue
    cada gesto). En un corte salta, como haría un camarógrafo."""
    import cv2
    import numpy as np
    pr = probe(src)
    sw, sh = pr["ancho"], pr["alto"]
    escala = min(1.0, 960 / max(1, sw))
    w, h = int(sw * escala) // 2 * 2, int(sh * escala) // 2 * 2
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", str(src), "-vf",
                          f"fps={fps},scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                         capture_output=True, check=True).stdout
    n = len(raw) // (w * h * 3)
    frames = np.frombuffer(raw[: n * w * h * 3], np.uint8).reshape(n, h, w, 3)
    base = cv2.data.haarcascades
    frontal = cv2.CascadeClassifier(base + "haarcascade_frontalface_default.xml")
    perfil = cv2.CascadeClassifier(base + "haarcascade_profileface.xml")
    mitad = ratio_crop * sh / sw / 2                     # medio ancho del recorte, en fracción del ancho original
    obs, cortes_t, prev_h, prev_g = [], [0.0], None, None
    for i, f in enumerate(frames):
        t = i / fps
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        hsv = cv2.calcHist([cv2.cvtColor(f, cv2.COLOR_BGR2HSV)], [0, 1], None, [32, 32], [0, 180, 0, 256])
        cv2.normalize(hsv, hsv)
        corte = prev_h is not None and cv2.compareHist(prev_h, hsv, cv2.HISTCMP_CORREL) < 0.55
        if corte:
            cortes_t.append(t)
        mn = max(14, w // 40)
        caras = [(x + cw / 2, cw) for x, y, cw, ch in frontal.detectMultiScale(g, 1.1, 5, minSize=(mn, mn))]
        caras += [(x + cw / 2, cw) for x, y, cw, ch in perfil.detectMultiScale(g, 1.1, 5, minSize=(mn, mn))]
        caras += [(w - (x + cw / 2), cw) for x, y, cw, ch in perfil.detectMultiScale(cv2.flip(g, 1), 1.1, 5,
                                                                                   minSize=(mn, mn))]
        x = None
        if caras:
            x = max(caras, key=lambda c: c[1])[0] / w
        elif prev_g is not None and not corte:
            d = cv2.absdiff(g, prev_g)
            d = (d > 25).astype(np.float32)
            col = d.sum(axis=0)
            if col.sum() > 0.002 * w * h:
                x = float((col * np.arange(w)).sum() / col.sum()) / w
        obs.append((t, x))
        prev_h, prev_g = hsv, g
    cortes_t.append(len(frames) / fps + 1)
    tray: list[tuple[float, float]] = []
    for c0, c1 in itertools.pairwise(cortes_t):
        tramo = [(t, x) for t, x in obs if c0 <= t < c1]
        xs = [x for _, x in tramo if x is not None]
        if not xs:
            tray += [(t, 0.5) for t, _ in tramo]
            continue
        cur = statistics.median(xs[:3])
        objetivo = cur
        for t, x in tramo:
            if x is not None:
                objetivo = x
            # Zona muerta: mientras el rostro quede en el tercio central del recorte, la cámara no se mueve.
            if abs(objetivo - cur) > mitad * 0.33:
                cur += (objetivo - cur) * 0.18
            tray.append((t, cur))
    return [(t, min(max(x, mitad), 1 - mitad)) for t, x in tray]


# Limpieza de la voz del culto (por segmento, antes del montaje). La grabación típica de JER sale de la consola
# del salón: con compuerta (silencio digital entre frases), retumbe grave (golpes al micrófono, bajo de la banda),
# algo de «caja» en 200–300 Hz y picos que llegan a recortar. Los perfiles son conservadores: una voz limpia que
# suena natural vale más que una sin ruido que suena a robot.
VOZ = {
    "natural": "highpass=f=70",
    "limpia": ("highpass=f=85:poles=2,afftdn=nr=8:nf=-55:tn=1,"
               "equalizer=f=250:t=q:w=1.2:g=-2.5,equalizer=f=3200:t=q:w=1.4:g=2,deesser=i=0.35,"
               "acompressor=threshold=0.1:ratio=3:attack=8:release=160:makeup=1.6"),
    "fuerte": ("highpass=f=100:poles=2,afftdn=nr=14:nf=-48:tn=1,"
               "equalizer=f=250:t=q:w=1.2:g=-3.5,equalizer=f=3200:t=q:w=1.4:g=3,deesser=i=0.5,"
               "acompressor=threshold=0.08:ratio=4:attack=6:release=140:makeup=2"),
}


def recorta_picos(src: Path, a: float, b: float) -> bool:
    """¿El original llega a 0 dBFS en ese tramo? Entonces se reconstruyen los picos (adeclip) antes de limpiar."""
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", str(src),
                        "-vn", "-af", "astats=measure_perchannel=none", "-f", "null", "-"],
                       capture_output=True, text=True, check=False).stderr
    m = re.findall(r"Peak level dB:\s+(-?[\d.]+)", e)
    return bool(m) and float(m[-1]) > -0.3


def recortar(src: Path, meta: dict, a: float, b: float, cx: float, zoom: float, W: int, H: int, out: Path,
             voz: str = "limpia", tray: list[tuple[float, float]] | None = None) -> None:
    sw, sh = meta["ancho"], meta["alto"]
    r = W / H
    if sw / sh > r:
        ch = sh / zoom
        cw = ch * r
    else:
        cw = sw / zoom
        ch = cw / r
    x = min(max(cx * sw - cw / 2, 0), sw - cw)
    y = (sh - ch) / 2
    vf = f"crop={int(cw) // 2 * 2}:{int(ch) // 2 * 2}:{int(x)}:{int(y)},scale={W}:{H}:flags=lanczos,fps={FPS},setsar=1"
    if tray:                                      # cámara virtual: un comando de crop por cuadro (sendcmd)
        cmds = out.with_suffix(".encuadre.txt")
        lineas, k = [], 0
        for fr in range(int((b - a) * FPS) + 2):
            t = fr / FPS
            while k + 1 < len(tray) and tray[k + 1][0] <= t:
                k += 1
            t0, x0 = tray[k]
            t1, x1 = tray[min(k + 1, len(tray) - 1)]
            xc = x0 if t1 - t0 < 1e-3 else x0 + (x1 - x0) * min(1.0, (t - t0) / (t1 - t0))
            px = int(min(max(xc * sw - cw / 2, 0), sw - cw))
            lineas.append(f"{t:.4f} crop x {px};")
        cmds.write_text("\n".join(lineas) + "\n")
        vf = f"sendcmd=f='{cmds}',{vf}"
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", str(src), "-vf", vf,
           "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-g", "15"]
    if meta["audio"]:
        af = VOZ[voz]
        if voz != "natural" and recorta_picos(src, a, b):
            af = "adeclip," + af
        cmd += ["-af", af, "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]
    else:
        cmd += ["-an"]
    run(cmd + ["-movflags", "+faststart", str(out)])


def agrupar(pal: list[dict], maxp: int = 4) -> list[list[dict]]:
    """Grupos de 2–4 palabras: corta en pausa ≥ 0,25 s, en puntuación o al llegar al tope."""
    grupos, g = [], []
    for i, w in enumerate(pal):
        g.append(w)
        fin = re.search(r"[.,;:!?¿¡…]$", w["w"])
        pausa = i + 1 < len(pal) and pal[i + 1]["s"] - w["e"] >= 0.25
        if len(g) >= maxp or fin or pausa or i + 1 == len(pal):
            grupos.append(g)
            g = []
    out: list[list[dict]] = []
    for g in grupos:                      # una palabra suelta se une al grupo anterior si cabe
        if out and len(g) == 1 and len(out[-1]) < maxp and g[0]["s"] - out[-1][-1]["e"] < 0.25:
            out[-1] += g
        else:
            out.append(g)
    return out


def corregir(pal: list[dict], correcciones: list[list[str]]) -> None:
    """Errores de Whisper en los subtítulos: [«frase oída», «frase correcta»].
    Se buscan en orden en las palabras del short (sin mayúsculas ni puntuación) y se reemplaza el texto. Con el
    mismo número de palabras cada una conserva su tiempo; si cambia (Whisper perdió, juntó o desubicó una palabra)
    el tiempo del tramo se reparte entre las palabras nuevas según su largo."""
    def norm(x: str) -> str:
        return re.sub(r"[^\wáéíóúüñ]", "", x.lower())
    for mal, bien in correcciones:
        a, b = mal.split(), bien.split()
        hits, i = 0, 0
        while i <= len(pal) - len(a):
            tramo = pal[i:i + len(a)]
            if [norm(w["w"]) for w in tramo] != [norm(x) for x in a]:
                i += 1
                continue
            punt = re.search(r"[.,;:!?…]+$", tramo[-1]["w"])
            if len(a) == len(b):
                for w, nuevo in zip(tramo, b):
                    pw = re.search(r"[.,;:!?…]+$", w["w"])
                    w["w"] = nuevo + (pw.group(0) if pw and not re.search(r"[.,;:!?…]$", nuevo) else "")
            else:
                s0, e0 = tramo[0]["s"], tramo[-1]["e"]
                pesos = [len(x) + 2 for x in b]
                nuevas, t = [], s0
                for x, peso in zip(b, pesos):
                    d = (e0 - s0) * peso / sum(pesos)
                    nuevas.append({"w": x, "s": round(t, 3), "e": round(t + d, 3)})
                    t += d
                if punt and not re.search(r"[.,;:!?…]$", nuevas[-1]["w"]):
                    nuevas[-1]["w"] += punt.group(0)
                pal[i:i + len(a)] = nuevas
            hits += 1
            i += len(b)
        if not hits:
            log(f"AVISO: corrección «{mal}» no aparece en los subtítulos")


def esc(t: str) -> str:
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def armar(slug: str, sid: str, formato: str, kit_nombre: str | None, musica: str | None) -> Path:
    d = fuente_dir(slug)
    fuente = json.loads((d / "fuente.json").read_text())
    tomas = {t["id"]: t for t in fuente["tomas"]}
    c = leer_cortes(d)
    sh = next((s for s in c["shorts"] if s["id"] == sid), None)
    if not sh:
        sys.exit(f"[video] no hay un short «{sid}» en cortes.json ({', '.join(s['id'] for s in c['shorts'])})")
    if "duracion" not in sh:
        sys.exit("[video] cortes.json sin validar: corre primero tools/video.sh cortes " + slug)
    W, H = FORMATOS[formato]
    campana = sh.get("campana") or c.get("campana")
    tokp, tok = tokens_de(sh.get("tokens") or campana)
    kit = kit_de(kit_nombre or sh.get("kit"), campana, tok)
    p = SHORTS / (sid if formato == "9x16" else f"{sid}-{formato}")
    for sub in ("assets/clips", "assets/fonts", "assets/audio", "compositions", "renders"):
        (p / sub).mkdir(parents=True, exist_ok=True)

    # 1. Recortes: cada segmento con PAD de margen, encuadrado al formato.
    clips, t, pal_short = [], 0.0, []
    trans = kit["transicion"]
    for k, seg in enumerate(sh["segmentos"], 1):
        toma = tomas[seg.get("toma", "t01")]
        src = Path(toma["archivo"])
        if not src.exists():
            sys.exit(f"[video] el original de {toma['id']} ya no está en {src} (¿se movió?)")
        a, b = seg["in"], seg["out"]
        pa, pb = min(PAD, a), min(PAD, toma["duracion"] - b)
        cx = encuadre_x(d, seg, W / H, toma["ancho"] / max(1, toma["alto"]))
        zoom = float(seg.get("zoom", 1.0))
        seguir_ok = seg.get("encuadre", "auto") == "auto" and W / H < toma["ancho"] / max(1, toma["alto"])
        f = p / "assets/clips" / f"s{k:02d}.mp4"
        voz = seg.get("voz") or sh.get("voz") or "limpia"
        if voz not in VOZ:
            sys.exit(f"[video] voz «{voz}» (válidas: {', '.join(VOZ)})")
        firma = f"{toma['huella']}|{a - pa:.3f}|{b + pb:.3f}|{cx}|{zoom}|{W}x{H}|{VOZ[voz]}|seguir={seguir_ok}|v2"
        marca = f.with_suffix(".firma")
        if not (f.exists() and marca.exists() and marca.read_text() == firma):
            tray = seguir(src, a - pa, b + pb, (W / H) / zoom) if seguir_ok else None
            mov = f"sigue al rostro {min(x for _, x in tray):.2f}–{max(x for _, x in tray):.2f}" if tray else f"x={cx}"
            log(f"recorte s{k:02d}: {toma['id']} {hms(a)} → {hms(b)} · encuadre {mov} · zoom {zoom}")
            recortar(src, toma, a - pa, b + pb, cx, zoom, W, H, f, voz, tray)
            marca.write_text(firma)
        dur = b - a
        solape = 0.0 if k == 1 else float(seg.get("transicion_dur", trans.get("dur", 0)))
        if seg.get("transicion", trans["tipo"]) == "corte":
            solape = 0.0
        t0 = max(0.0, t - solape)
        clips.append({"id": f"s{k:02d}", "src": f"assets/clips/s{k:02d}.mp4", "start": round(t0, 3),
                      "dur": round(dur, 3), "media_start": round(pa, 3), "audio": toma["audio"],
                      "transicion": "entrada" if k == 1 else seg.get("transicion", trans["tipo"]),
                      "solape": solape, "punch": seg.get("punch")})
        pal_seg = []
        for w in palabras_toma(d, toma["id"]):
            # Whisper corre los bordes: entra toda palabra que se pise con el tramo (recortada a él).
            if w["e"] > a + 0.08 and w["s"] < b - 0.08:
                ws, we = max(w["s"], a), min(w["e"], b)
                pal_seg.append({"w": w["w"], "s": round(t0 + ws - a, 3), "e": round(t0 + we - a, 3)})
        if (huerf := seg.get("reubicar")) and pal_seg:
            # Palabras que Whisper ubicó en el silencio de antes (`ajustar`): comparten el tiempo de la primera.
            nuevas = [*huerf, pal_seg[0]["w"]]
            s0, e0 = min(pal_seg[0]["s"], t0 + 0.1), pal_seg[0]["e"]
            pesos = [len(x) + 2 for x in nuevas]
            tt, rep = s0, []
            for x, peso in zip(nuevas, pesos):
                dd = (e0 - s0) * peso / sum(pesos)
                rep.append({"w": x, "s": round(tt, 3), "e": round(tt + dd, 3)})
                tt += dd
            pal_seg[:1] = rep
        # La salida medida en el audio pasa del final de Whisper y alcanza la palabra que él pegó detrás
        # («futuro tu…»): no suena, así que el segmento muestra solo las palabras de su `texto` (lo fija `cortes`).
        if (n := len(str(seg.get("texto", "")).split())) and len(pal_seg) > n:
            pal_seg = pal_seg[:n]
        pal_short += pal_seg
        t = t0 + dur
    corregir(pal_short, sh.get("correcciones", []))
    fin_video = round(t, 3)
    # El cierre es de la campaña: tokens → video.cierre (lema, fondo, objetos, firma). Sin campaña, el de la marca.
    vtok = tok.get("video") or {}
    cfg_cierre = {"lema": "Mi casa, mi familia", **(vtok.get("cierre") or {})}
    cierre = float(cfg_cierre.get("dur") or kit.get("cierre", 2.4))
    total = round(fin_video + cierre, 3)

    # 2. Tokens, fuentes y logo dentro del proyecto (HyperFrames no lee fuera de su carpeta).
    css_tok = p / "assets/tokens.css"
    build_tokens_css(tokp, css_tok)
    css = css_tok.read_text()
    for m in set(re.findall(r'url\("/brand/fonts/([^"]+)"\)', css)):
        shutil.copy2(ROOT / "brand/fonts" / m, p / "assets/fonts" / m)
    css_tok.write_text(css.replace('url("/brand/fonts/', 'url("fonts/'))
    shutil.copy2(ROOT / "brand/logo/jer.svg", p / "assets/jer.svg")

    # 3. Sonido (librería sonidos/): cama, ambiente, efecto de transición, firma del cierre y efectos sueltos.
    #    Orden: --musica > cortes.json (musica/ambiente/sonidos; null = sin) > kit.audio.
    ka = kit.get("audio", {})
    adir = p / "assets/audio"
    for viejo in adir.glob("*"):
        viejo.unlink()
    audio = {"cama": None, "ambiente": None, "transicion": None, "firma": None, "sueltos": []}
    ref_cama = musica or (sh["musica"] if "musica" in sh else vtok.get("cama") or ka.get("cama"))
    if s_cama := sonido(ref_cama):
        audio["cama"] = {"src": copiar_sonido(s_cama, adir, total), "vol": float(
            sh.get("musica_vol") or kit.get("cama_vol") or s_cama[1].get("volumen") or 0.12), "id": s_cama[1]["id"]}
    if s_amb := sonido(sh.get("ambiente")):
        audio["ambiente"] = {"src": copiar_sonido(s_amb, adir, fin_video), "vol": float(
            sh.get("ambiente_vol") or s_amb[1].get("volumen") or 0.3), "id": s_amb[1]["id"]}
    if kit.get("sfx", True) and (s_tr := sonido(ka.get("transicion"))):
        audio["transicion"] = {"src": copiar_sonido(s_tr, adir), "vol": float(kit.get("sfx_vol", 0.3))}
    if s_fi := sonido(sh.get("firma", cfg_cierre.get("firma") or ka.get("firma"))):
        audio["firma"] = {"src": copiar_sonido(s_fi, adir), "vol": float(s_fi[1].get("volumen") or 0.5)}
    for k, x in enumerate(sh.get("sonidos", []), 1):
        if s_x := sonido(x.get("id")):
            audio["sueltos"].append({"src": copiar_sonido(s_x, adir), "t": float(x["t"]), "n": k,
                                     "vol": float(x.get("vol") or s_x[1].get("volumen") or 0.35)})

    # Fondo y objetos del cierre: la versión vigente de la librería, copiada al proyecto.
    cdir = p / "assets/cierre"
    shutil.rmtree(cdir, ignore_errors=True)
    cdir.mkdir(parents=True)
    cierre_d = {"lema": cfg_cierre.get("lema") or "", "fondo": None, "objetos": []}
    if str(cfg_cierre.get("fondo", "")).startswith("asset:"):
        f, _ = asset_path(cfg_cierre["fondo"])
        shutil.copy2(f, cdir / f"fondo{f.suffix}")
        cierre_d["fondo"] = f"assets/cierre/fondo{f.suffix}"
    for k, ob in enumerate(cfg_cierre.get("objetos", []), 1):
        f, ficha = asset_path(ob["src"])
        shutil.copy2(f, cdir / f"o{k}{f.suffix}")
        cierre_d["objetos"].append({**ob, "src": f"assets/cierre/o{k}{f.suffix}",
                                    "mov": ob.get("mov") or ficha.get("anclaje") or "flota"})

    # 4. Composiciones.
    datos = {"short": sid, "formato": formato, "W": W, "H": H, "total": total, "fin_video": fin_video,
             "kit": kit, "clips": clips, "gancho": sh.get("gancho"), "cta": sh.get("cta") or kit.get("cta"),
             "enfasis": [e.lower() for e in sh.get("enfasis", [])], "insertos": sh.get("insertos", []),
             "campana": tok.get("campana", "jer"), "cierre": cierre_d}
    (p / "compositions/subtitulos.html").write_text(html_subtitulos(pal_short, datos))
    (p / "compositions/gancho.html").write_text(html_gancho(datos))
    (p / "compositions/cierre.html").write_text(html_cierre(datos, cierre))
    (p / "index.html").write_text(html_index(datos, audio, cierre))
    (p / "package.json").write_text(json.dumps({"name": sid, "private": True, "type": "module", "scripts": {
        k: f"npx --yes hyperframes@{HF} {v}" for k, v in
        {"dev": "preview", "check": "check", "render": "render"}.items()}}, indent=2) + "\n")
    (p / "hyperframes.json").write_text(json.dumps({
        "$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
        "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"},
        "media": {"autoProxy": True}}, indent=2) + "\n")
    (p / "short.json").write_text(json.dumps({"fuente": slug, "campana": campana, "short": sh, "formato": formato,
                                              "kit": kit["nombre"], "tokens": str(tokp.relative_to(ROOT)),
                                              "duracion": total, "palabras": pal_short,
                                              "sonido": {k: (v["id"] if isinstance(v, dict) and "id" in v else v)
                                                         for k, v in audio.items() if k in ("cama", "ambiente")},
                                              "armado": dt.datetime.now().isoformat(timespec="seconds")},
                                             ensure_ascii=False, indent=1) + "\n")
    log(f"{p.relative_to(ROOT)}: {len(clips)} recortes · {total:.1f} s · kit {kit['nombre']} · "
        f"{len(pal_short)} palabras en subtítulos · "
        + (f"cama {audio['cama']['id']}" if audio["cama"] else "SIN cama musical")
        + (f" · ambiente {audio['ambiente']['id']}" if audio["ambiente"] else "")
        + (f" · {len(audio['sueltos'])} efectos" if audio["sueltos"] else ""))
    return p


HEAD = """<!DOCTYPE html>
<html lang="es"><head><meta charset="UTF-8">
<link rel="stylesheet" href="assets/tokens.css">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
"""


def html_index(D: dict, audio: dict, cierre: float) -> str:
    W, H, total, kit = D["W"], D["H"], D["total"], D["kit"]
    vids, auds = [], []
    for i, c in enumerate(D["clips"]):
        aut = ""
        if c["audio"]:
            # Volumen de la toma: entra en el solape del kit (o en 30 ms) y sale en 80 ms; un corte seco de
            # audio golpea aunque caiga en una pausa.
            ent = c["solape"] if c["solape"] > 0 else (0.03 if i else 0.0)
            pts = [{"t": 0, "v": 0 if ent else 1}, {"t": round(ent, 3), "v": 1},
                   {"t": round(c["dur"] - 0.08, 3), "v": 1}, {"t": round(c["dur"], 3), "v": 0}]
            if ent == 0:
                pts = pts[1:]
            aut = f" data-automation='{json.dumps({'version': 1, 'lanes': [{'target': 'volume', 'points': pts}]})}'"
        vids.append(
            f'      <div class="toma" id="w-{c["id"]}"><video id="{c["id"]}" class="clip" src="{c["src"]}" playsinline '
            f'data-start="{c["start"]}" data-duration="{c["dur"]}" data-media-start="{c["media_start"]}" '
            f'data-track-index="{i % 2}" '
            + ('data-has-audio="true" data-volume="1"' if c["audio"] else "muted") + f"{aut}></video></div>")
    if a := audio["cama"]:
        auds.append(f'      <audio id="cama" src="{a["src"]}" data-start="0" data-duration="{total}" data-track-index="10" '
                    f'data-volume="{a["vol"]}" data-fade-in="0.6" data-fade-out="1.8"></audio>')
    if a := audio["ambiente"]:
        auds.append(f'      <audio id="ambiente" src="{a["src"]}" data-start="0" data-duration="{D["fin_video"]}" '
                    f'data-track-index="14" data-volume="{a["vol"]}" data-fade-in="0.8" data-fade-out="1.0"></audio>')
    if a := audio["transicion"]:
        for c in D["clips"][1:]:
            if c["transicion"] not in ("corte",):
                auds.append(f'      <audio id="sfx-{c["id"]}" src="{a["src"]}" data-start="{max(0, c["start"] - 0.15):.3f}" '
                            f'data-track-index="11" data-volume="{a["vol"]}"></audio>')
    if a := audio["firma"]:
        auds.append(f'      <audio id="firma" src="{a["src"]}" data-start="{D["fin_video"] + 0.15:.3f}" '
                    f'data-track-index="12" data-volume="{a["vol"]}"></audio>')
    for a in audio["sueltos"]:
        auds.append(f'      <audio id="efecto-{a["n"]}" src="{a["src"]}" data-start="{a["t"]:.3f}" '
                    f'data-track-index="{15 + (a["n"] - 1) % 3}" data-volume="{a["vol"]}"></audio>')
    insertos = []
    for k, ins in enumerate(D["insertos"], 1):
        if ins.get("src"):
            insertos.append(f'      <div id="el-ins{k}" data-composition-id="ins{k}" data-composition-src="{ins["src"]}" '
                            f'data-start="{ins["t"]}" data-duration="{ins["dur"]}" data-track-index="4" '
                            f'data-width="{W}" data-height="{H}"></div>')
    js = json.dumps({"clips": D["clips"], "kit": kit, "fin": D["fin_video"], "W": W, "H": H})
    return HEAD + f"""<style>
  html, body {{ margin: 0; background: #000; overflow: hidden; }}
  #root {{ position: relative; width: {W}px; height: {H}px; overflow: hidden; background: var(--c-fondo, #000); }}
  .toma {{ position: absolute; inset: 0; will-change: transform, opacity; }}
  .toma video {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
  [data-composition-id="main"] > div[data-composition-src] {{ position: absolute; inset: 0; }}
  #luz {{ position: absolute; inset: -20%; pointer-events: none; mix-blend-mode: screen; opacity: 0; z-index: 3;
          background: radial-gradient(40% 55% at 30% 45%, rgb(255 190 110 / .85), transparent 70%),
                      radial-gradient(35% 45% at 70% 60%, rgb(255 120 90 / .55), transparent 70%); }}
  #destello {{ position: absolute; inset: 0; background: #fff; opacity: 0; pointer-events: none; z-index: 3; }}
  #el-subs {{ z-index: 6; }} #el-gancho {{ z-index: 7; }} #el-cierre {{ z-index: 8; }}
</style></head>
<body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="{W}" data-height="{H}">
{chr(10).join(vids)}
      <div id="luz"></div><div id="destello"></div>
{chr(10).join(insertos)}
      <div id="el-subs" data-composition-id="subtitulos" data-composition-src="compositions/subtitulos.html" data-track-kind="captions" data-start="0" data-duration="{D['fin_video']}" data-track-index="5" data-width="{W}" data-height="{H}"></div>
      <div id="el-gancho" data-composition-id="gancho" data-composition-src="compositions/gancho.html" data-start="0" data-duration="{min(3.2, D['fin_video'])}" data-track-index="6" data-width="{W}" data-height="{H}"></div>
      <div id="el-cierre" data-composition-id="cierre" data-composition-src="compositions/cierre.html" data-start="{D['fin_video'] - 0.4:.3f}" data-duration="{cierre + 0.4:.3f}" data-track-index="7" data-width="{W}" data-height="{H}"></div>
{chr(10).join(auds)}
    </div>
<script>
  // GENERADO por tools/video.py armar — las transiciones salen del kit «{kit['nombre']}» (shorts/_kit/kits.json).
  const D = {js};
  const tl = gsap.timeline({{ paused: true }});
  const K = D.kit;
  D.clips.forEach((c, i) => {{
    const w = "#w-" + c.id, t = c.start, fin = c.start + c.dur;
    // Movimiento de cámara leve dentro de cada toma (oculta los saltos de corte).
    const z0 = c.punch ? c.punch : (i % 2 ? (K.punch || 1.0) : 1.0);
    tl.fromTo(w, {{ scale: z0 }}, {{ scale: z0 * (1 + (K.deriva || 0)), duration: c.dur, ease: "none" }}, t);
    if (i === 0) {{ tl.fromTo(w, {{ opacity: 0 }}, {{ opacity: 1, duration: 0.35, ease: "power1.out" }}, 0); return; }}
    const s = c.solape || 0.001;
    if (c.transicion === "fundido" || c.transicion === "luz") {{
      tl.fromTo(w, {{ opacity: 0 }}, {{ opacity: 1, duration: s, ease: "sine.inOut" }}, t);
    }}
    if (c.transicion === "luz") {{
      tl.fromTo("#luz", {{ opacity: 0, xPercent: -18 }}, {{ opacity: K.luz || 0.55, xPercent: 0, duration: s * 0.6, ease: "sine.out" }}, t - s * 0.2)
        .to("#luz", {{ opacity: 0, xPercent: 14, duration: s * 0.9, ease: "sine.in" }}, t + s * 0.4);
    }}
    if (c.transicion === "barrido") {{
      tl.fromTo(w, {{ xPercent: 100, filter: "blur(14px)" }}, {{ xPercent: 0, filter: "blur(0px)", duration: 0.28, ease: "power3.out" }}, t);
      tl.to("#w-" + D.clips[i - 1].id, {{ xPercent: -35, filter: "blur(14px)", duration: 0.28, ease: "power3.in" }}, t - 0.02);
    }}
    if (c.transicion === "zoom") {{
      tl.fromTo(w, {{ scale: z0 * 1.18 }}, {{ scale: z0, duration: 0.32, ease: "expo.out" }}, t);
    }}
    if (c.transicion === "destello") {{
      tl.fromTo("#destello", {{ opacity: 0 }}, {{ opacity: 0.55, duration: 0.06 }}, t - 0.06).to("#destello", {{ opacity: 0, duration: 0.22 }}, t);
    }}
  }});
  // Final: la última toma se apaga hacia el cierre.
  tl.to("#w-" + D.clips[D.clips.length - 1].id, {{ opacity: 0, duration: 0.5, ease: "power1.in" }}, D.fin - 0.4);
  tl.set({{}}, {{}}, {total});
  window.__timelines["main"] = tl;
</script>
</body></html>
"""


def html_subtitulos(pal: list[dict], D: dict) -> str:
    """Subtítulos estándar de JER: 2–4 palabras, Archivo 800, la palabra dicha se enciende en el acento."""
    W, H = D["W"], D["H"]
    portrait = H > W
    bottom = 672 if portrait else 110            # 9:16: el borde inferior a 672 px (la zona segura de todas las apps)
    if H == 1350:
        bottom = 300
    size = 74 if portrait else 64
    grupos = agrupar(pal)
    divs = []
    for gi, g in enumerate(grupos):
        spans = " ".join(f'<span class="w" id="g{gi}w{wi}">{esc(w["w"])}</span>' for wi, w in enumerate(g))
        divs.append(f'        <div class="g" id="g{gi}">{spans}</div>')
    js = json.dumps([[{"s": w["s"], "e": w["e"], "x": re.sub(r"\W", "", w["w"].lower()) in D["enfasis"]}
                      for w in g] for g in grupos])
    return f"""<!DOCTYPE html>
<html><head><meta charset="UTF-8"></head><body>
<template>
  <style>
    #subs {{ position: absolute; inset: 0; pointer-events: none; }}
    #subs .g {{ position: absolute; left: 0; right: 0; bottom: {bottom}px; padding: 0 {round(W * 0.09)}px; text-align: center;
               font-family: var(--f-text, "Archivo"), sans-serif; font-weight: 800; font-size: {size}px; line-height: 1.08;
               letter-spacing: -0.01em; color: #fff; opacity: 0; visibility: hidden; text-wrap: balance;
               text-shadow: 0 2px 0 rgb(0 0 0 / .35), 0 0 24px rgb(0 0 0 / .55), 0 0 4px rgb(0 0 0 / .6); }}
    #subs .w {{ display: inline-block; transform-origin: 50% 80%; margin: 0 0.07em; }}
  </style>
  <div id="subs" data-composition-id="subtitulos" data-width="{W}" data-height="{H}" data-duration="{D['fin_video']}">
{chr(10).join(divs)}
  </div>
  <script>
    const G = {js};
    const tl = gsap.timeline({{ paused: true }});
    const acento = getComputedStyle(document.documentElement).getPropertyValue("--c-acento").trim() || "#e2a33c";
    G.forEach((g, gi) => {{
      const el = "#g" + gi, a = Math.max(0.12, g[0].s - 0.06);
      const sig = G[gi + 1] ? Math.max(0.12, G[gi + 1][0].s - 0.06) - 0.02 : g[g.length - 1].e + 0.5;
      const b = Math.max(a + 0.3, Math.min(g[g.length - 1].e + 0.45, sig));
      tl.set(el, {{ visibility: "visible" }}, a).fromTo(el, {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.12, ease: "power2.out" }}, a);
      g.forEach((w, wi) => {{
        const id = "#g" + gi + "w" + wi;
        if (w.x) tl.set(id, {{ color: acento }}, a);
        // Una sola palabra encendida a la vez: se apaga cuando empieza la siguiente (Whisper estira los finales).
        const fin = g[wi + 1] ? g[wi + 1].s : Math.min(b, w.e + 0.25);
        tl.fromTo(id, {{ scale: 1 }}, {{ scale: 1.06, duration: 0.08, ease: "power2.out" }}, w.s)
          .to(id, {{ scale: 1, duration: 0.14, ease: "power2.inOut" }}, w.s + 0.08)
          .set(id, {{ color: acento }}, w.s);
        if (!w.x) tl.set(id, {{ color: "#fff" }}, Math.max(w.s + 0.05, fin));
      }});
      tl.to(el, {{ opacity: 0, duration: 0.1, ease: "power2.in" }}, b - 0.1).set(el, {{ opacity: 0, visibility: "hidden" }}, b);
    }});
    window.__timelines["subtitulos"] = tl;
  </script>
</template></body></html>
"""


def html_gancho(D: dict) -> str:
    W, H = D["W"], D["H"]
    g = D.get("gancho") or ""
    portrait = H > W
    top = 300 if portrait else 90
    return f"""<!DOCTYPE html>
<html><head><meta charset="UTF-8"></head><body>
<template>
  <style>
    #gancho {{ position: absolute; inset: 0; pointer-events: none; }}
    #gancho .t {{ position: absolute; left: 0; right: 0; top: {top}px; padding: 0 {round(W * 0.08)}px; text-align: center; }}
    #gancho .t span {{ display: inline; font-family: var(--f-display, "Archivo"), serif; font-weight: 700;
                      font-size: {84 if portrait else 72}px; line-height: 1.12; color: var(--c-sobre-claro, #1c1414);
                      background: var(--c-claro, #f4ead8); padding: .08em .28em; box-decoration-break: clone;
                      -webkit-box-decoration-break: clone; border-radius: .12em; }}
  </style>
  <div id="gancho" data-composition-id="gancho" data-width="{W}" data-height="{H}" data-duration="3.2">
    <div class="t"><span id="g-txt">{esc(g)}</span></div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    if (document.getElementById("g-txt").textContent.trim()) {{
      tl.fromTo("#gancho .t", {{ opacity: 0, y: -24, scale: 0.96 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "back.out(1.6)" }}, 0.15)
        .to("#gancho .t", {{ opacity: 0, y: -12, duration: 0.25, ease: "power2.in" }}, 2.85);
    }}
    tl.set({{}}, {{}}, 3.2);
    window.__timelines["gancho"] = tl;
  </script>
</template></body></html>
"""


def html_cierre(D: dict, dur: float) -> str:
    """Cierre de la campaña: su fondo (textura) y sus objetos táctiles entrando según su física, el lema
    «Mi casa, mi familia» escribiéndose en la caligráfica de la campaña, el logo y el CTA. Sin campaña: fondo
    liso de la marca. Lo define `video.cierre` en los tokens (`series/<campaña>/tokens.json`)."""
    W, H = D["W"], D["H"]
    C = D.get("cierre") or {}
    cta = D.get("cta") or ""
    lw = round(min(W, H) * 0.22)
    lema_px = round(min(W, H) * 0.15)
    fondo = (f'background: var(--c-fondo, #2a0f12) url({C["fondo"]}) center / cover no-repeat;' if C.get("fondo")
             else "background: var(--c-fondo, #2a0f12);")
    objs, js_objs = [], []
    for k, ob in enumerate(C.get("objetos", []), 1):
        pos = f"left: {ob.get('x', 50)}%; width: {ob.get('w', 20)}%;"
        pos += f" top: {ob['top']}%;" if "top" in ob else f" bottom: {ob.get('bottom', 0)}%;"
        objs.append(f'    <img class="ob {ob["mov"]}" id="c-o{k}" src="{ob["src"]}" style="{pos}" alt="">')
        js_objs.append({"id": f"#c-o{k}", "mov": ob["mov"], "rot": ob.get("rot", 0)})
    return f"""<!DOCTYPE html>
<html><head><meta charset="UTF-8"></head><body>
<template>
  <style>
    #cierre {{ position: absolute; inset: 0; opacity: 0; overflow: hidden; }}
    #c-fondo {{ position: absolute; inset: 0; {fondo} }}
    #c-vineta {{ position: absolute; inset: 0; background: radial-gradient(75% 60% at 50% 46%, transparent 40%, rgb(0 0 0 / .55)); }}
    #cierre .ob {{ position: absolute; transform: translateX(-50%); filter: drop-shadow(0 {round(H * 0.008)}px {round(H * 0.012)}px rgb(0 0 0 / .45)); }}
    #cierre .ob.cuelga {{ transform-origin: 50% 0; }}
    #c-centro {{ position: absolute; left: 0; right: 0; top: 50%; transform: translateY(-50%); display: flex;
                flex-direction: column; align-items: center; gap: {round(H * 0.022)}px; text-align: center; }}
    #c-lema {{ font-family: var(--f-script, var(--f-display)), cursive; font-size: {lema_px}px; line-height: 1.05;
              color: var(--c-sobre-fondo, #f4ead8); padding: 0 .3em; text-shadow: 0 4px 24px rgb(0 0 0 / .45); }}
    #c-logo {{ width: {lw}px; height: {round(lw * 0.62)}px; background: var(--c-sobre-fondo, #f4ead8);
              -webkit-mask: url(assets/jer.svg) center / contain no-repeat; mask: url(assets/jer.svg) center / contain no-repeat; }}
    #c-cta {{ font-family: var(--f-text, "Archivo"), sans-serif; font-weight: 600; font-size: {round(min(W, H) * 0.036)}px;
             letter-spacing: .14em; text-transform: uppercase; color: var(--c-sobre-fondo, #f4ead8); opacity: .9; max-width: 80%; }}
  </style>
  <div id="cierre" data-composition-id="cierre" data-width="{W}" data-height="{H}" data-duration="{dur + 0.4:.3f}">
    <div id="c-fondo"></div>
{chr(10).join(objs)}
    <div id="c-vineta"></div>
    <div id="c-centro">
      <div id="c-lema">{esc(C.get("lema") or "")}</div>
      <div id="c-logo"></div>
      <div id="c-cta">{esc(cta)}</div>
    </div>
  </div>
  <script>
    const O = {json.dumps(js_objs)}, T = {dur + 0.4:.3f}, H = {H};
    const tl = gsap.timeline({{ paused: true }});
    tl.to("#cierre", {{ opacity: 1, duration: 0.45, ease: "power1.inOut" }}, 0)
      .fromTo("#c-fondo", {{ scale: 1.08 }}, {{ scale: 1, duration: T, ease: "power1.out" }}, 0);
    // Los objetos llegan según su física: lo que cuelga baja y se mece, lo apoyado sube, lo que flota aparece.
    O.forEach((o, i) => {{
      const t = 0.15 + i * 0.12;
      if (o.mov === "cuelga") {{
        tl.fromTo(o.id, {{ y: -0.16 * H, opacity: 0, rotation: o.rot - 4 }}, {{ y: 0, opacity: 1, rotation: o.rot, duration: 1.4, ease: "back.out(1.2)" }}, t)
          .to(o.id, {{ rotation: o.rot + 1.5, duration: 1.1, ease: "sine.inOut", yoyo: true, repeat: Math.max(0, Math.floor((T - t - 1.4) / 1.1) - 1) }}, t + 1.4);
      }} else if (o.mov === "base") {{
        tl.fromTo(o.id, {{ y: 0.06 * H, opacity: 0, rotation: o.rot }}, {{ y: 0, opacity: 1, rotation: o.rot, duration: 1.1, ease: "power3.out" }}, t);
      }} else {{
        tl.fromTo(o.id, {{ scale: 0.94, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 1.1, ease: "power2.out" }}, t);
      }}
    }});
    // El lema se escribe de izquierda a derecha; después el logo y el CTA.
    tl.fromTo("#c-lema", {{ clipPath: "inset(-40% 105% -40% -5%)" }}, {{ clipPath: "inset(-40% -5% -40% -5%)", duration: 1.3, ease: "power1.inOut" }}, 0.45)
      .fromTo("#c-logo", {{ opacity: 0, y: 12 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "power2.out" }}, 1.45)
      .fromTo("#c-cta", {{ opacity: 0, y: 12 }}, {{ opacity: 0.9, y: 0, duration: 0.5, ease: "power2.out" }}, 1.75);
    tl.set({{}}, {{}}, T);
    window.__timelines["cierre"] = tl;
  </script>
</template></body></html>
"""


# ---------------------------------------------------------------------------------------- render / revisar

def short_dir(sid: str) -> Path:
    p = SHORTS / sid
    if not (p / "index.html").exists():
        sys.exit(f"[video] no existe shorts/{sid}/ (corre tools/video.sh armar)")
    return p


def hf(p: Path, *args: str, timeout: int | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(["npx", "--yes", f"hyperframes@{HF}", *args], cwd=p, timeout=timeout, text=True,
                          capture_output=True, check=False)


def render(sid: str, borrador: bool) -> Path:
    p = short_dir(sid)
    chk = hf(p, "check", "--json", timeout=600)
    errores = []
    try:
        j = json.loads(chk.stdout[chk.stdout.index("{"):])
        errores = [x for sec in j.values() if isinstance(sec, dict)
                   for x in sec.get("findings", []) if x.get("severity") == "error"]
    except (ValueError, json.JSONDecodeError):
        pass
    if errores:
        for e in errores[:10]:
            log(f"✗ {e.get('code')}: {e.get('message', '')[:160]}")
        sys.exit("[video] check de HyperFrames con errores: corregir antes de renderizar")
    crudo = p / "renders" / "crudo.mp4"
    log("render HyperFrames…")
    r = hf(p, "render", "-q", "draft" if borrador else "standard", "-o", str(crudo))
    if r.returncode != 0 or not crudo.exists():
        print(r.stdout[-3000:], r.stderr[-3000:])
        sys.exit("[video] falló el render")
    final = p / "renders" / f"{sid}{'-borrador' if borrador else ''}.mp4"
    log("acabado JER (grano + color) y sonido a −14 LUFS…")
    run(["ffmpeg", "-v", "error", "-y", "-i", str(crudo), "-vf", LOOK,
         "-af", f"loudnorm=I={LUFS}:TP=-1.5:LRA=11", "-c:v", "libx264", "-crf", "22" if borrador else "18",
         "-maxrate", "16M", "-bufsize", "32M", "-preset", "slow", "-profile:v", "high", "-tune", "grain", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
         "-movflags", "+faststart", str(final)])
    crudo.unlink(missing_ok=True)
    m = probe(final)
    log(f"→ {final.relative_to(ROOT)} · {m['duracion']} s · {m['ancho']}×{m['alto']} · "
        f"{final.stat().st_size / 1e6:.1f} MB")
    if not borrador:
        marcar_plan(sid, p)
    return final


def marcar_plan(sid: str, p: Path) -> None:
    """Si el short es una fila del plan (los ids son únicos entre campañas), la pasa a «generado» y anota la
    fuente. No toca una fila que el equipo ya aprobó o publicó."""
    import arte
    fuente = json.loads((p / "short.json").read_text()).get("fuente", "")
    for csvp in sorted((ROOT / "plan").glob("*.csv")):
        fila = next((r for r in arte.plan_read(csvp.stem) if r["id"] == sid), None)
        if not fila:
            continue
        if fila.get("estado") in ("aprobado", "publicado"):
            log(f"plan/{csvp.name}: «{sid}» ya está {fila['estado']} → no se toca el estado")
            arte.plan_update(csvp.stem, sid, fuente=fuente)
        else:
            arte.plan_update(csvp.stem, sid, estado="generado", fuente=fuente)
            log(f"plan/{csvp.name}: «{sid}» → generado (fuente {fuente})")
        return
    log(f"«{sid}» no es una fila del plan (short suelto): /jer-plan la crea si se va a publicar")


def lufs(f: Path) -> tuple[float | None, float | None]:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(f), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True, check=False)
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    pk = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)
    return (float(i[-1]) if i else None, float(pk[-1]) if pk else None)


def revisar(sid: str) -> None:
    from PIL import Image, ImageDraw, ImageFont
    p = short_dir(sid)
    vids = sorted((p / "renders").glob(f"{sid}*.mp4"), key=lambda x: x.stat().st_mtime)
    if not vids:
        sys.exit("[video] no hay render (tools/video.sh render)")
    f = vids[-1]
    m = probe(f)
    rev = p / "revision"
    shutil.rmtree(rev, ignore_errors=True)
    rev.mkdir()
    run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-vf", "fps=2/3,scale=-2:480", "-q:v", "3", str(rev / "%03d.jpg")])
    cuadros = sorted(rev.glob("*.jpg"))
    fnt = ImageFont.truetype(str(ROOT / "brand/fonts/Archivo.ttf"), 18)
    im0 = Image.open(cuadros[0])
    cols = 8
    filas = math.ceil(len(cuadros) / cols)
    hoja = Image.new("RGB", (cols * im0.width, filas * (im0.height + 26)), "#111")
    dr = ImageDraw.Draw(hoja)
    for i, c in enumerate(cuadros):
        x, y = (i % cols) * im0.width, (i // cols) * (im0.height + 26)
        hoja.paste(Image.open(c), (x, y))
        dr.text((x + 6, y + im0.height + 3), f"{i * 1.5:.1f} s", fill="#e2a33c", font=fnt)
        c.unlink()
    hoja.save(rev / "hoja.jpg", quality=84)
    i, pk = lufs(f)
    info = json.loads((p / "short.json").read_text())
    tipo = info["short"].get("tipo", "reel")
    av = []
    if m["duracion"] > DUR_MAX.get(tipo, 90) + 3:
        av.append(f"dura {m['duracion']:.0f} s (> {DUR_MAX.get(tipo, 90)} s)")
    if i is not None and abs(i - LUFS) > 1.5:
        av.append(f"volumen integrado {i} LUFS (meta {LUFS})")
    if pk is not None and pk > -1.0:
        av.append(f"pico {pk} dBFS (> −1)")
    largos = [w for w in info["palabras"] if len(w["w"]) > 16]
    if largos:
        av.append("palabras muy largas en subtítulos: " + ", ".join(w["w"] for w in largos[:5]))
    log(f"{f.name}: {m['duracion']} s · {m['ancho']}×{m['alto']} · {i} LUFS · pico {pk} dBFS")
    for a in av:
        log(f"⚠ {a}")
    log(f"hoja: {(rev / 'hoja.jpg').relative_to(ROOT)} (un cuadro cada 1,5 s) — MIRARLA siempre")


def portada(sid: str) -> None:
    """Fotogramas candidatos para la portada (/jer-arte): nítidos, con rostro, cerca de portada.t."""
    import cv2
    p = short_dir(sid)
    info = json.loads((p / "short.json").read_text())
    sh = info["short"]
    d = FUENTES / info["fuente"]
    tomas = {t["id"]: t for t in json.loads((d / "fuente.json").read_text())["tomas"]}
    po = sh.get("portada") or {}
    seg0 = sh["segmentos"][0]
    tid = po.get("toma", seg0.get("toma", "t01"))
    t = float(po.get("t", (seg0["in"] + seg0["out"]) / 2))
    out = p / "portada"
    out.mkdir(exist_ok=True)
    cand = []
    for k in range(-6, 7):
        tt = max(0.0, t + k * 0.25)
        f = out / f"cand_{k + 6:02d}.jpg"
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{tt:.3f}", "-i", tomas[tid]["archivo"], "-frames:v", "1",
             "-q:v", "2", str(f)])
        g = cv2.imread(str(f), cv2.IMREAD_GRAYSCALE)
        cand.append((float(cv2.Laplacian(g, cv2.CV_64F).var()), tt, f))
    cand.sort(reverse=True)
    for i, (nit, tt, f) in enumerate(cand):
        if i < 3:
            f.rename(out / f"frame_{i + 1}.jpg")
            log(f"frame_{i + 1}.jpg · {tid} {hms(tt)} · nitidez {nit:.0f}")
        else:
            f.unlink()
    (out / "portada.json").write_text(json.dumps({
        "short": sid, "titulo": po.get("titulo") or sh.get("titulo"), "serie": sh.get("serie"),
        "toma": tid, "frames": ["frame_1.jpg", "frame_2.jpg", "frame_3.jpg"],
        "nota": "Para /jer-arte: la foto es de personas reales → /jer-foto (consentimiento) antes de publicarla."},
        ensure_ascii=False, indent=2) + "\n")
    log(f"candidatos en {out.relative_to(ROOT)}/ → /jer-arte (portada de reel con la plantilla de la serie)")


# ---------------------------------------------------------------------------------------- CLI

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("ingerir")
    i.add_argument("entradas", nargs="+")
    i.add_argument("--slug", required=True)
    i.add_argument("--tipo", default="culto", choices=["culto", "evento", "tomas"])
    i.add_argument("--vocab", default="JER, Jesús, Navidad, iglesia, pastor, Dios, Una Navidad más")
    i.add_argument("--modelo", default="large-v3")
    i.add_argument("--forzar", action="store_true")
    c = sub.add_parser("cortes")
    c.add_argument("slug")
    a = sub.add_parser("armar")
    a.add_argument("slug")
    a.add_argument("short")
    a.add_argument("--formato", default="9x16", choices=list(FORMATOS))
    a.add_argument("--kit")
    a.add_argument("--musica")
    r = sub.add_parser("render")
    r.add_argument("short")
    r.add_argument("--borrador", action="store_true")
    v = sub.add_parser("revisar")
    v.add_argument("short")
    po = sub.add_parser("portada")
    po.add_argument("short")
    x = ap.parse_args()
    if x.cmd == "ingerir":
        ingerir(x.entradas, x.slug, x.tipo, x.vocab, x.modelo, x.forzar)
    elif x.cmd == "cortes":
        cortes(x.slug)
    elif x.cmd == "armar":
        armar(x.slug, x.short, x.formato, x.kit, x.musica)
    elif x.cmd == "render":
        render(x.short, x.borrador)
    elif x.cmd == "revisar":
        revisar(x.short)
    elif x.cmd == "portada":
        portada(x.short)
    return 0


if __name__ == "__main__":
    sys.exit(main())
