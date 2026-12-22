# IF OXYGEN — WHAT IF? Production Engine

A deterministic 60FPS production engine for IF OXYGEN's black-Stickman WHAT IF? videos.

## One command
```bash
pip install -e .
python tools/render_episode.py --srt examples/episode.srt --output build/episode.mp4
```

## Full installation (local machine)

The repository stores the engine source; GitHub does not install software onto your PC automatically. Install it on your machine with the matching setup script:

**Ubuntu / Debian**
```bash
git clone https://github.com/vankong2000/vankong.git
cd vankong
bash scripts/setup_ubuntu.sh
```

**Windows 10/11 (PowerShell)**
```powershell
git clone https://github.com/vankong2000/vankong.git
cd vankong
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\setup_windows.ps1
```

The setup scripts create an isolated `.venv`, install the Python package and dependencies (NumPy, OpenCV, PyYAML, pytest), install/check FFmpeg and Blender where supported, and run the test suite. Verify later with:
```bash
python scripts/verify_install.py
```

To render using the Python preview engine after activating the environment:
```bash
python tools/build_episode.py --script examples/episode.txt --srt examples/episode.srt --output build/episode.mp4
```

**Important:** Blender and FFmpeg are system applications, not Python packages. On Windows, if winget cannot install them, install them separately and ensure their executables are on PATH. The setup script does not install anything into your GitHub account or a phone.

## Design
Narration/SRT -> frame-quantized timeline -> cinematic planner -> procedural Stickman/props/effects -> subtitles -> H.264 render -> QA/audio mux.

The black Stickman is the identity anchor. Color belongs to the world, props and effects.

## Production layers
- procedural rig and actions
- cinematic camera language
- environment/prop library
- impact/action effects
- readable subtitle layer
- SRT timing
- audio mux utilities
- deterministic QA
- GitHub Actions CI/demo render

## Quality target
1920x1080, 60fps, stable timing, no cumulative frame drift, repeatable renders.

Reference-video matching is implemented as a style system rather than hard-coded footage: beat structure, camera grammar, character identity, environmental color, action intensity and subtitle behavior can evolve without rewriting the pipeline.

## True 3D Blender backend

A separate, real 3D production backend is available for articulated Stickman scenes, modeled props, physically placed environments, cinematic lights and animated camera moves. It renders a lossless frame sequence in Blender and encodes the delivery with FFmpeg (H.264, 1080p, 60 FPS).

Requirements: Blender 5.x and FFmpeg.

Run a 30-second silent 3D validation render:
```bash
sudo apt-get install blender ffmpeg libegl1 libgl1 libxrender1 libxi6 libxkbcommon0 libsm6
blender -b --python tools/blender_production.py -- --output build/if-oxygen-blender-3d.mp4 --seconds 30
ffmpeg -y -framerate 60 -i build/frames/frame_%04d.png -vf scale=1920:1080:flags=lanczos -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -r 60 -movflags +faststart build/if-oxygen-blender-3d.mp4
```

The automated workflow `.github/workflows/blender-render.yml` runs this pipeline and validates the resulting MP4. The existing OpenCV renderer remains the fast preview/QA backend; Blender is the higher-fidelity 3D backend.
