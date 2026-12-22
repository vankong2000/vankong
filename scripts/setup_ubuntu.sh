#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
echo "[1/4] Installing system packages (FFmpeg, Blender, OpenGL runtime)..."
sudo apt-get update
sudo apt-get install -y python3 python3-venv python3-pip ffmpeg blender libegl1 libgl1 libxrender1 libxi6 libxkbcommon0 libsm6
echo "[2/4] Creating isolated Python environment..."
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip setuptools wheel
echo "[3/4] Installing IF OXYGEN and Python dependencies..."
python -m pip install -e .
python -m pip install pytest
echo "[4/4] Verifying installation..."
python -c "import cv2, numpy, yaml, if_oxygen; print('Python dependencies: OK')"
ffmpeg -version | head -n 1
blender --version | head -n 1
pytest -q
echo "IF OXYGEN setup complete. Activate with: source .venv/bin/activate"
