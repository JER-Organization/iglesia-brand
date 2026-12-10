#!/usr/bin/env python3
"""Genera un FONDO con Nano Banana Pro (Gemini). Nunca texto ni logo: eso lo pone la plantilla.

Uso (la clave GEMINI_API_KEY sale de `.env` o del entorno; ver .env.example):
    tools/gen_image.sh "<prompt>" --out posts/<post>/assets/fondo.png [--aspect 4:5] [--size 2K]
                       [--ref ruta.jpg ...] [--model gemini-3-pro-image]

Aspectos: 1:1 2:3 3:2 3:4 4:3 4:5 5:4 9:16 16:9 21:9. Tamaño: 1K, 2K o 4K.
Multiformato: UN fondo por formato (fondo_feed, fondo_story…), no un recorte del mismo. Se genera
primero uno y los demás con --ref a ese, pidiendo «same scene, only the framing changes». Probado
2026-11-23: recortar un 9:16 a 4:5, 1:1 o 16:9 deja el texto encima del sujeto.
"""
from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from jer_env import clave  # noqa: E402

# Se agrega a todo prompt: el modelo tiende a meter letras, marcas de agua y marcos.
GUARD = (
    " Absolutely no text, letters, numbers, words, signage, logos, watermarks, captions, "
    "borders or frames anywhere in the image. Photographic quality, natural film grain."
)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("prompt")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--aspect", default="4:5")
    ap.add_argument("--size", default="2K")
    ap.add_argument("--ref", type=Path, action="append", default=[], help="imagen de referencia (estilo/composición)")
    ap.add_argument("--model", default="gemini-3-pro-image")
    a = ap.parse_args()

    key = clave("GEMINI_API_KEY", "generar imágenes con Gemini")

    parts: list[dict] = [{"text": a.prompt.strip() + GUARD}]
    for r in a.ref:
        mime = mimetypes.guess_type(r)[0] or "image/jpeg"
        parts.append({"inline_data": {"mime_type": mime, "data": base64.b64encode(r.read_bytes()).decode()}})

    body = {
        "contents": [{"parts": parts}],
        "generationConfig": {
            "responseModalities": ["IMAGE"],
            "imageConfig": {"aspectRatio": a.aspect, "imageSize": a.size},
        },
    }
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{a.model}:generateContent",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": key},
    )
    try:
        with urllib.request.urlopen(req, timeout=240) as resp:
            data = json.load(resp)
    except urllib.error.HTTPError as e:
        sys.exit(f"[gen] HTTP {e.code}: {e.read().decode()[:600]}")

    for cand in data.get("candidates", []):
        for p in cand.get("content", {}).get("parts", []):
            if "inlineData" in p:
                a.out.parent.mkdir(parents=True, exist_ok=True)
                raw = base64.b64decode(p["inlineData"]["data"])
                ext = {"image/png": ".png", "image/jpeg": ".jpg"}.get(p["inlineData"].get("mimeType"), ".png")
                out = a.out.with_suffix(ext)
                out.write_bytes(raw)
                # Se guarda el prompt al lado: un fondo sin su prompt no se puede rehacer.
                out.with_suffix(".prompt.txt").write_text(f"model={a.model} aspect={a.aspect} size={a.size}\n\n{a.prompt}\n")
                print(f"[gen] {out}  ({len(raw)//1024} KB)")
                return 0
    reason = [c.get("finishReason") for c in data.get("candidates", [])]
    sys.exit(f"[gen] sin imagen. finishReason={reason} promptFeedback={data.get('promptFeedback')}")


if __name__ == "__main__":
    sys.exit(main())
