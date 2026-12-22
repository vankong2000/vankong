# Production Pipeline

1. Script and SRT enter the project.
2. SRT cues become the authoritative timing when no longer voiceover duration is available.
3. Timeline is quantized to exact 60FPS frames.
4. Planner assigns cinematic beats and shot boundaries.
5. Renderer creates the scene; Blender is the high-quality backend.
6. Audio can be muxed after render with AAC.
7. QA checks dimensions, frame rate and media integrity.
8. CI runs regression tests on every push and an on-demand demo render.

The black Stickman identity is fixed; environments, props, camera, lighting, particles and pacing are the creative variables.
