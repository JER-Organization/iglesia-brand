#!/usr/bin/env python3
"""Videos cortos de JER (shorts/reels): de la grabación al MP4 listo para redes.

    tools/video.sh ingerir <archivo|carpeta>... --slug AAAA-MM-DD-slug [--tipo culto|evento|tomas] [--vocab "…"]
        Analiza la fuente SIN copiar el original: transcripción con tiempos por palabra (Whisper large-v3
        local), 1 fotograma por segundo, hojas de contacto con su tiempo, silencios, cortes de escena,
        rostros, nitidez, movimiento y volumen por segundo → shorts/fuentes/<slug>/
    tools/video.sh rotar <slug> t33,t34 90
        Tomas grabadas con la cámara girada sin metadato (se ven acostadas): 90 = girar antihorario. Después,
        `ingerir` otra vez rehace solo esas, ya derechas; armar y portada las enderezan solas
    tools/video.sh cortes <slug>
        Valida shorts/fuentes/<slug>/cortes.json (lo escribe /jer-clips): ajusta cada entrada y salida a
        la palabra (no corta una sílaba ni deja aire), completa el texto, mide y arma la lámina cortes.jpg
    tools/video.sh armar <slug> <short> [--formato 9x16|4x5|1x1|16x9] [--kit estandar|navidad|…] [--musica <id>]
                         [--sin-subtitulos]
        Proyecto HyperFrames editable en shorts/<short>/ (recortes con encuadre, transiciones del kit,
        subtítulos palabra por palabra —opcionales: `"subtitulos": false`—, gancho, rótulos, insertos, cierre
        con logo) + subtitulos.srt siempre. El sonido sale de la librería sonidos/ (/jer-sonido): cama, efecto
        de transición y firma del kit, o los que pida cortes.json. `"tipo": "video"` = pieza horizontal y
        larga (16:9 por defecto, hasta 15 min, sin gancho obligatorio)
    tools/video.sh render <short> [--borrador]
        Render HyperFrames → acabado JER (look del short o del kit + grano) y sonido a −14 LUFS → renders/<short>.mp4
        (+ renders/<short>.srt, para subir aparte a YouTube o Facebook)
    tools/video.sh realinear <slug> <toma> <desde> <hasta>
        Whisper desalineado en un tramo (aviso «palabra estirada»): lo re-transcribe por partes y corrige la toma
    tools/video.sh entrega <short>
        Rehace renders/<short>-drive.mp4 (≤ 6,8 MB, lo que sube a Drive; render ya la deja)
    tools/video.sh revisar <short>
        Lámina de revisión (un cuadro cada 1,5 s) + QA: duración, volumen, picos, subtítulos en zona segura
    tools/video.sh portada <short>
        Mejores fotogramas (nítidos, con rostro) cerca de portada.t → shorts/<short>/portada/ para /jer-arte
    tools/video.sh referencia <archivo> --slug <slug> [--contra <mp4>] [--texto]
        Mide un video de REFERENCIA (lo editó alguien bien): cortes y ritmo, color (signalstats), audio (LUFS,
        pico), gráficos que entran y salen por zona, hojas a 4 fps → shorts/_kit/referencias/<slug>/ (/jer-edicion)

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
import tempfile
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import ROOT, asset_path, build_tokens_css, load_tokens

SHORTS = ROOT / "shorts"
FUENTES = SHORTS / "fuentes"
KIT = SHORTS / "_kit"
HF = "0.8.148"                     # versión fija de HyperFrames (la baja npx; cambiarla = re-probar los kits)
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
# Look MATE: el de la editora de JER (referencia «Servicio Dominical – ELECCIONES», 2026-11): exposición −⅓ de paso,
# altas comprimidas (el blanco de la pared no pasa de ~0,80), negros apenas levantados, saturación −16 % y un tono
# rosado-beige en medios y altas (en vez del crema amarillento). Calibrado contra ese video con signalstats
# (Y media 124 vs 125, saturación 12,5 vs 12,1). Para hablar a cámara en interiores: anuncios, testimonios, devocionales.
# Se aplica SOLO a las tomas (en la pasada del recorte): subtítulos, ventanas y cierre quedan con su blanco puro,
# como en la referencia. Al final solo va el grano.
LOOK_MATE = ("eq=contrast=0.86:brightness=-0.035:saturation=0.84:gamma=0.97,"
             "curves=all='0/0.02 0.25/0.24 0.75/0.67 1/0.80',"
             "colorbalance=rs=0.02:gs=-0.01:bs=0.015:rm=0.04:gm=-0.03:bm=0.01:rh=0.03:gh=-0.025:bh=0.01")
# Por look: `tomas` = grado en el recorte (solo el video de cámara) · `final` = filtro sobre el render entero.
LOOKS = {"jer": {"tomas": "", "final": LOOK},
         "mate": {"tomas": LOOK_MATE, "final": "noise=c0s=6:c0f=t+u:allf=t,format=yuv420p"}}
LUFS = -14.0
# Color de ORIGEN por perfil de cámara (se aplica una vez, en la pasada del recorte, antes de escalar). Las Sony de
# JER graban HLG (BT.2020 + ARIB STD-B67): es un perfil HDR plano; usado tal cual se ve gris y obliga a HyperFrames a
# un render HDR de 10 bits (lento). Se lleva a Rec.709 (lo que esperan Instagram, WhatsApp y YouTube) y se neutraliza
# el tono cálido de la sala; el contraste y la saturación finales los pone LOOK. `ingerir` guarda el perfil en
# fuente.json (`color`); una toma sin entrada aquí (ya Rec.709, celular) pasa sin tocar.
COLOR = {
    "arib-std-b67": ("zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=bt709:m=bt709:p=bt709:r=tv,"
                     "format=yuv420p,colortemperature=temperature=7200:mix=0.5,eq=contrast=1.02:saturation=1.04:gamma=0.98"),
    "smpte2084": ("zscale=tin=smpte2084:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=100,format=gbrpf32le,"
                  "zscale=p=bt709,tonemap=mobius:param=0.3:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"),
}
TAGS_709 = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]


def perfil_color(p: Path) -> str | None:
    """Transferencia del video (arib-std-b67 = HLG, smpte2084 = PQ, None = SDR)."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer",
                        "-of", "default=nw=1:nk=1", str(p)], capture_output=True, text=True).stdout.strip()
    return r if r in COLOR else None


def color_vf(toma: dict) -> str:
    """Filtro de color de origen de la toma ('' si ya es Rec.709), para poner después del crop."""
    if "color" not in toma:
        toma["color"] = perfil_color(Path(toma["archivo"]))
    return COLOR[toma["color"]] + "," if toma.get("color") in COLOR else ""
DUR_MAX = {"reel": 90, "short": 60, "story": 60, "video": 900}
# Formato propio de cada tipo: una pieza `video` nace horizontal; el resto, vertical. Otro formato → proyecto hermano.
FORMATO_TIPO = {"video": "16x9"}


def formato_nativo(sh: dict) -> str:
    return sh.get("formato") or FORMATO_TIPO.get(sh.get("tipo", "reel"), "9x16")


def con_subtitulos(sh: dict, forzar_sin: bool = False) -> bool:
    """Subtítulos quemados en el video: sí por defecto (en Reels casi todos ven sin sonido). `"subtitulos": false`
    en el short (o --sin-subtitulos) los apaga: tomas sin voz, una pieza con rótulos, o un video que lleva el .srt."""
    return not forzar_sin and sh.get("subtitulos", True) is not False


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


# Cámara girada sin metadato de rotación (una toma pensada en vertical que el archivo guarda acostada):
# `"rotar"` en la toma de fuente.json (lo pone `tools/video.sh rotar`). 90 = antihorario, -90 = horario.
ROT_VF = {90: "transpose=2", -90: "transpose=1", 180: "hflip,vflip"}


def rot_vf(toma: dict) -> str:
    """Filtro de ffmpeg que endereza la toma ('' si no hace falta), para anteponer a cualquier -vf."""
    r = ROT_VF.get(int(toma.get("rotar") or 0), "")
    return r + "," if r else ""


def enderezar(toma: dict) -> dict:
    """La toma con el ancho y el alto ya girados (lo que ven el encuadre y el recorte)."""
    if int(toma.get("rotar") or 0) in (90, -90):
        return {**toma, "ancho": toma["alto"], "alto": toma["ancho"]}
    return toma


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
        rot = next((t.get("rotar") for t in previo.get("tomas", []) if t["id"] == tid and t["huella"] == hu), None)
        toma = {"id": tid, "archivo": str(f), "nombre": f.name, "huella": hu, **meta, "color": perfil_color(f),
                **({"rotar": rot} if rot else {})}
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
        run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-map", "0:v:0", "-vf", rot_vf(toma) + "fps=1,scale=480:-2",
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
        if tipo == "tomas":                       # cámara fija con gente hablando: quién está y quién habla
            personas(d, enderezar(toma))
        hojas(frames, d / "hojas", tid)
        shutil.rmtree(tmp, ignore_errors=True)
    fuente = {"slug": slug, "tipo": tipo, "analizado": dt.datetime.now().isoformat(timespec="seconds"),
              "tomas": tomas}
    (d / "fuente.json").write_text(json.dumps(fuente, ensure_ascii=False, indent=2) + "\n")
    resumen(d, fuente)


def rotar(slug: str, ids: list[str], grados: int) -> None:
    """Marca tomas grabadas con la cámara girada. Borra su análisis: `ingerir` las vuelve a mirar ya derechas."""
    d = fuente_dir(slug)
    f = d / "fuente.json"
    fuente = json.loads(f.read_text())
    for t in fuente["tomas"]:
        if t["id"] in ids:
            if grados:
                t["rotar"] = grados
            else:
                t.pop("rotar", None)
            (d / "tomas" / t["id"] / "analisis.json").unlink(missing_ok=True)
            for h in (d / "hojas").glob(f"{t['id']}_*.jpg"):
                h.unlink()
            log(f"{t['id']} {t['nombre']}: rotar {grados}°")
    f.write_text(json.dumps(fuente, ensure_ascii=False, indent=2) + "\n")
    log(f"ahora: tools/video.sh ingerir <la misma carpeta> --slug {slug} --tipo {fuente['tipo']} (rehace solo esas)")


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

def palabras_toma(d: Path, tid: str, todas: bool = False) -> list[dict]:
    """Palabras de la toma sin los segmentos dudosos (posibles alucinaciones). `todas`: también los dudosos —para
    armar un tramo que el director eligió a propósito (en tomas de grabación, una frase repetida es otro intento)."""
    tr = json.loads((d / "tomas" / tid / "transcripcion.json").read_text())
    return [w for s in tr["segmentos"] if todas or not s.get("dudoso") for w in s["palabras"]]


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


COLA_FINAL = 0.6   # s de imagen y sala después de que la voz se apaga, antes del cierre: la última palabra respira


def cola_final(d: Path, toma: dict, src: Path, a: float, b: float) -> float:
    """Salida del ÚLTIMO segmento: donde la voz se apaga de verdad (medida en el audio, no el final de Whisper, que
    corta la última sílaba) + COLA_FINAL, sin llegar a lo que se dice después en la toma. Sin esto el cierre
    entra encima de la última palabra y el final se siente apurado."""
    pal = palabras_toma(d, toma["id"], todas=True)
    ult = [w for w in pal if a < w["s"] < b]
    t_w = min(ult[-1]["e"], b + 1.0) if ult else b     # una palabra estirada por Whisper no arrastra la cola
    sig = next((w["s"] for w in pal if w["s"] >= b - 0.02 and w not in ult), None)
    tope = min(toma["duracion"], t_w + 2.0, (sig - 0.05) if sig else 1e9)   # nunca dentro de lo que sigue
    if tope <= b:
        return b
    r = borde_voz(src, t_w, tope)
    fin_voz = max(t_w, r[0]) if r else t_w
    limite = (r[1] - 0.12) if r and r[1] else tope
    nb = round(min(max(b, fin_voz + COLA_FINAL), limite, toma["duracion"] - 0.05), 3)
    if nb > b + 0.05:
        log(f"cola final: la voz se apaga en {fin_voz:.2f} s → salida {b:.2f} → {nb:.2f} s")
    return nb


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
    # Whisper a veces «estira» una palabra sobre una traba o una pausa (8 s para «cambiamos»): los subtítulos y los
    # bordes de ese tramo no son fiables. Se re-transcribe el tramo por partes y se corrige transcripcion.json.
    for w in pal or []:
        if w["e"] > a and w["s"] < b and w["e"] - w["s"] > 1.5:
            av.append(f"palabra estirada «{w['w']}» {w['s']:.1f}–{w['e']:.1f} s: Whisper desalineado en este tramo "
                      "(re-transcribir el tramo y corregir transcripcion.json)")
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
            av += [f"{tid} {hms(seg['in'])[:8]}: {a}" for a in ajustar(seg, palabras_toma(d, tid, todas=True),
                                                                     tomas[tid]["duracion"], Path(tomas[tid]["archivo"]))]
            tr_t = json.loads((d / "tomas" / tid / "transcripcion.json").read_text())
            if any(x.get("dudoso") and x["e"] > seg["in"] and x["s"] < seg["out"] for x in tr_t["segmentos"]):
                av.append(f"{tid} {hms(seg['in'])[:8]}: el tramo toca un segmento «dudoso» de Whisper (repetición o "
                          "baja confianza): escuchar; si es un segundo intento real, sirve (se subtitula igual)")
            if fuente.get("tipo") == "tomas" and seg.get("texto"):
                # ¿La voz es de alguien en cuadro? Si nadie mueve los labios, es voz fuera de cámara (indicaciones,
                # risas, la persona que dirige): ese tramo no abre un video ni va como plano de quien habla.
                per = personas(d, enderezar(tomas[tid]))
                pt = puntajes(per, seg["in"], seg["out"])
                if pt and max(pt) < 1.5:
                    av.append(f"{tid} {hms(seg['in'])[:8]}: nadie en cuadro mueve los labios (¿voz fuera de cámara?)")
                q = hablante(per, seg["in"], seg["out"])
                seg["habla"] = q if q is not None else "?"
            dur += seg["out"] - seg["in"]
        sh["duracion"] = round(dur, 1)
        tope = DUR_MAX.get(sh.get("tipo", "reel"), 90)
        if dur > tope:
            av.append(f"dura {dur:.0f} s (> {tope} s para {sh.get('tipo', 'reel')})")
        if not sh.get("gancho") and sh.get("tipo") != "video":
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


def cara_media_y(d: Path, seg: dict) -> float | None:
    """Altura media de la cara (0–1 del original) en el segmento, del análisis de la toma."""
    an = json.loads((d / "tomas" / seg.get("toma", "t01") / "analisis.json").read_text())["por_segundo"]
    ys = [s["rostros"][0][1] for s in an[int(seg["in"]):int(seg["out"]) + 1] if s["rostros"]]
    return round(statistics.median(ys), 3) if len(ys) >= 2 else None


def personas(d: Path, toma: dict) -> dict:
    """Quién está en cuadro y quién habla, para tomas de cámara fija (tomas de campaña, entrevistas).

    Personas: caras (Haar) cada 1 s agrupadas por posición → x, y (centro de la cara) y ancho, en 0–1 del original.
    Habla: por persona, la apertura de los labios (MediaPipe FaceMesh sobre un recorte de su cara, 10 fps) y cuánto
    cambia cada medio segundo. Quien habla mueve los labios al ritmo de las sílabas; quien escucha sonríe o asiente
    con la boca quieta. Se guarda en tomas/<t>/personas.json (cálculo único por toma)."""
    out = d / "tomas" / toma["id"] / "personas.json"
    if out.exists() and (prev := json.loads(out.read_text())).get("huella") == toma["huella"]:
        if "voz" not in prev:
            prev["voz"] = voz_por_paso(Path(toma["archivo"]), prev.get("habla_paso", 0.5))
            out.write_text(json.dumps(prev, ensure_ascii=False))
        return prev
    import cv2
    import numpy as np
    import mediapipe as mp
    src, fps = Path(toma["archivo"]), 10
    sw, sh = toma["ancho"], toma["alto"]
    esc = min(1.0, 1280 / max(sw, sh))
    w, h = int(sw * esc) // 2 * 2, int(sh * esc) // 2 * 2
    log(f"{toma['id']}: personas y quién habla (una vez por toma)…")
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(src), "-vf", f"{rot_vf(toma)}fps={fps},scale={w}:{h}",
                             "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    frames = []
    while (buf := proc.stdout.read(w * h * 3)) and len(buf) == w * h * 3:
        frames.append(np.frombuffer(buf, np.uint8).reshape(h, w, 3))
    proc.wait()
    det = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    caras = []
    for f in frames[::fps]:
        g = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY)
        caras += [(x + cw / 2, y + ch / 2, cw) for x, y, cw, ch in
                  det.detectMultiScale(g, 1.1, 5, minSize=(max(14, w // 40),) * 2)]
    caras.sort()
    grupos: list[list] = []
    for c in caras:
        if grupos and abs(c[0] - statistics.median(g[0] for g in grupos[-1])) < c[2] * 0.8:
            grupos[-1].append(c)
        else:
            grupos.append([c])
    n_seg = max(1, len(frames) // fps)
    gente = [(statistics.median(g[0] for g in G), statistics.median(g[1] for g in G), statistics.median(g[2] for g in G))
             for G in grupos if len(G) >= max(2, 0.25 * n_seg)]
    fm = mp.solutions.face_mesh.FaceMesh(static_image_mode=True, max_num_faces=1, min_detection_confidence=0.3)
    series, lista = [], []
    for cx, cy, fw in gente:
        r = fw * 1.6
        x0, y0, x1, y1 = int(max(0, cx - r)), int(max(0, cy - r)), int(min(w, cx + r)), int(min(h, cy + r))
        ap = np.full(len(frames), np.nan)
        for i, f in enumerate(frames):
            res = fm.process(cv2.resize(np.ascontiguousarray(f[y0:y1, x0:x1]), (384, 384)))
            if res.multi_face_landmarks:
                q = res.multi_face_landmarks[0].landmark
                ap[i] = abs(q[13].y - q[14].y) / max(1e-4, abs(q[10].y - q[152].y))
        ok = ~np.isnan(ap)
        if ok.sum() < 0.2 * len(frames):          # no es una cara (lámpara, cuadro) o casi nunca de frente
            continue
        dd = np.abs(np.diff(np.where(ok, ap, np.nanmedian(ap)), prepend=np.nanmedian(ap)))
        series.append([round(float(dd[k:k + fps // 2].mean()) * 100, 2) for k in range(0, len(dd), fps // 2)])
        lista.append({"x": round(cx / w, 3), "y": round(cy / h, 3), "ancho": round(fw / w, 3)})
    if len(lista) > 1:                            # falsos rostros (manos, tela): fuera de la línea de caras
        ym = statistics.median(q["y"] for q in lista)
        keep = [k for k, q in enumerate(lista) if abs(q["y"] - ym) <= 1.0 * q["ancho"] * w / h]
        lista, series = [lista[k] for k in keep], [series[k] for k in keep]
    res = {"huella": toma["huella"], "personas": lista, "habla_paso": 0.5,
           "habla": [list(v) for v in zip(*series)] if series else [], "voz": voz_por_paso(src, 0.5)}
    out.write_text(json.dumps(res, ensure_ascii=False))
    return res


def voz_por_paso(src: Path, paso: float) -> list[float]:
    """Volumen (dB) de la toma cada `paso` segundos: separa los momentos con voz de los silencios."""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-vn", "-ac", "1", "-ar", "8000", "-f", "s16le", "-"],
                         capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    k = int(8000 * paso)
    n = len(x) // k
    return [round(float(20 * np.log10(np.sqrt((x[i * k:(i + 1) * k] ** 2).mean()) + 1e-9)), 1) for i in range(n)]


def puntajes(per: dict, a: float, b: float) -> list[float]:
    """Cuánto mueve los labios cada persona en [a, b] frente a lo que los mueve cuando NO hay voz en la toma (sonreír,
    tocarse la cara, asentir). ~1 = como cuando calla; ≥ 1,5 = está hablando. Si la toma no tiene silencios, la
    referencia es su cuartil bajo."""
    hb, paso = per.get("habla") or [], per.get("habla_paso", 0.5)
    n = len(per.get("personas") or [])
    filas = hb[int(a / paso):max(int(a / paso) + 1, int(b / paso))]
    if not filas or not n:
        return []
    voz = per.get("voz") or []
    tope = max(voz) if voz else 0
    quietas = [r for k, r in enumerate(hb) if k < len(voz) and voz[k] < tope - 22]
    base = []
    for i in range(n):
        ref = [r[i] for r in quietas] if len(quietas) >= 4 else sorted(r[i] for r in hb)[:max(1, len(hb) // 4)]
        base.append(max(0.08, statistics.median(ref)))
    return [sum(f[i] for f in filas) / len(filas) / base[i] for i in range(n)]


def hablante(per: dict, a: float, b: float) -> int | None:
    """Índice de la persona que habla en [a, b] (con margen sobre la segunda), o None si no se sabe."""
    pt = puntajes(per, a, b)
    if len(pt) < 2:
        return 0 if pt else None
    orden = sorted(range(len(pt)), key=lambda i: -pt[i])
    return orden[0] if pt[orden[0]] > 1.3 * pt[orden[1]] and pt[orden[0]] >= 1.5 else None


# Tamaño de plano = ancho de la cara / ancho del cuadro final. «medio» (pecho arriba) y «cerrado» (hombros arriba).
PLANOS = {"vertical": {"medio": 0.27, "cerrado": 0.36}, "horizontal": {"medio": 0.10, "cerrado": 0.13}}
ZOOM_MAX = 1.8                     # sobre un proxy de 720p, más que esto se ve blando (pedir los originales)
ZOOM_MAX_H = 2.0                   # en 16:9 el plano abierto de sala obliga a cerrar más (con originales 4K, nítido)
# Cuánto se puede AMPLIAR la fuente (alto del cuadro final / alto del recorte en px de origen) antes de verse blando.
# Un proxy de 720p a 16:9 ya va a 1,5× con zoom 1: el tope deja zoom ≤ 1,33; en 9:16 (siempre ampliado) ≤ 1,5.
ESCALA_MAX = {"horizontal": 2.0, "vertical": 4.0}


def encuadre_plano(d: Path, seg: dict, toma: dict, W: int, H: int) -> tuple[float, float, float | None, str]:
    """(cx, zoom, fy, explicación) del recorte para un `plano` del storyboard, con reglas de encuadre:
    - individual/medio/cerrado: la persona (la que habla, o `quien`) centrada, cara en el tercio superior, tamaño
      de plano por PLANOS y, si hay alguien al lado, zoom suficiente para no dejarle media cara en el borde.
    - conjunto: todas las personas (o las dos más cercanas a quien habla, si no caben) con aire a los lados.
    Cámara fija dentro del segmento: no hay paneo."""
    per = personas(d, toma)
    gente = per.get("personas") or []
    plano = seg.get("plano", "medio")
    if not gente:
        return 0.5, float(seg.get("zoom", 1.0)), None, "sin rostro: centro"
    sw, sh = toma["ancho"], toma["alto"]
    cw1 = min(1.0, (W / H) * sh / sw)              # ancho del cuadro final a zoom 1, en fracción del original
    orient = "vertical" if H > W else "horizontal"
    alto1 = sh if cw1 < 1.0 else sw * H / W        # alto del recorte a zoom 1, en px de origen
    z_fuente = max(1.0, ESCALA_MAX[orient] * alto1 / H)
    z_base = ZOOM_MAX_H if orient == "horizontal" else ZOOM_MAX
    ZTOPE = min(z_base, z_fuente)
    nota = f" · zoom limitado a {ZTOPE:.2f} por la fuente de {sh}p" if z_fuente < z_base else ""
    quien = seg.get("quien", "hablante")
    if quien == "hablante":
        i = hablante(per, seg["in"], seg["out"])
        if i is None and len(gente) > 1:
            plano = "conjunto"                      # no se sabe quién habla: plano de todos, nunca a la persona equivocada
        i = i if i is not None else max(range(len(gente)), key=lambda k: gente[k]["ancho"])
    else:
        i = int(quien)
    yo = gente[i]
    if plano == "conjunto" and len(gente) == 1:     # una sola persona: «conjunto» = plano medio abierto
        zoom = max(1.0, min(ZTOPE, PLANOS[orient]["medio"] * 0.8 * cw1 / yo["ancho"]))
        return yo["x"], round(zoom, 2), yo["y"], "medio abierto" + nota
    if plano == "conjunto":
        sel = gente
        span = lambda g: (max(p["x"] + p["ancho"] for p in g) - min(p["x"] - p["ancho"] for p in g))
        if span(sel) > cw1 and len(gente) > 2:
            vec = sorted(gente, key=lambda p: abs(p["x"] - yo["x"]))[:2]
            sel = vec
        cx = (max(p["x"] + p["ancho"] for p in sel) + min(p["x"] - p["ancho"] for p in sel)) / 2
        zoom = max(1.0, min(ZTOPE, cw1 / max(span(sel) * 1.15, 1e-3)))
        fy = statistics.median(p["y"] for p in sel)
        return round(cx, 3), round(zoom, 2), fy, f"conjunto de {len(sel)}" + nota
    tam = "cerrado" if plano == "cerrado" else "medio"
    zoom = PLANOS[orient][tam] * cw1 / yo["ancho"]
    otros = [p for k, p in enumerate(gente) if k != i]
    if otros:                                       # que el vecino quede fuera (no media cara en el borde)
        dx = min(abs(p["x"] - yo["x"]) - p["ancho"] * 0.9 for p in otros)
        if dx > 0:
            zoom = max(zoom, cw1 / (2 * dx))
    pedido = zoom
    tope = ZTOPE
    if tam == "medio" and z_fuente < z_base:        # la fuente limita: el medio se abre en proporción, así el cerrado
        tope = max(1.0, ZTOPE * PLANOS[orient]["medio"] / PLANOS[orient]["cerrado"])   # (al tope) sigue siendo más cerrado
    zoom = max(1.0, min(tope, zoom))
    return yo["x"], round(zoom, 2), yo["y"], f"{tam} de la persona {i} (x={yo['x']})" + (nota if pedido > tope else "")


def seguir(src: Path, a: float, b: float, ratio_crop: float, fps: int = 5, rot: str = "") -> list[tuple[float, float]]:
    """Cámara virtual que sigue al predicador dentro del tramo [a, b] del original: (t desde a, centro x 0–1).

    Las grabaciones de culto son en vivo y con varias cámaras: el plano cambia DENTRO de un segmento. Por eso:
    detecta los cortes de cámara (histograma), busca la cara cuadro a cuadro (frontal y de perfil, a 5 fps), si no
    hay cara usa el centro de lo que se mueve, y entre cortes mueve el encuadre suave con zona muerta (no persigue
    cada gesto). En un corte salta, como haría un camarógrafo."""
    import cv2
    import numpy as np
    pr = probe(src)
    sw, sh = (pr["alto"], pr["ancho"]) if rot.startswith("transpose") else (pr["ancho"], pr["alto"])
    escala = min(1.0, 960 / max(1, sw))
    w, h = int(sw * escala) // 2 * 2, int(sh * escala) // 2 * 2
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", str(src), "-vf",
                          rot + f"fps={fps},scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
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


def realce(escala: float) -> str:
    """Al ampliar un proxy (720p → 1080 o 1920) lanczos deja la imagen blanda: un unsharp suave en luma, que crece con
    la ampliación (sin halos en los bordes de la cara ni realce del ruido de color). Sin ampliar, nada."""
    if escala <= 1.15:
        return ""
    k = round(min(0.35 + 0.15 * (escala - 1.0), 0.8), 2)
    return f"unsharp=lx=5:ly=5:la={k}:cx=3:cy=3:ca=0,"


def recortar(src: Path, meta: dict, a: float, b: float, cx: float, zoom: float, W: int, H: int, out: Path,
             voz: str = "limpia", tray: list[tuple[float, float]] | None = None,
             fy: float | None = None, cara_y: float = 0.36, grado: str = "") -> None:
    sw, sh = meta["ancho"], meta["alto"]
    r = W / H
    if sw / sh > r:
        ch = sh / zoom
        cw = ch * r
    else:
        cw = sw / zoom
        ch = cw / r
    x = min(max(cx * sw - cw / 2, 0), sw - cw)
    # Con zoom hay aire arriba y abajo: la cara (fy, 0–1 del original) queda a `cara_y` del alto del cuadro final
    # (tercio superior: deja el pecho libre para los subtítulos). Sin cara detectada, centrado.
    y = min(max(fy * sh - cara_y * ch, 0), sh - ch) if fy is not None else (sh - ch) / 2
    vf = (rot_vf(meta) + f"crop={int(cw) // 2 * 2}:{int(ch) // 2 * 2}:{int(x)}:{int(y)},{color_vf(meta)}"
          + (f"{grado}," if grado else "") + f"scale={W}:{H}:flags=lanczos,{realce(H / ch)}fps={FPS},setsar=1")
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
        vf = f"{rot_vf(meta)}sendcmd=f='{cmds}',{vf.removeprefix(rot_vf(meta))}"
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", str(src), "-vf", vf,
           "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-g", "15", *TAGS_709]
    if meta["audio"]:
        af = VOZ[voz]
        if voz != "natural" and recorta_picos(src, a, b):
            af = "adeclip," + af
        cmd += ["-af", af, "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]
    else:
        cmd += ["-an"]
    run(cmd + ["-movflags", "+faststart", str(out)])


# Palabras que no cierran un renglón (norma de subtitulado: no separar artículo, preposición o conjunción de lo
# que sigue). Si un grupo se corta por largo y termina en una de estas, pasan al grupo siguiente.
NO_CIERRAN = {"de", "del", "la", "el", "los", "las", "un", "una", "unos", "unas", "a", "al", "en", "y", "e", "o",
              "u", "que", "con", "por", "para", "su", "sus", "mi", "mis", "tu", "tus", "se", "lo", "le", "les",
              "nos", "no", "muy", "más", "como", "sin", "sobre", "entre", "hasta", "desde", "durante", "mediante",
              "según", "hacia", "tras", "cada", "mucho", "tan"}
# Las que se pegan a la frase grande que sigue («en su | SU VIDA» → «EN SU VIDA ESPIRITUAL»): no las conjunciones.
VAN_CON_LO_GRANDE = {"de", "del", "la", "el", "los", "las", "un", "una", "a", "al", "en", "su", "sus", "mi", "mis",
                     "tu", "tus", "con", "por", "para", "nuestra", "nuestro"}


def _arrastre(g: list[dict], minimo: int = 2) -> list[dict]:
    """Las palabras del final de `g` que no cierran renglón (se sacan de `g` y se devuelven), dejando ≥ `minimo`."""
    lleva: list[dict] = []
    while len(g) > minimo and len(lleva) < 3 and g[-1]["w"].lower().strip("¿¡\"«»") in NO_CIERRAN:
        lleva.insert(0, g.pop())
    return lleva


def agrupar(pal: list[dict], maxp: int = 4) -> list[list[dict]]:
    """Grupos de 2–4 palabras: corta en pausa ≥ 0,25 s, en puntuación o al llegar al tope."""
    grupos, g = [], []
    for i, w in enumerate(pal):
        g.append(w)
        fin = re.search(r"[.,;:!?¿¡…]$", w["w"]) or (i + 1 < len(pal) and pal[i + 1].get("seg") != w.get("seg"))
        pausa = i + 1 < len(pal) and pal[i + 1]["s"] - w["e"] >= 0.25
        if len(g) >= maxp or fin or pausa or i + 1 == len(pal):
            resto = _arrastre(g) if not (fin or i + 1 == len(pal)) else []
            grupos.append(g)
            g = resto
    out: list[list[dict]] = []
    for g in grupos:                      # una palabra suelta se une al grupo anterior si cabe
        if out and len(g) == 1 and len(out[-1]) < maxp and g[0]["s"] - out[-1][-1]["e"] < 0.25:
            out[-1] += g
        else:
            out.append(g)
    return out


MINUSCULA_SI_SIGUE = NO_CIERRAN | {"entonces", "cómo", "como", "quiero", "queremos", "así", "pero", "porque", "cuando",
                                   "donde", "es", "son", "esta", "este", "esto", "hoy", "si", "sí", "también", "ya",
                                   "vamos", "estamos", "tenemos", "ellos", "ellas", "nosotros", "ustedes", "todo",
                                   "todos", "mucho", "siempre", "nunca", "aquí", "allí", "ahora"}


def minusculas_de_whisper(pal: list[dict]) -> None:
    """Whisper pone mayúscula al empezar cada segmento aunque la frase siga («…los líderes Y de los asistentes»).
    Si la palabra anterior no cierra oración y la palabra es común (no un nombre), va en minúscula."""
    for prev, w in zip(pal, pal[1:]):
        t = w["w"]
        if t[:1].isupper() and prev.get("seg") != w.get("seg"):   # en un corte empieza otra oración: punto a la anterior
            if not re.search(r"[.,;:!?…]$", prev["w"]):
                prev["w"] += "."
            continue
        if t[:1].isupper() and not re.search(r"[.!?…]$", prev["w"]) and t.lower().strip(".,;:!?…") in MINUSCULA_SI_SIGUE:
            w["w"] = t[0].lower() + t[1:]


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
                    nuevas.append({"w": x, "s": round(t, 3), "e": round(t + d, 3), "seg": tramo[0].get("seg")})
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


def armar(slug: str, sid: str, formato: str | None, kit_nombre: str | None, musica: str | None,
          sin_subtitulos: bool = False) -> Path:
    d = fuente_dir(slug)
    fuente = json.loads((d / "fuente.json").read_text())
    tomas = {t["id"]: enderezar(t) for t in fuente["tomas"]}
    for t in tomas.values():
        color_vf(t)                              # perfil de color (fuentes ingeridas antes de que existiera)
    c = leer_cortes(d)
    sh = next((s for s in c["shorts"] if s["id"] == sid), None)
    if not sh:
        sys.exit(f"[video] no hay un short «{sid}» en cortes.json ({', '.join(s['id'] for s in c['shorts'])})")
    if "duracion" not in sh:
        sys.exit("[video] cortes.json sin validar: corre primero tools/video.sh cortes " + slug)
    nativo = formato_nativo(sh)
    formato = formato or nativo
    W, H = FORMATOS[formato]
    subs = con_subtitulos(sh, sin_subtitulos)
    campana = sh.get("campana") or c.get("campana")
    tokp, tok = tokens_de(sh.get("tokens") or campana)
    if tokp == ROOT / "brand/tokens.json":
        log(f"⚠ cierre con la paleta BASE de la marca (azul): «{sh.get('tokens') or campana}» no tiene capa en series/. "
            "Si la pieza sale en una temporada (p. ej. diciembre = navidad-2026), poner \"tokens\": \"<campaña>\" en cortes.json")
    kit = kit_de(kit_nombre or sh.get("kit"), campana, tok)
    look = sh.get("look") or kit.get("look") or "jer"
    if look not in LOOKS:
        sys.exit(f"[video] look «{look}» no existe ({', '.join(LOOKS)})")
    estilo = sh.get("subtitulos_estilo") or kit.get("subtitulos") or "jer"
    if estilo not in ("jer", "revelado"):
        sys.exit(f"[video] subtitulos_estilo «{estilo}» no existe (jer, revelado)")
    if (g := sh.get("gancho")) and len(g) > 30:
        log(f"⚠ gancho de {len(g)} caracteres: en 9:16 pasa de 2 líneas y baja sobre la cabeza (≤ 30)")
    if sh.get("enfasis_grande") and estilo != "revelado":
        log("⚠ enfasis_grande solo se dibuja con \"subtitulos_estilo\": \"revelado\"; se ignora")
    p = SHORTS / (sid if formato == nativo else f"{sid}-{formato}")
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
        if k == len(sh["segmentos"]) and not seg.get("sin_cola"):
            b = cola_final(d, toma, src, a, b)
        pa, pb = min(PAD, a), min(PAD, toma["duracion"] - b)
        cara_y = float(seg.get("cara_y", sh.get("cara_y", 0.36 if H > W else 0.34)))
        if seg.get("plano"):                     # storyboard por planos: el encuadre sale de las personas y quién habla
            cx, zoom, fy, porque_enc = encuadre_plano(d, seg, toma, W, H)
            zoom = float(seg.get("zoom", zoom))
            seg["_encuadre"] = porque_enc
        else:
            cx = encuadre_x(d, seg, W / H, toma["ancho"] / max(1, toma["alto"]))
            zoom = float(seg.get("zoom", sh.get("zoom", 1.0)))
            fy = cara_media_y(d, seg) if zoom > 1.0 else None
        # La cámara virtual que sigue al rostro es para grabaciones en vivo (culto, evento). En tomas de cámara fija
        # mueve el cuadro entre personas: ahí el encuadre es fijo por segmento.
        seguir_ok = (not seg.get("plano") and fuente.get("tipo") != "tomas" and seg.get("encuadre", "auto") == "auto"
                     and W / H < toma["ancho"] / max(1, toma["alto"]))
        f = p / "assets/clips" / f"s{k:02d}.mp4"
        voz = seg.get("voz") or sh.get("voz") or "limpia"
        if voz not in VOZ:
            sys.exit(f"[video] voz «{voz}» (válidas: {', '.join(VOZ)})")
        firma = (f"{toma['huella']}|{a - pa:.3f}|{b + pb:.3f}|{cx}|{zoom}|{W}x{H}|{VOZ[voz]}|seguir={seguir_ok}"
                 f"|rot={toma.get('rotar') or 0}|fy={fy}|cy={cara_y}|col={toma.get('color')}|look={look}|v5")
        marca = f.with_suffix(".firma")
        if not (f.exists() and marca.exists() and marca.read_text() == firma):
            tray = seguir(src, a - pa, b + pb, (W / H) / zoom, rot=rot_vf(toma)) if seguir_ok else None
            mov = (f"sigue al rostro {min(x for _, x in tray):.2f}–{max(x for _, x in tray):.2f}" if tray
                   else seg.get("_encuadre") or f"x={cx}")
            log(f"recorte s{k:02d}: {toma['id']} {hms(a)} → {hms(b)} · encuadre {mov} · zoom {zoom}")
            recortar(src, toma, a - pa, b + pb, cx, zoom, W, H, f, voz, tray, fy, cara_y, LOOKS[look]["tomas"])
            marca.write_text(firma)
        dur = b - a
        solape = 0.0 if k == 1 else float(seg.get("transicion_dur", trans.get("dur", 0)))
        if seg.get("transicion", trans["tipo"]) == "corte":
            solape = 0.0
        t0 = max(0.0, t - solape)
        clips.append({"id": f"s{k:02d}", "src": f"assets/clips/s{k:02d}.mp4", "start": round(t0, 3),
                      "dur": round(dur, 3), "media_start": round(pa, 3), "audio": toma["audio"], "toma_in": a,
                      "transicion": "entrada" if k == 1 else seg.get("transicion", trans["tipo"]),
                      "solape": solape, "punch": seg.get("punch"),
                      "camara": seg.get("camara") or sh.get("camara"), "empuje": seg.get("empuje")})
        pal_seg = []
        for w in palabras_toma(d, toma["id"], todas=True):
            # Whisper corre los bordes: entra toda palabra que se pise con el tramo (recortada a él).
            if w["e"] > a + 0.08 and w["s"] < b - 0.08:
                ws, we = max(w["s"], a), min(w["e"], b)
                pal_seg.append({"w": w["w"], "s": round(t0 + ws - a, 3), "e": round(t0 + we - a, 3), "seg": k})
        if (huerf := seg.get("reubicar")) and pal_seg:
            # Palabras que Whisper ubicó en el silencio de antes (`ajustar`): comparten el tiempo de la primera.
            nuevas = [*huerf, pal_seg[0]["w"]]
            s0, e0 = min(pal_seg[0]["s"], t0 + 0.1), pal_seg[0]["e"]
            pesos = [len(x) + 2 for x in nuevas]
            tt, rep = s0, []
            for x, peso in zip(nuevas, pesos):
                dd = (e0 - s0) * peso / sum(pesos)
                rep.append({"w": x, "s": round(tt, 3), "e": round(tt + dd, 3), "seg": k})
                tt += dd
            pal_seg[:1] = rep
        # La salida medida en el audio pasa del final de Whisper y alcanza la palabra que él pegó detrás
        # («futuro tu…»): no suena, así que el segmento muestra solo las palabras de su `texto` (lo fija `cortes`).
        if (n := len(str(seg.get("texto", "")).split())) and len(pal_seg) > n:
            pal_seg = pal_seg[:n]
        pal_short += pal_seg
        t = t0 + dur
    corregir(pal_short, sh.get("correcciones", []))
    minusculas_de_whisper(pal_short)
    fin_video = round(t, 3)
    # El cierre es de la campaña: tokens → video.cierre (lema, fondo, objetos, firma). Sin campaña, el de la marca.
    vtok = tok.get("video") or {}
    cfg_cierre = {"lema": "Mi casa, mi familia", "resaltado": "familia", **(vtok.get("cierre") or {}),
                  **(sh.get("cierre") or {})}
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
    #    Orden: --musica > cortes.json (musica/ambiente/sonidos; null = sin) > kit elegido > campaña > kit.audio.
    ka = kit.get("audio", {})
    adir = p / "assets/audio"
    for viejo in adir.glob("*"):
        viejo.unlink()
    audio = {"cama": None, "ambiente": None, "transicion": None, "firma": None, "sueltos": []}
    # Si el director eligió el kit (cortes.json o --kit), su cama manda sobre la de la campaña (kit > campaña).
    elegido = bool(kit_nombre or sh.get("kit"))
    ref_cama = musica or (sh["musica"] if "musica" in sh else
                          (ka.get("cama") if elegido else None) or vtok.get("cama") or ka.get("cama"))
    if s_cama := sonido(ref_cama):
        audio["cama"] = {"src": copiar_sonido(s_cama, adir, total), "vol": float(
            sh.get("musica_vol") or kit.get("cama_vol") or s_cama[1].get("volumen") or 0.12), "id": s_cama[1]["id"]}
    if s_amb := sonido(sh.get("ambiente")):
        audio["ambiente"] = {"src": copiar_sonido(s_amb, adir, fin_video), "vol": float(
            sh.get("ambiente_vol") or s_amb[1].get("volumen") or 0.3), "id": s_amb[1]["id"]}
    if kit.get("sfx", True) and (s_tr := sonido(ka.get("transicion"))):
        audio["transicion"] = {"src": copiar_sonido(s_tr, adir), "vol": float(kit.get("sfx_vol", 0.3))}
    if s_fi := sonido(sh.get("firma")):          # el cierre entra sin efecto; firma solo si el short la pide
        audio["firma"] = {"src": copiar_sonido(s_fi, adir), "vol": float(s_fi[1].get("volumen") or 0.5)}
    for k, x in enumerate(sh.get("sonidos", []), 1):
        if s_x := sonido(x.get("id")):
            if "seg" in x:     # anclado a la toma: {"seg": n (1…), "en": segundo de la toma} → sobrevive a recortes
                c = clips[int(x["seg"]) - 1]
                t_x = round(c["start"] + float(x["en"]) - c["toma_in"], 3)
            else:
                t_x = float(x["t"])
            audio["sueltos"].append({"src": copiar_sonido(s_x, adir), "t": t_x, "n": k,
                                     "vol": float(x.get("vol") or s_x[1].get("volumen") or 0.35)})

    # Fondo y objetos del cierre: la versión vigente de la librería, copiada al proyecto.
    cdir = p / "assets/cierre"
    shutil.rmtree(cdir, ignore_errors=True)
    cdir.mkdir(parents=True)
    cierre_d = {"lema": cfg_cierre.get("lema") or "", "resaltado": cfg_cierre.get("resaltado") or "",
                "dato": bool(cfg_cierre.get("dato", False)),
                "fondo": None, "objetos": []}
    shutil.copy2(ROOT / "brand/fonts/GeistMono.woff2", p / "assets/fonts/GeistMono.woff2")   # el dato del cierre
    if str(cfg_cierre.get("fondo", "")).startswith("asset:"):
        f, _ = asset_path(cfg_cierre["fondo"])
        shutil.copy2(f, cdir / f"fondo{f.suffix}")
        cierre_d["fondo"] = f"assets/cierre/fondo{f.suffix}"
    for k, ob in enumerate(cfg_cierre.get("objetos", []), 1):
        f, ficha = asset_path(ob["src"])
        shutil.copy2(f, cdir / f"o{k}{f.suffix}")
        cierre_d["objetos"].append({**ob, "src": f"assets/cierre/o{k}{f.suffix}",
                                    "mov": ob.get("mov") or ficha.get("anclaje") or "flota"})

    # Insertos: «ventana» = tarjeta tipo ventana de macOS con un texto (versículo, dato) o una captura; se genera
    # aquí. Los demás traen su propia composición en `src`.
    insertos = []
    idir = p / "assets/insertos"
    shutil.rmtree(idir, ignore_errors=True)
    for k, ins in enumerate(sh.get("insertos", []), 1):
        ins = dict(ins)
        if ins.get("tipo") == "ventana":
            if ins.get("imagen"):
                src = Path(ins["imagen"]).expanduser()
                src = src if src.is_absolute() else ROOT / src
                if not src.exists():
                    sys.exit(f"[video] inserto {k}: no existe la imagen {src}")
                idir.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, idir / f"ins{k}{src.suffix.lower()}")
                ins["_img"] = f"assets/insertos/ins{k}{src.suffix.lower()}"
            (p / f"compositions/ins{k}.html").write_text(html_ventana(ins, k, W, H))
            ins["src"] = f"compositions/ins{k}.html"
        insertos.append(ins)

    # 4. Composiciones.
    datos = {"short": sid, "formato": formato, "W": W, "H": H, "total": total, "fin_video": fin_video,
             "kit": kit, "clips": clips, "gancho": sh.get("gancho"), "cta": sh.get("cta") or kit.get("cta"),
             "enfasis": [e.lower() for e in sh.get("enfasis", [])], "insertos": insertos,
             "estilo": estilo, "grande": sh.get("enfasis_grande", []) if estilo == "revelado" else [],
             "campana": tok.get("campana", "jer"), "cierre": cierre_d, "subs": subs,
             "cara_y": float(sh.get("cara_y", 0.36)),
             "rotulos": sh.get("rotulos", []), "dir": p}
    (p / "compositions/subtitulos.html").unlink(missing_ok=True)
    if subs:
        (p / "compositions/subtitulos.html").write_text(
            html_subtitulos_revelado(pal_short, datos) if estilo == "revelado" else html_subtitulos(pal_short, datos))
    (p / "subtitulos.srt").write_text(srt(pal_short))
    (p / "compositions/rotulos.html").unlink(missing_ok=True)
    if datos["rotulos"]:
        (p / "compositions/rotulos.html").write_text(html_rotulos(datos))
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
                                              "subtitulos": subs, "subtitulos_estilo": estilo, "look": look,
                                              "kit": kit["nombre"], "tokens": str(tokp.relative_to(ROOT)),
                                              "duracion": total, "palabras": pal_short,
                                              "sonido": {k: (v["id"] if isinstance(v, dict) and "id" in v else v)
                                                         for k, v in audio.items() if k in ("cama", "ambiente")},
                                              "armado": dt.datetime.now().isoformat(timespec="seconds")},
                                             ensure_ascii=False, indent=1) + "\n")
    log(f"{p.relative_to(ROOT)}: {len(clips)} recortes · {total:.1f} s · kit {kit['nombre']} · "
        + (f"{len(pal_short)} palabras en subtítulos · " if subs else "SIN subtítulos (srt aparte) · ")
        + (f"{len(datos['rotulos'])} rótulos · " if datos["rotulos"] else "")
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
            sal = 0.4 if i == len(D["clips"]) - 1 else 0.08     # el último se apaga con la sala, no de golpe
            pts = [{"t": 0, "v": 0 if ent else 1}, {"t": round(ent, 3), "v": 1},
                   {"t": round(c["dur"] - sal, 3), "v": 1}, {"t": round(c["dur"], 3), "v": 0}]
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
    subs_host = (f'      <div id="el-subs" data-composition-id="subtitulos" data-composition-src="compositions/subtitulos.html" '
                 f'data-track-kind="captions" data-start="0" data-duration="{D["fin_video"]}" data-track-index="5" '
                 f'data-width="{W}" data-height="{H}"></div>\n') if D["subs"] else ""
    rot_host = (f'      <div id="el-rot" data-composition-id="rotulos" data-composition-src="compositions/rotulos.html" '
                f'data-start="0" data-duration="{D["fin_video"]}" data-track-index="9" '
                f'data-width="{W}" data-height="{H}"></div>\n') if D["rotulos"] else ""
    gancho_host = (f'      <div id="el-gancho" data-composition-id="gancho" data-composition-src="compositions/gancho.html" '
                   f'data-start="0" data-duration="{min(3.2, D["fin_video"])}" data-track-index="6" '
                   f'data-width="{W}" data-height="{H}"></div>\n') if D.get("gancho") else ""
    return HEAD + f"""<style>
  html, body {{ margin: 0; background: #000; overflow: hidden; }}
  #root {{ position: relative; width: {W}px; height: {H}px; overflow: hidden; background: var(--c-fondo, #000); }}
  .toma {{ position: absolute; inset: 0; will-change: transform, opacity; transform-origin: 50% {D.get("cara_y", 0.36) * 100:.0f}%; }}
  .toma video {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
  [data-composition-id="main"] > div[data-composition-src] {{ position: absolute; inset: 0; }}
  #luz {{ position: absolute; inset: -20%; pointer-events: none; mix-blend-mode: screen; opacity: 0; z-index: 3;
          background: radial-gradient(40% 55% at 30% 45%, rgb(255 190 110 / .85), transparent 70%),
                      radial-gradient(35% 45% at 70% 60%, rgb(255 120 90 / .55), transparent 70%); }}
  #destello {{ position: absolute; inset: 0; background: #fff; opacity: 0; pointer-events: none; z-index: 3; }}
  #el-subs {{ z-index: 6; }} #el-rot {{ z-index: 6; }} #el-gancho {{ z-index: 7; }} #el-cierre {{ z-index: 8; }}
</style></head>
<body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="{W}" data-height="{H}">
{chr(10).join(vids)}
      <div id="luz"></div><div id="destello"></div>
{chr(10).join(insertos)}
{subs_host}{rot_host}{gancho_host}      <div id="el-cierre" data-composition-id="cierre" data-composition-src="compositions/cierre.html" data-start="{D['fin_video'] - 0.25:.3f}" data-duration="{cierre + 0.25:.3f}" data-track-index="7" data-width="{W}" data-height="{H}"></div>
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
    const z0 = c.punch ? c.punch : (c.camara ? 1.0 : (i % 2 ? (K.punch || 1.0) : 1.0));
    // camara: «fijo» = plano quieto (el zoom lo da el recorte) · «empuje» = acercamiento lento y continuo, para lo
    // íntimo o lo que pesa · «deriva» (por defecto) = deriva leve del kit, casi imperceptible.
    if (c.camara === "fijo") {{
      tl.set(w, {{ scale: z0 }}, t);
    }} else if (c.camara === "empuje") {{
      tl.fromTo(w, {{ scale: z0 }}, {{ scale: z0 * (1 + (c.empuje || 0.08)), duration: c.dur, ease: "sine.inOut" }}, t);
    }} else {{
      tl.fromTo(w, {{ scale: z0 }}, {{ scale: z0 * (1 + (K.deriva || 0)), duration: c.dur, ease: "none" }}, t);
    }}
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


LUZ_CLARA = 0.22   # fracción de píxeles claros (luma > 165) tras los subtítulos desde la que el texto blanco se pierde


def planos_claros(D: dict, bottom: int, size: int) -> set:
    """Segmentos cuyo fondo detrás de los subtítulos es claro (camisa blanca, pared iluminada): ahí el texto
    blanco con sombra suave no se lee, y esos grupos llevan un contorno oscuro más firme (clase «claro»).
    Se mide la FRACCIÓN de píxeles claros en la franja central (no el promedio: una blusa blanca junto a un sofá
    oscuro promedia gris y engaña)."""
    import numpy as np
    W, H = D["W"], D["H"]
    y0, alto = max(0, round(H - bottom - size * 2.4)), round(size * 2.6)
    cw, cx = round(W * 0.6) // 2 * 2, round(W * 0.2)
    out = set()
    for k, c in enumerate(D["clips"], 1):
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(D["dir"] / c["src"]), "-vf",
                            f"fps=2,crop={cw}:{alto}:{cx}:{y0}", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                           capture_output=True, check=False)
        n = cw * alto
        if not r.stdout or len(r.stdout) < n:
            continue
        fr = np.frombuffer(r.stdout[:len(r.stdout) // n * n], np.uint8).reshape(-1, n)
        v = sorted(((fr > 165).mean(axis=1)).tolist())
        q = v[int(len(v) * 0.75)]
        if q >= LUZ_CLARA:
            out.add(k)
            log(f"subtítulos: fondo claro en s{k:02d} ({q:.0%} claro) → contorno firme")
    return out


SOMBRA_CLARO = ("0 0 2px rgb(0 0 0 / .85), 0 1px 3px rgb(0 0 0 / .75), 0 2px 10px rgb(0 0 0 / .6), "
                "0 0 30px rgb(0 0 0 / .45)")


def html_subtitulos(pal: list[dict], D: dict) -> str:
    """Subtítulos estándar de JER: 2–4 palabras, Archivo 800, la palabra dicha se enciende en el acento."""
    W, H = D["W"], D["H"]
    portrait = H > W
    bottom = 540 if portrait else 110            # 9:16: borde inferior a 540 px: sobre la franja de botones y texto
                                                  # de las apps (abajo 360–480 px), bajo la cara (tercio superior)
    if H == 1350:
        bottom = 300
    size = 74 if portrait else 64
    grupos = agrupar(pal)
    claros = planos_claros(D, bottom, size)
    divs = []
    for gi, g in enumerate(grupos):
        spans = " ".join(f'<span class="w" id="g{gi}w{wi}">{esc(w["w"])}</span>' for wi, w in enumerate(g))
        cl = " claro" if g[0].get("seg") in claros else ""
        divs.append(f'        <div class="g{cl}" id="g{gi}">{spans}</div>')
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
    #subs .g.claro {{ text-shadow: {SOMBRA_CLARO}; }}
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


def _nw(w: str) -> str:
    return re.sub(r"\W", "", w.lower())


def marcar_grande(pal: list[dict], frases: list[str]) -> list[int | None]:
    """Por palabra, el índice de la frase de `enfasis_grande` a la que pertenece (cada aparición, sin solaparse)."""
    marca: list[int | None] = [None] * len(pal)
    toks = [_nw(w["w"]) for w in pal]
    n = 0
    for f in frases:
        ft = [x for x in (_nw(y) for y in f.split()) if x]
        hallada, i = False, 0
        while ft and i + len(ft) <= len(toks):
            if toks[i:i + len(ft)] == ft and all(m is None for m in marca[i:i + len(ft)]):
                for j in range(i, i + len(ft)):
                    marca[j] = n
                n, i, hallada = n + 1, i + len(ft), True
            else:
                i += 1
        if not hallada:
            log(f"⚠ enfasis_grande «{f}»: no aparece en lo que se dice (¿corrección de Whisper pendiente?)")
    return marca


def agrupar_revelado(pal: list[dict], marca: list[int | None], maxp: int = 7) -> list[tuple[list[dict], bool]]:
    """Frases de hasta 7 palabras / 34 caracteres (corta en pausa ≥ 0,3 s o puntuación); cada frase de
    `enfasis_grande` es un grupo propio."""
    grupos: list[tuple[list[dict], bool]] = []
    g: list[dict] = []
    gm: int | None = None
    for i, w in enumerate(pal):
        m = marca[i]
        if g and m != gm:
            lleva: list[dict] = []
            if m is not None and gm is None:         # empieza una frase grande: su artículo o preposición va con ella
                while g and len(lleva) < 2 and g[-1]["w"].lower() in VAN_CON_LO_GRANDE:
                    lleva.insert(0, g.pop())
            if g:
                grupos.append((g, gm is not None))
            g = lleva
        gm = m
        g.append(w)
        if m is None:
            # Un renglón nunca cruza un corte de plano (otra frase, a veces otra persona), haya o no puntuación.
            fin = re.search(r"[.,;:!?…]$", w["w"]) or (i + 1 < len(pal) and pal[i + 1].get("seg") != w.get("seg"))
            pausa = i + 1 < len(pal) and pal[i + 1]["s"] - w["e"] >= 0.3
            if len(g) >= maxp or fin or pausa or len(" ".join(x["w"] for x in g)) >= 34:
                resto = [] if fin else _arrastre(g)
                grupos.append((g, False))
                g = resto
    if g:
        grupos.append((g, gm is not None))
    for k in range(len(grupos) - 1):            # «y» sola (entre dos pausas) abre el grupo siguiente, no cierra el anterior
        g, grande = grupos[k]
        if not grande and len(g) == 1 and g[0]["w"].lower() in NO_CIERRAN and not grupos[k + 1][1]:
            grupos[k + 1] = (g + grupos[k + 1][0], False)
            grupos[k] = ([], False)
    grupos = [x for x in grupos if x[0]]
    out: list[tuple[list[dict], bool]] = []
    for g, grande in grupos:                    # una palabra suelta que cierra la frase vuelve a la anterior si cabe
        if (out and not grande and not out[-1][1] and len(g) == 1 and not re.search(r"[.,;:!?…]$", out[-1][0][-1]["w"])
                and len(" ".join(x["w"] for x in out[-1][0] + g)) <= 46):
            out[-1] = (out[-1][0] + g, False)
        else:
            out.append((g, grande))
    return out


def html_subtitulos_revelado(pal: list[dict], D: dict) -> str:
    """Subtítulos «revelado» (estilo de la editora de JER): frase entera maquetada y cada palabra aparece cuando se
    dice (fundido corto, sin fondo, sin color); la frase se va completa al empezar la siguiente. Las frases de
    `enfasis_grande` (2–3 palabras que cargan la idea) van solas, en mayúsculas, 3× más grandes y letra por letra."""
    W, H = D["W"], D["H"]
    portrait = H > W
    bottom = 540 if portrait else round(H * 0.24)
    if H == 1350:
        bottom = 300
    elif H == W:
        bottom = 190
    size = 62 if portrait else round(H * 0.054)
    maxw = W * (0.74 if portrait else 0.62)        # 9:16: ≥ 140 px a cada lado (íconos de las apps a la derecha)
    base_g = round(min(W, H) * 0.16)
    marca = marcar_grande(pal, D.get("grande") or [])
    grupos = agrupar_revelado(pal, marca)
    claros = planos_claros(D, bottom, size)
    divs, G = [], []
    for gi, (g, big) in enumerate(grupos):
        if big:
            txt = " ".join(w["w"] for w in g).upper()
            txt = re.sub(r"[.,;:!?¿¡…«»\"]", "", txt)
            fs = min(base_g, round(maxw / (max(1, len(txt)) * 0.80)))
            ws = [re.sub(r"[.,;:!?¿¡…«»\"]", "", w["w"]).upper() for w in g]
            corte = None                            # en una línea quedaría chica (< 75 %): dos líneas parejas
            if fs < base_g * 0.75 and len(ws) >= 2:
                corte = min(range(1, len(ws)), key=lambda k: max(len(" ".join(ws[:k])), len(" ".join(ws[k:]))))
                largo = max(len(" ".join(ws[:corte])), len(" ".join(ws[corte:])))
                fs = min(base_g, round(maxw / (largo * 0.80)))
            spans = "".join((("<br>" if wi == corte else " ") if wi else "")
                            + f'<span class="w" id="g{gi}w{wi}">' + "".join(f'<span class="l">{esc(ch)}</span>' for ch in x)
                            + "</span>" for wi, x in enumerate(ws))
            # Dos líneas: la primera queda donde van los subtítulos y la segunda baja (si creciera hacia arriba,
            # en un plano abierto con las caras bajas tapa la barbilla). Nunca bajo el 20 % inferior (botones).
            baja = f";bottom:{max(round(H * 0.2), bottom - round(fs * 0.95))}px" if corte else ""
            cl = " claro" if g[0].get("seg") in claros else ""
            divs.append(f'        <div class="g big{cl}" id="g{gi}" style="font-size:{fs}px{baja}">{spans}</div>')
            G.append({"big": True, "w": [{"s": w["s"], "e": w["e"], "n": len(x)} for w, x in zip(g, ws)]})
        else:
            spans = " ".join(f'<span class="w{" x" if _nw(w["w"]) in D["enfasis"] else ""}" id="g{gi}w{wi}">{esc(w["w"])}</span>'
                             for wi, w in enumerate(g))
            cl = " claro" if g[0].get("seg") in claros else ""
            divs.append(f'        <div class="g{cl}" id="g{gi}">{spans}</div>')
            G.append({"big": False, "w": [{"s": w["s"], "e": w["e"]} for w in g]})
    return f"""<!DOCTYPE html>
<html><head><meta charset="UTF-8"></head><body>
<template>
  <style>
    #subs {{ position: absolute; inset: 0; pointer-events: none; }}
    #subs .g {{ position: absolute; left: 0; right: 0; bottom: {bottom}px; padding: 0 {round((W - maxw) / 2)}px; text-align: center;
               font-family: var(--f-text, "Archivo"), sans-serif; font-weight: 600; font-size: {size}px; line-height: 1.12;
               letter-spacing: -0.02em; color: #fff; visibility: hidden; text-wrap: balance;
               text-shadow: 0 0 2px rgb(0 0 0 / .55), 0 1px 3px rgb(0 0 0 / .45), 0 2px 18px rgb(0 0 0 / .40); }}
    #subs .g.big {{ font-weight: 800; line-height: 0.95; letter-spacing: -0.045em; white-space: nowrap;
                   text-shadow: 0 2px 4px rgb(0 0 0 / .22), 0 4px 30px rgb(0 0 0 / .28); }}
    #subs .g.claro {{ text-shadow: {SOMBRA_CLARO}; }}
    #subs .w {{ display: inline-block; opacity: 0; }}
    #subs .big .w {{ opacity: 1; }}
    #subs .l {{ display: inline-block; opacity: 0; }}
    #subs .w.x {{ color: var(--c-acento, #e2a33c); }}
  </style>
  <div id="subs" data-composition-id="subtitulos" data-width="{W}" data-height="{H}" data-duration="{D['fin_video']}">
{chr(10).join(divs)}
  </div>
  <script>
    const G = {json.dumps(G)};
    const tl = gsap.timeline({{ paused: true }});
    G.forEach((g, gi) => {{
      const el = "#g" + gi, w0 = g.w[0], wN = g.w[g.w.length - 1];
      const a = Math.max(0.05, w0.s - 0.08);
      const sig = G[gi + 1] ? Math.max(0.05, G[gi + 1].w[0].s - 0.08) - 0.02 : wN.e + 0.6;
      const b = Math.max(a + 0.35, Math.min(wN.e + (g.big ? 0.9 : 0.6), sig));
      tl.set(el, {{ visibility: "visible", opacity: 1 }}, a);
      g.w.forEach((w, wi) => {{
        const id = "#g" + gi + "w" + wi;
        if (g.big) {{
          // Letra por letra a lo largo de la palabra dicha (máx. 70 ms por letra).
          const cada = Math.min(0.07, Math.max(0.2, w.e - w.s) / Math.max(1, w.n));
          tl.fromTo(id + " .l", {{ opacity: 0, y: 8 }}, {{ opacity: 1, y: 0, duration: 0.16, ease: "power2.out", stagger: cada }}, w.s - 0.04);
        }} else {{
          tl.fromTo(id, {{ opacity: 0, y: 6 }}, {{ opacity: 1, y: 0, duration: 0.22, ease: "power2.out" }}, w.s - 0.04);
        }}
      }});
      tl.to(el, {{ opacity: 0, duration: 0.14, ease: "power1.in" }}, b - 0.14).set(el, {{ visibility: "hidden" }}, b);
    }});
    window.__timelines["subtitulos"] = tl;
  </script>
</template></body></html>
"""


def html_ventana(ins: dict, k: int, W: int, H: int) -> str:
    """Inserto «ventana»: tarjeta con barra de ventana de macOS (tres puntos y título) con un texto —versículo con su
    referencia, un dato— o una captura (`imagen`). El texto `resaltado` se marca como selección del acento."""
    portrait = H > W
    cid, dur = f"ins{k}", float(ins["dur"])
    ww = round(W * (0.86 if portrait else 0.38))
    m = round(min(W, H) * 0.06)
    pos = ins.get("pos") or ("arriba" if portrait else "arriba-derecha")
    lugares = {"arriba-derecha": f"top:{m}px; right:{m}px;", "arriba-izquierda": f"top:{m}px; left:{m}px;",
               "abajo-derecha": f"bottom:{round(H * 0.30)}px; right:{m}px;",
               "abajo-izquierda": f"bottom:{round(H * 0.30)}px; left:{m}px;",
               "arriba": f"top:{round(H * (0.07 if portrait else 0.06))}px; left:{(W - ww) // 2}px;",
               "centro": f"top:{H // 2}px; left:{(W - ww) // 2}px;"}
    if pos not in lugares:
        sys.exit(f"[video] inserto {k}: pos «{pos}» no existe ({', '.join(lugares)})")
    fs = 44 if portrait else round(H * 0.028)
    if ins.get("_img"):
        cuerpo = f'<img src="{ins["_img"]}" alt="">'
    else:
        texto = esc(ins.get("texto") or "")
        if r := ins.get("resaltado"):
            texto = texto.replace(esc(r), f"<mark>{esc(r)}</mark>", 1)
        ref = f'<div class="ref">{esc(ins["referencia"])}</div>' if ins.get("referencia") else ""
        cuerpo = f'{ref}<div class="txt">{texto}</div>'
    suave = (ins.get("entrada") or "suave") == "suave"
    sel = ins.get("resaltado_color") or "rgb(250 226 140 / .78)"   # selección de texto cálida (como el iPhone)
    return f"""<!DOCTYPE html>
<html><head><meta charset="UTF-8"></head><body>
<template>
  <style>
    #{cid} {{ position: absolute; inset: 0; pointer-events: none; }}
    #{cid} .v {{ position: absolute; {lugares[pos]} width: {ww}px; border-radius: {round(fs * 0.55)}px; overflow: hidden;
               background: #fbfaf8; opacity: 0;
               box-shadow: 0 {round(fs * 0.9)}px {round(fs * 2.2)}px rgb(0 0 0 / .26), 0 2px 6px rgb(0 0 0 / .12); }}
    #{cid} .bar {{ position: relative; height: {round(fs * 1.25)}px; background: #eeebe7; border-bottom: 1px solid #dcd8d3;
                 display: flex; align-items: center; padding: 0 {round(fs * 0.5)}px; gap: {round(fs * 0.22)}px; }}
    #{cid} .bar i {{ width: {round(fs * 0.36)}px; height: {round(fs * 0.36)}px; border-radius: 50%; display: block; }}
    #{cid} .bar .tt {{ position: absolute; left: 0; right: 0; text-align: center; font-family: var(--f-text, "Archivo"), sans-serif;
                     font-weight: 600; font-size: {round(fs * 0.58)}px; color: #8a827c; }}
    #{cid} .body {{ padding: {round(fs * 0.75)}px {round(fs * 0.85)}px {round(fs * 0.9)}px; font-family: var(--f-text, "Archivo"), sans-serif;
                  color: #2a2422; font-size: {fs}px; line-height: 1.42; }}
    #{cid} .body .ref {{ font-weight: 700; margin-bottom: {round(fs * 0.45)}px; }}
    #{cid} .body .txt {{ font-weight: 500; }}
    #{cid} .body img {{ display: block; width: 100%; height: auto; border-radius: {round(fs * 0.2)}px; }}
    #{cid} .body:has(img) {{ padding: {round(fs * 0.3)}px; }}
    #{cid} mark {{ color: inherit; padding: 0 .06em; background-repeat: no-repeat; background-size: 100% 100%;
                 background-color: transparent; -webkit-box-decoration-break: clone; box-decoration-break: clone;
                 background-image: linear-gradient({sel}, {sel}); }}
  </style>
  <div id="{cid}" data-composition-id="{cid}" data-width="{W}" data-height="{H}" data-duration="{dur}">
    <div class="v"><div class="bar"><i style="background:#ff5f57"></i><i style="background:#febc2e"></i><i style="background:#28c840"></i>
      <div class="tt">{esc(ins.get("titulo") or "")}</div></div>
      <div class="body">{cuerpo}</div></div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    const v = "#{cid} .v";
    {'tl.set(v, { yPercent: -50 }, 0);' if pos == "centro" else ''}
    {f'''tl.fromTo(v, {{ opacity: 0, y: 26, scale: 0.96 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.42, ease: "power3.out" }}, 0)
      .fromTo("#{cid} mark", {{ backgroundSize: "0% 100%" }}, {{ backgroundSize: "100% 100%", duration: 0.9, ease: "power1.inOut" }}, 0.45)
      .to(v, {{ opacity: 0, y: -10, duration: 0.25, ease: "power2.in" }}, {max(0.5, dur - 0.25):.3f});''' if suave else
      f'tl.set(v, {{ opacity: 1 }}, 0).set(v, {{ opacity: 0 }}, {max(0.1, dur - 0.04):.3f});'}
    tl.set({{}}, {{}}, {dur});
    window.__timelines["{cid}"] = tl;
  </script>
</template></body></html>
"""


def srt(pal: list[dict]) -> str:
    """Subtítulos como archivo aparte (YouTube, Facebook, accesibilidad): líneas de hasta 7 palabras."""
    def ts(t: float) -> str:
        ms = int(round(max(0.0, t) * 1000))
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    out = []
    for i, g in enumerate(agrupar(pal, maxp=7), 1):
        out += [str(i), f"{ts(g[0]['s'])} --> {ts(g[-1]['e'])}", " ".join(w["w"] for w in g), ""]
    return "\n".join(out)


def html_rotulos(D: dict) -> str:
    """Rótulos (lower thirds): quién habla. Chip a 9° (el ángulo de JER), nombre en Archivo expandida y su papel
    debajo. En 16:9 abajo a la izquierda; en vertical, encima de la zona de subtítulos."""
    W, H = D["W"], D["H"]
    portrait = H > W
    m = round(W * 0.074)
    bottom = 980 if portrait else (270 if D["subs"] else m)
    size = 54 if portrait else 46
    items, js = [], []
    for k, r in enumerate(D["rotulos"]):
        items.append(f'    <div class="r" id="r{k}"><div class="n">{esc(r.get("nombre", ""))}</div>'
                     + (f'<div class="c">{esc(r["cargo"])}</div>' if r.get("cargo") else "") + "</div>")
        js.append({"t": float(r.get("t", 0.5)), "dur": float(r.get("dur", 4.0))})
    return f"""<!DOCTYPE html>
<html><head><meta charset="UTF-8"></head><body>
<template>
  <style>
    #rot {{ position: absolute; inset: 0; pointer-events: none; }}
    #rot .r {{ position: absolute; left: {m}px; bottom: {bottom}px; opacity: 0; visibility: hidden;
              transform: skewX(calc(-1 * var(--t-angulo, 9deg))); }}
    #rot .n {{ display: inline-block; background: var(--c-claro, #f4ead8); color: var(--c-sobre-claro, #1c1414);
              font-family: var(--f-text, "Archivo"), sans-serif; font-weight: 800; font-style: italic;
              font-stretch: 125%; text-transform: uppercase; letter-spacing: .02em; font-size: {size}px;
              line-height: 1; padding: .22em .45em .2em; border-left: .22em solid var(--c-acento, #8c1e1f); }}
    #rot .c {{ display: block; width: fit-content; margin-top: .3em; background: var(--c-fondo, #16233f);
              color: var(--c-sobre-fondo, #fff); font-family: var(--f-text, "Archivo"), sans-serif; font-weight: 600;
              font-size: {round(size * 0.52)}px; letter-spacing: .06em; text-transform: uppercase;
              padding: .35em .8em; }}
  </style>
  <div id="rot" data-composition-id="rotulos" data-width="{W}" data-height="{H}" data-duration="{D['fin_video']}">
{chr(10).join(items)}
  </div>
  <script>
    const R = {json.dumps(js)};
    const tl = gsap.timeline({{ paused: true }});
    R.forEach((r, k) => {{
      const el = "#r" + k;
      tl.set(el, {{ visibility: "visible" }}, r.t)
        .fromTo(el, {{ opacity: 0, x: -60 }}, {{ opacity: 1, x: 0, duration: 0.45, ease: "power3.out" }}, r.t)
        .fromTo(el + " .c", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "power2.out" }}, r.t + 0.18)
        .to(el, {{ opacity: 0, x: -30, duration: 0.3, ease: "power2.in" }}, r.t + r.dur - 0.3)
        .set(el, {{ visibility: "hidden" }}, r.t + r.dur);
    }});
    tl.set({{}}, {{}}, {D['fin_video']});
    window.__timelines["rotulos"] = tl;
  </script>
</template></body></html>
"""


def html_gancho(D: dict) -> str:
    W, H = D["W"], D["H"]
    g = D.get("gancho") or ""
    portrait = H > W
    top = 270 if portrait else 90   # 9:16: bajo el 14 % superior (interfaz de Reels) y sobre la cabeza con ≤ 2 líneas
    return f"""<!DOCTYPE html>
<html><head><meta charset="UTF-8"></head><body>
<template>
  <style>
    #gancho {{ position: absolute; inset: 0; pointer-events: none; }}
    #gancho .t {{ position: absolute; left: 0; right: 0; top: {top}px; padding: 0 {round(W * 0.08)}px; text-align: center;
                 text-wrap: balance; }}
    #gancho .t span {{ display: inline; font-family: var(--f-display, "Archivo"), serif; font-weight: 700;
                      font-size: {76 if portrait else 72}px; line-height: 1.12; color: var(--c-sobre-claro, #1c1414);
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
    """Cierre de JER, minimalista: fondo de la campaña (textura) con viñeta, a lo sumo un objeto neutro que asoma
    por un borde, y en este orden: el logo JER → el lema «Mi casa, *mi familia.*» con la palabra resaltada en una
    caja recta (el resaltado del sistema de diseño, sin trazo) → el dato debajo, en mono (el CTA del short).
    Colores por rol de la capa de tokens; sin efecto de sonido. Config: `video.cierre` de los tokens, pisada por
    `"cierre": {…}` del short (lema, resaltado, fondo, objetos, dur)."""
    W, H = D["W"], D["H"]
    C = D.get("cierre") or {}
    cta = (D.get("cta") or "") if C.get("dato") else ""     # el dato debajo del lema: solo si se pide
    m = min(W, H)
    portrait = H > W
    lw = round(m * (0.34 if portrait else 0.22))
    lema_px = round(m * (0.105 if portrait else 0.075))
    dato_px = round(m * (0.032 if portrait else 0.026))
    fondo = (f'background: var(--c-fondo, #4a1420) url({C["fondo"]}) center / cover no-repeat;' if C.get("fondo")
             else "background: var(--c-fondo, #4a1420);")
    lema = C.get("lema") or ""
    res = C.get("resaltado") or ""
    if res and res in lema:
        a, b = lema.split(res, 1)
        lema_html = (f'{esc(a)}<span class="res"><span class="caja"></span><span class="txt">{esc(res)}</span>'
                     f'</span>{esc(b)}')
    else:
        lema_html = esc(lema)
    # «Mi casa, mi familia» en dos líneas: corta después de la coma.
    lema_html = lema_html.replace(", ", ",<br>", 1)
    objs, js_objs = [], []
    for k, ob in enumerate(C.get("objetos", [])[:1], 1):          # minimalismo: un objeto como máximo
        pos = f"left: {ob.get('x', 50)}%; width: {ob.get('w', 20)}%;"
        pos += f" top: {ob['top']}%;" if "top" in ob else f" bottom: {ob.get('bottom', 0)}%;"
        objs.append(f'    <img class="ob" id="c-o{k}" src="{ob["src"]}" style="{pos}" alt="">')
        js_objs.append({"id": f"#c-o{k}", "rot": ob.get("rot", 0)})
    return f"""<!DOCTYPE html>
<html><head><meta charset="UTF-8"></head><body>
<template>
  <style>
    @font-face {{ font-family: "Geist Mono"; src: url("assets/fonts/GeistMono.woff2"); font-weight: 100 900; font-display: block; }}
    #cierre {{ position: absolute; inset: 0; opacity: 0; overflow: hidden; }}
    #c-fondo {{ position: absolute; inset: 0; {fondo} }}
    #c-vineta {{ position: absolute; inset: 0; background: radial-gradient(80% 62% at 50% 45%, transparent 35%, rgb(0 0 0 / .5)); }}
    #cierre .ob {{ position: absolute; transform: translateX(-50%); filter: drop-shadow(0 {round(H * 0.008)}px {round(H * 0.014)}px rgb(0 0 0 / .45)); }}
    #c-centro {{ position: absolute; left: 0; right: 0; top: {46 if portrait else 50}%; transform: translateY(-50%); display: flex;
                flex-direction: column; align-items: center; text-align: center; }}
    #c-logo {{ width: {lw}px; height: {round(lw * 0.37)}px; background: var(--c-sobre-fondo, #f3e8dc);
              -webkit-mask: url(assets/jer.svg) center / contain no-repeat; mask: url(assets/jer.svg) center / contain no-repeat; }}
    #c-lema {{ margin-top: {round(m * 0.075)}px; font-family: var(--f-text, "Archivo"), sans-serif; font-weight: 600;
              font-size: {lema_px}px; line-height: 1.02; letter-spacing: -0.035em; color: var(--c-sobre-fondo, #f3e8dc); }}
    #c-lema .res {{ position: relative; display: inline-block; padding: 0 .16em; margin-left: .04em; }}
    #c-lema .caja {{ position: absolute; inset: .06em 0 .02em 0; background: var(--c-claro, #f3e8dc); transform-origin: 0 50%; }}
    #c-lema .txt {{ position: relative; font-style: italic; font-weight: 800; color: var(--c-sobre-claro, #6e1a2a); }}
    #c-dato {{ margin-top: {round(m * 0.06)}px; font-family: "Geist Mono", monospace; font-weight: 500; font-size: {dato_px}px;
              letter-spacing: .08em; text-transform: uppercase; color: var(--c-sobre-fondo, #f3e8dc); opacity: .85; max-width: 82%;
              text-wrap: balance; }}
  </style>
  <div id="cierre" data-composition-id="cierre" data-width="{W}" data-height="{H}" data-duration="{dur + 0.4:.3f}">
    <div id="c-fondo"></div>
{chr(10).join(objs)}
    <div id="c-vineta"></div>
    <div id="c-centro">
      <div id="c-logo"></div>
      <div id="c-lema">{lema_html}</div>
      {f'<div id="c-dato">{esc(cta)}</div>' if cta else ""}
    </div>
  </div>
  <script>
    const O = {json.dumps(js_objs)}, T = {dur + 0.4:.3f}, H = {H};
    const tl = gsap.timeline({{ paused: true }});
    // 1. Fondo. 2. JER solo, al centro del bloque. 3. El logo sube a su sitio y entra el lema; el resaltado crece
    // de izquierda a derecha. 4. El dato.
    const centro = document.querySelector("#c-centro"), logo = document.querySelector("#c-logo");
    const baja = centro.offsetHeight / 2 - logo.offsetHeight / 2;
    tl.to("#cierre", {{ opacity: 1, duration: 0.4, ease: "power1.inOut" }}, 0)
      .fromTo("#c-fondo", {{ scale: 1.06 }}, {{ scale: 1, duration: T, ease: "power1.out" }}, 0)
      .set("#c-lema", {{ opacity: 0 }}, 0)
      .fromTo("#c-logo", {{ opacity: 0, y: baja + 18, scale: 0.96 }}, {{ opacity: 1, y: baja, scale: 1, duration: 0.6, ease: "power3.out" }}, 0.25)
      .to("#c-logo", {{ y: 0, duration: 0.6, ease: "power3.inOut" }}, 1.05)
      .fromTo("#c-lema", {{ opacity: 0, y: 16 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "power3.out" }}, 1.3)
      .fromTo("#c-lema .caja", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.52, ease: "expo.out" }}, 1.55);
    {'tl.fromTo("#c-dato", { opacity: 0, y: 10 }, { opacity: 0.85, y: 0, duration: 0.5, ease: "power2.out" }, 2.0);' if cta else ""}
    O.forEach((o) => {{
      tl.fromTo(o.id, {{ y: 0.05 * H, opacity: 0, rotation: o.rot }}, {{ y: 0, opacity: 1, rotation: o.rot, duration: 1.4, ease: "power3.out" }}, 0.5);
    }});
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
    look = json.loads((p / "short.json").read_text()).get("look") or "jer"
    log(f"acabado JER (look «{look}» + grano) y sonido masterizado a −14 LUFS…")
    aud = p / "renders" / "audio.m4a"
    a_i, a_pk = audio_master(crudo, aud)
    log(f"audio: {a_i} LUFS · pico {a_pk} dBFS")
    run(["ffmpeg", "-v", "error", "-y", "-i", str(crudo), "-i", str(aud), "-map", "0:v:0", "-map", "1:a:0",
         "-vf", LOOKS[look]["final"], "-c:v", "libx264", "-crf", "22" if borrador else "18",
         "-maxrate", "16M", "-bufsize", "32M", "-preset", "slow", "-profile:v", "high", "-tune", "grain", "-c:a", "copy",
         "-movflags", "+faststart", str(final)])
    aud.unlink(missing_ok=True)
    crudo.unlink(missing_ok=True)
    if (p / "subtitulos.srt").exists():
        shutil.copy2(p / "subtitulos.srt", final.with_suffix(".srt"))
    m = probe(final)
    log(f"→ {final.relative_to(ROOT)} · {m['duracion']} s · {m['ancho']}×{m['alto']} · "
        f"{final.stat().st_size / 1e6:.1f} MB")
    if not borrador:
        copia_drive(final)
        marcar_plan(sid, p)
    return final


DRIVE_MB = 6.8          # el conector de Drive sube hasta 10 MB en base64 (≈ 7 MB de archivo)
DRIVE_KBPS_1080 = 2500  # por debajo de esto, 1080 se ve peor que 720 bien codificado


def copia_drive(final: Path) -> Path:
    """Copia de entrega para Drive (≤ DRIVE_MB): dos pasadas a la tasa que cabe; si la tasa no alcanza para el
    tamaño nativo, baja el lado corto a 720 (la fuente son proxies de 720p: no se pierde detalle real)."""
    m = probe(final)
    dst = final.with_name(f"{final.stem}-drive.mp4")
    kbps = int(DRIVE_MB * 8000 / m["duracion"]) - 200   # el audio va tal cual (AAC 192k, ya masterizado)
    vf = []
    if kbps < DRIVE_KBPS_1080 and min(m["ancho"], m["alto"]) > 720:
        vf = ["-vf", "scale=720:-2:flags=lanczos" if m["ancho"] < m["alto"] else "scale=-2:720:flags=lanczos"]
    log_pass = final.with_name(f".{final.stem}-2pass")
    comun = ["-c:v", "libx264", "-b:v", f"{kbps}k", "-maxrate", f"{int(kbps * 1.5)}k", "-bufsize", f"{kbps * 2}k",
             "-preset", "slow", "-profile:v", "high", "-pix_fmt", "yuv420p", "-passlogfile", str(log_pass)]
    run(["ffmpeg", "-v", "error", "-y", "-i", str(final), *vf, *comun, "-pass", "1", "-an", "-f", "null", "-"])
    run(["ffmpeg", "-v", "error", "-y", "-i", str(final), *vf, *comun, "-pass", "2",
         "-c:a", "copy", "-movflags", "+faststart", str(dst)])
    for f in final.parent.glob(f"{log_pass.name}*"):
        f.unlink()
    md = probe(dst)
    mb = dst.stat().st_size / 1e6
    log(f"→ copia para Drive {dst.name} · {md['ancho']}×{md['alto']} · {kbps} kb/s · {mb:.1f} MB")
    if mb > 7:
        log(f"⚠ la copia para Drive pesa {mb:.1f} MB (> 7): no se podrá subir desde Claude")
    return dst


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


REFS = ROOT / "shorts/_kit/referencias"
ZONAS = [["arriba-izquierda", "arriba", "arriba-derecha"], ["izquierda", "centro", "derecha"],
         ["abajo-izquierda", "abajo", "abajo-derecha"]]
CLAVES_COLOR = ("YLOW", "YAVG", "YHIGH", "UAVG", "VAVG", "SATAVG")


def color_medido(src: Path, tmp: Path) -> dict:
    """Mediana por clave de signalstats (1 cuadro por segundo): Y = luminancia (YLOW/YHIGH = percentiles 10/90),
    U/V = tinte (U < 128 amarillo, V > 128 rojo/rosado), SATAVG = saturación media."""
    run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-an", "-vf",
         f"fps=1,scale=480:-2,signalstats,metadata=print:file={tmp}", "-f", "null", "-"])
    vals: dict[str, list[float]] = {k: [] for k in CLAVES_COLOR}
    for line in tmp.read_text().splitlines():
        if m := re.match(r"lavfi\.signalstats\.(\w+)=(-?[\d.]+)", line):
            if m.group(1) in vals:
                vals[m.group(1)].append(float(m.group(2)))
    tmp.unlink(missing_ok=True)
    return {k: round(statistics.median(v), 1) for k, v in vals.items() if v}


def apariciones(src: Path, cortes_t: list[float], fps: int = 10) -> list[dict]:
    """Gráficos que entran y salen sin cambio de plano (tarjetas, capturas, títulos grandes): saltos de brillo en
    una zona de una grilla 3×3 sin que cambie el resto del cuadro. Devuelve {zona, entra, sale, delta}."""
    import numpy as np
    W_, H_ = 96, 54
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-an", "-vf", f"fps={fps},scale={W_}:{H_},format=gray",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H_, W_).astype(np.float32)
    celdas = fr.reshape(len(fr), 3, H_ // 3, 3, W_ // 3).mean(axis=(2, 4))       # (n, 3, 3)
    abiertos: dict[tuple[int, int], tuple[float, float]] = {}
    out = []
    for i in range(1, len(fr)):
        t = round(i / fps, 2)
        if any(abs(t - c) < 0.25 for c in cortes_t):
            continue
        dif = celdas[i] - celdas[i - 1]
        for r in range(3):
            for c in range(3):
                otras = np.abs(np.delete(dif.flatten(), r * 3 + c))
                if abs(dif[r, c]) >= 10 and otras.mean() < 4:
                    if (r, c) in abiertos and np.sign(dif[r, c]) != np.sign(abiertos[(r, c)][1]):
                        t0, d0 = abiertos.pop((r, c))
                        out.append({"zona": ZONAS[r][c], "entra": t0, "sale": t, "dur": round(t - t0, 2),
                                    "delta": round(float(d0), 1)})
                    elif (r, c) not in abiertos:
                        abiertos[(r, c)] = (t, float(dif[r, c]))
    for (r, c), (t0, d0) in abiertos.items():
        out.append({"zona": ZONAS[r][c], "entra": t0, "sale": None, "dur": None, "delta": round(d0, 1)})
    return sorted(out, key=lambda x: x["entra"])


FICHA_REF = """# Referencia: {slug}

> Ficha de una referencia de edición (la escribe /jer-edicion mirando las hojas y `medidas.json`).
> Origen: {origen} · {dur} s · {res} · {fps} fps

## Qué es y por qué importa
<!-- quién lo hizo, para qué pieza, qué lo hace bueno en una frase -->

## Lo medido
<!-- números de medidas.json traducidos: ritmo (planos/min), color, audio, apariciones de gráficos -->

## Lo observado (hojas)
| Recurso | Qué hace | Tiempos | Cómo lo hace (tamaño, posición, animación) |
|---|---|---|---|

## Qué adoptamos y dónde quedó
| Aprendizaje | Destino (kit / opción del motor / oficio.md / nada) | Estado |
|---|---|---|

## Lo que NO se copia
"""


def referencia(entrada: str, slug: str, contra: str | None, con_texto: bool) -> None:
    """Mide una referencia de edición (un video que alguien editó bien) para traducirla a kits y reglas."""
    if con_texto:
        _cuda_reexec()
    src = Path(entrada).expanduser().resolve()
    if not src.exists():
        sys.exit(f"[video] no existe {src}")
    d = REFS / slug
    (d / "hojas").mkdir(parents=True, exist_ok=True)
    m = probe(src)
    tags = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                      "stream=codec_name,color_transfer,color_primaries,pix_fmt,bit_rate", "-of", "json",
                                      str(src)], capture_output=True, text=True).stdout)["streams"][0]
    log("cortes de escena, color, audio y gráficos…")
    cortes_t = cortes_escena(src)
    color = color_medido(src, d / "hojas/.stats.txt")
    i_lufs, pico = lufs(src) if m["audio"] else (None, None)
    sil = silencios(src) if m["audio"] else []
    graf = apariciones(src, cortes_t)
    planos = len(cortes_t) + 1
    medidas = {"origen": src.name, "duracion": m["duracion"], "resolucion": f"{m['ancho']}x{m['alto']}", "fps": m["fps"],
               "video": tags, "cortes": cortes_t, "planos": planos,
               "plano_medio_s": round(m["duracion"] / planos, 2), "planos_por_min": round(planos * 60 / m["duracion"], 1),
               "color": color, "audio": {"lufs": i_lufs, "pico_dbtp": pico, "silencios": sil},
               "apariciones": graf, "medido": dt.datetime.now().isoformat(timespec="seconds")}
    # Hojas densas: 4 cuadros por segundo, 28 por hoja (7 s), con el tiempo de cada cuadro.
    for f in (d / "hojas").glob("hoja_*.jpg"):
        f.unlink()
    run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-an", "-vf",
         "fps=4,scale=480:-2,drawtext=text='%{pts\\:hms}':x=8:y=8:fontsize=18:fontcolor=white:box=1:boxcolor=black@0.5,"
         "tile=4x7", str(d / "hojas/hoja_%02d.jpg")])
    if con_texto and m["audio"]:
        wav = d / "hojas/audio.wav"
        run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vn", "-ac", "1", "-ar", "16000", str(wav)])
        tr = transcribir(wav, None, "large-v3")
        wav.unlink(missing_ok=True)
        (d / "palabras.json").write_text(json.dumps(tr, ensure_ascii=False, indent=1) + "\n")
        medidas["palabras_por_s"] = round(sum(len(s["palabras"]) for s in tr["segmentos"]) / m["duracion"], 2)
    if contra:
        c = color_medido(Path(contra).expanduser(), d / "hojas/.stats2.txt")
        medidas["contra"] = {"archivo": Path(contra).name, "color": c,
                             "diferencia": {k: round(c[k] - color[k], 1) for k in color if k in c}}
    (d / "medidas.json").write_text(json.dumps(medidas, ensure_ascii=False, indent=1) + "\n")
    if not (d / "ficha.md").exists():
        (d / "ficha.md").write_text(FICHA_REF.format(slug=slug, origen=src.name, dur=m["duracion"],
                                                     res=medidas["resolucion"], fps=m["fps"]))
    log(f"{d.relative_to(ROOT)}: {m['duracion']} s · {planos} planos ({medidas['planos_por_min']}/min) · "
        f"color Y {color.get('YLOW')}/{color.get('YAVG')}/{color.get('YHIGH')} sat {color.get('SATAVG')} "
        f"U {color.get('UAVG')} V {color.get('VAVG')} · audio {i_lufs} LUFS pico {pico} · {len(graf)} apariciones")
    for g in graf:
        log(f"  gráfico {g['zona']}: {g['entra']} → {g['sale']} s")
    if contra:
        log(f"  contra {Path(contra).name}: {medidas['contra']['diferencia']}")
    log(f"mirar {len(list((d / 'hojas').glob('hoja_*.jpg')))} hojas en {(d / 'hojas').relative_to(ROOT)}/ y llenar ficha.md")


def audio_master(src: Path, dst: Path) -> tuple[float, float]:
    """Masteriza el audio del render como lo haría un ingeniero: ganancia + limitador sobremuestreado ×4 (pico real),
    codifica AAC, MIDE el resultado y corrige ganancia y techo hasta −14 ± 0,5 LUFS con pico ≤ −1,5 dBFS (≤ 6 vueltas,
    solo audio: segundos). Ninguna receta fija acierta: el limitador se come 0,5–1 dB en voces con mucho pico y el
    AAC sube el pico real 0,5–1,5 dB. Devuelve (LUFS, pico) finales."""
    i0, _ = lufs(src)
    gan = LUFS - (i0 if i0 is not None else LUFS)
    techo = -3.0                                   # el AAC nativo de ffmpeg sube el pico real 1–1,7 dB
    mejor: tuple[float, float, float, float] | None = None
    res = (i0, None)
    for _ in range(6):
        af = (f"volume={gan:.2f}dB,aresample=192000,alimiter=limit={10 ** (techo / 20):.4f}:attack=2:release=60:"
              "level=disabled,aresample=48000")
        run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vn", "-af", af, "-c:a", "aac", "-b:a", "192k",
             "-ar", "48000", str(dst)])
        i, pk = lufs(dst)
        if i is None or pk is None:
            break
        error = abs(i - LUFS) + max(0.0, pk + 1.5) * 2
        if mejor is None or error < mejor[0]:
            mejor = (error, gan, techo, 0.0)
            shutil.copy2(dst, dst.with_suffix(".mejor.m4a"))
            res = (i, pk)
        if abs(i - LUFS) <= 0.5 and pk <= -1.5:
            break
        gan += LUFS - i
        if pk > -1.5:
            techo -= pk + 1.6
    mejor_f = dst.with_suffix(".mejor.m4a")
    if mejor_f.exists():
        mejor_f.replace(dst)
    return res


def revisar(sid: str) -> None:
    from PIL import Image, ImageDraw, ImageFont
    p = short_dir(sid)
    vids = sorted((x for x in (p / "renders").glob(f"{sid}*.mp4") if not x.stem.endswith("-drive")),
                  key=lambda x: x.stat().st_mtime)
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
    if i is not None and abs(i - LUFS) > 1.0:
        av.append(f"volumen integrado {i} LUFS (meta {LUFS})")
    if pk is not None and pk > -1.4:
        av.append(f"pico {pk} dBFS (> −1,5)")
    largos = [w for w in info["palabras"] if len(w["w"]) > 16]
    if largos and info.get("subtitulos", True):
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
    tomas = {t["id"]: enderezar(t) for t in json.loads((d / "fuente.json").read_text())["tomas"]}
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
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{tt:.3f}", "-i", tomas[tid]["archivo"], "-vf", rot_vf(tomas[tid]) + "null", "-frames:v", "1",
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

def realinear(slug: str, tid: str, a: float, b: float, modelo: str = "large-v3") -> None:
    """Re-transcribe [a, b] de una toma por partes (cortando en los silencios, sin VAD) y reemplaza esas palabras
    en transcripcion.json. Para cuando Whisper, en la pasada completa, estira una palabra sobre una traba o se
    desfasa (aviso «palabra estirada» de `cortes`)."""
    from faster_whisper import WhisperModel
    d = fuente_dir(slug)
    toma = next(t for t in json.loads((d / "fuente.json").read_text())["tomas"] if t["id"] == tid)
    an = json.loads((d / "tomas" / tid / "analisis.json").read_text())
    cortes_s = [round((x[0] + x[1]) / 2, 2) for x in an.get("silencios", []) if a < (x[0] + x[1]) / 2 < b]
    bordes = [a, *cortes_s, b]
    tramos, ini = [], bordes[0]                 # tramos de 3–15 s: cada uno corta en un silencio
    for x in bordes[1:]:
        if x - ini >= 3 or x == b:
            tramos.append((ini, x))
            ini = x
    try:
        m = WhisperModel(modelo, device="cuda", compute_type="float16")
    except Exception:  # noqa: BLE001
        m = WhisperModel(modelo, device="cpu", compute_type="int8")
    nuevas = []
    with tempfile.TemporaryDirectory() as tmp:
        for i, (t0, t1) in enumerate(tramos):
            wav = Path(tmp) / f"{i}.wav"
            run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.3f}", "-t", f"{t1 - t0:.3f}", "-i", toma["archivo"],
                 "-ac", "1", "-ar", "16000", str(wav)])
            segs, _ = m.transcribe(str(wav), language="es", word_timestamps=True, beam_size=5,
                                   condition_on_previous_text=False)
            for sg in segs:
                for w in sg.words or []:
                    nuevas.append({"w": w.word.strip(), "s": round(t0 + w.start, 3), "e": round(t0 + w.end, 3),
                                   "p": round(w.probability, 2)})
    f = d / "tomas" / tid / "transcripcion.json"
    tr = json.loads(f.read_text())
    resto = []
    for sg in tr["segmentos"]:
        ws = [w for w in sg["palabras"] if not (a <= w["s"] < b)]
        if ws:
            resto.append({**sg, "palabras": ws, "texto": " ".join(w["w"] for w in ws), "s": ws[0]["s"], "e": ws[-1]["e"]})
    if nuevas:
        resto.append({"s": nuevas[0]["s"], "e": nuevas[-1]["e"], "texto": " ".join(w["w"] for w in nuevas),
                      "palabras": nuevas, "no_voz": 0.0, "realineado": f"{a:.2f}–{b:.2f} en {len(tramos)} tramos"})
    tr["segmentos"] = sorted(resto, key=lambda x: x["s"])
    f.write_text(json.dumps(tr, ensure_ascii=False))
    largas = [w for w in nuevas if w["e"] - w["s"] > 1.5]
    log(f"{tid} {a:.1f}–{b:.1f}: {len(nuevas)} palabras en {len(tramos)} tramos"
        + (f" · ⚠ aún estiradas: {', '.join(w['w'] for w in largas)}" if largas else ""))
    log("texto: " + " ".join(w["w"] for w in nuevas)[:400])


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
    ro = sub.add_parser("rotar", help="tomas con la cámara girada (sin metadato): 90 antihorario, -90 horario, 0 quita")
    ro.add_argument("slug")
    ro.add_argument("tomas", help="t33,t34,…")
    ro.add_argument("grados", type=int, choices=[90, -90, 180, 0])
    c = sub.add_parser("cortes")
    c.add_argument("slug")
    a = sub.add_parser("armar")
    a.add_argument("slug")
    a.add_argument("short")
    a.add_argument("--formato", choices=list(FORMATOS), help="por defecto el del tipo: video → 16x9, el resto → 9x16")
    a.add_argument("--kit")
    a.add_argument("--musica")
    a.add_argument("--sin-subtitulos", action="store_true", help="no quemarlos (el .srt sale igual)")
    r = sub.add_parser("render")
    r.add_argument("short")
    r.add_argument("--borrador", action="store_true")
    v = sub.add_parser("revisar")
    v.add_argument("short")
    po = sub.add_parser("portada")
    po.add_argument("short")
    rl = sub.add_parser("realinear", help="re-transcribe un tramo desalineado de una toma (por partes, sin VAD)")
    rl.add_argument("slug")
    rl.add_argument("toma")
    rl.add_argument("desde", type=float)
    rl.add_argument("hasta", type=float)
    en = sub.add_parser("entrega", help="rehace la copia ≤ 7 MB para Drive de un render existente")
    en.add_argument("short")
    rf = sub.add_parser("referencia", help="mide un video de referencia → shorts/_kit/referencias/<slug>/")
    rf.add_argument("archivo")
    rf.add_argument("--slug", required=True)
    rf.add_argument("--contra", help="otro video (p. ej. nuestro render) para comparar el color")
    rf.add_argument("--texto", action="store_true", help="transcribir (Whisper) para medir el ritmo del habla")
    x = ap.parse_args()
    if x.cmd == "ingerir":
        ingerir(x.entradas, x.slug, x.tipo, x.vocab, x.modelo, x.forzar)
    elif x.cmd == "rotar":
        rotar(x.slug, x.tomas.split(","), x.grados)
    elif x.cmd == "cortes":
        cortes(x.slug)
    elif x.cmd == "armar":
        armar(x.slug, x.short, x.formato, x.kit, x.musica, x.sin_subtitulos)
    elif x.cmd == "render":
        render(x.short, x.borrador)
    elif x.cmd == "revisar":
        revisar(x.short)
    elif x.cmd == "portada":
        portada(x.short)
    elif x.cmd == "realinear":
        _cuda_reexec()
        realinear(x.slug, x.toma, x.desde, x.hasta)
    elif x.cmd == "entrega":
        copia_drive(ROOT / "shorts" / x.short / "renders" / f"{x.short}.mp4")
    elif x.cmd == "referencia":
        referencia(x.archivo, x.slug, x.contra, x.texto)
    return 0


if __name__ == "__main__":
    sys.exit(main())
