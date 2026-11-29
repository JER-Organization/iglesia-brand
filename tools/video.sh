#!/usr/bin/env bash
# Envoltorio de tools/video.py: entorno efímero con uv (no instala nada global).
# faster-whisper + ruedas de cuBLAS/cuDNN (la GPU funciona sin CUDA toolkit) · OpenCV (rostros, nitidez) ·
# Pillow (hojas) · Playwright solo porque render.py lo importa. HyperFrames va fijo en video.py (npx).
exec uv run --quiet --no-project --python 3.11 \
  --with "faster-whisper>=1.1" --with "nvidia-cublas-cu12" --with "nvidia-cudnn-cu12==9.*" \
  --with "opencv-python-headless<5" --with "mediapipe==0.10.14" --with pillow --with numpy --with "playwright==1.54.0" \
  python "$(dirname "$0")/video.py" "$@"
