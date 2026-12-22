# IF OXYGEN — 60FPS Production Engine

Production foundation for IF OXYGEN WHAT IF videos.

## Target
- 1920x1080
- 60 FPS
- Black Stickman identity
- Voiceover/SRT master timeline
- Frame-quantized shots with no cumulative timing drift
- Cinematic camera motion and layered 2.5D environments
- Blender-ready backend configuration
- Automated media QA

## Pipeline
Input script + SRT/voiceover -> timeline -> shot plan -> render -> subtitles/audio -> QA -> final H.264/AAC.

## Source layout
- config/ channel configuration
- docs/ architecture, specification and style bible
- if_oxygen/ timeline, planner, renderer and QA
- tools/ Blender configuration
- tests/ regression tests
- examples/ episode inputs

## Rendering
The repository contains the deterministic engine foundation and Blender configuration. Optional heavyweight render dependencies are intentionally not vendored.
