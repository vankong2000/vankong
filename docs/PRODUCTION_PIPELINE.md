# Production pipeline

1. **Input** — script, SRT and optional narration audio.
2. **Timing** — SRT/voice duration becomes the master duration; all shot boundaries are integer 60fps frames.
3. **Planning** — beats: establish → action → reaction → impact → resolve.
4. **Staging** — black Stickman rig + procedural environment + props + effects.
5. **Camera** — controlled push/pull/pan/tracking and impact shake.
6. **Text** — frame-accurate, wrapped subtitles.
7. **Render** — 1920x1080, 60fps.
8. **Audio** — optional narration mux; future SFX/music stems remain timing-compatible.
9. **QA** — validate resolution/FPS/duration and timeline invariants.
10. **Release** — MP4 is the final deliverable.

### One click
```bash
python -m if_oxygen --srt examples/episode.srt --output build/episode.mp4
```

### Blender backend
```bash
blender -b --python tools/blender_scene.py -- --output build/blender.mp4
```

The Blender bootstrap is intentionally asset-free and deterministic; the procedural 2.5D renderer remains the CI-safe default.
