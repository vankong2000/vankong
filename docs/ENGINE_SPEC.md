# Engine Specification

## Output
1920x1080, 60 FPS, H.264/AAC.

## Identity
Black Stickman is the fixed character identity. Environment, lighting, props, camera, particles and typography may vary.

## Core beats
Idle, run, react, float, crowd beats, camera push/pan/tracking, foreground/background depth, lighting and shadows.

## Sync
The longest authoritative media input becomes the master duration. Shot timing is converted with round-half-up frame quantization. Final duration is frame_count / 60.
