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
