# IF OXYGEN — WHAT IF? Production Engine

A deterministic 60FPS production engine for IF OXYGEN's black-Stickman WHAT IF? videos.

## One command
```bash
pip install -e .
python tools/render_episode.py --srt examples/episode.srt --output build/episode.mp4
```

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
