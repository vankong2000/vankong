# IF OXYGEN Engine — production target
The engine is a deterministic 1920x1080 / 60 FPS pipeline built around narration/SRT timing.

## Visual language
- The hero is always a **solid black Stickman**; no random character colors.
- The world carries the color: sky gradients, terrain, props, atmospheric layers and effects.
- Every shot is composed from reusable layers: background, environment, props, characters, effects, captions and camera.
- Camera movement is purposeful: establish, push/pull, pan/tracking and impact shake.
- Actions are procedural and frame-stable: idle, run, react, jump, fall and extensible keyframe actions.
- Effects are beat-driven rather than arbitrary.

## Timing contract
Voiceover/SRT is the master duration. All boundaries are quantized to exact 60fps frames. Rendering uses integer frame counts to prevent cumulative drift.

## Production contract
Input: script + optional SRT + optional narration/audio/assets.
Output: H.264 MP4, 1920x1080, 60fps, AAC when audio is supplied.
The renderer remains deterministic when optional assets are absent, so CI can validate the pipeline.

## QA gates
Validate resolution, frame rate, duration, monotonic timeline, SRT validity, and render completion before release.
