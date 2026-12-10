#!/usr/bin/env bash
# Envoltorio de tools/video.py: entorno efímero con uv (no instala nada global).
# faster-whisper + ruedas de cuBLAS/cuDNN solo en Linux (GPU NVIDIA sin CUDA toolkit; sin GPU va en CPU) · OpenCV (rostros, nitidez) ·
# Pillow (hojas) · Playwright solo porque render.py lo importa. HyperFrames va fijo en video.py (npx).
exec uv run --quiet --no-project --python 3.11 \
  --with "faster-whisper>=1.1" \
  --with "nvidia-cublas-cu12; sys_platform == 'linux'" --with "nvidia-cudnn-cu12==9.*; sys_platform == 'linux'" \
  --with "opencv-python-headless<5" --with "mediapipe==0.10.21" --with pillow --with numpy --with "playwright==1.54.0" \
  python "$(dirname "$0")/video.py" "$@"
