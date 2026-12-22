# V1 system matrix
| System | Module | Contract |
|---|---|---|
| Script intelligence | director.py | semantic beats -> shot/camera/layer/FX plan |
| Frame animation | animation.py | every output frame gets deterministic state |
| Character actions | actions.py + rig.py | 30-action manifest + blending |
| Camera | camera_director.py | push/pull/pan/orbit/track/impact |
| Environments | environment.py | 9 procedural environments + depth layers |
| FX | fx.py | deterministic burst particles |
| Compositing | compositor.py | ordered 11-layer stack |
| Style | style.py + config/style_profile.yaml | editable reference calibration |
| Audio | audio_director.py + audio.py | beat-synchronized SFX/mux |
| Transitions | transitions.py | frame-quantized transition lengths |
| QA | qa_visual.py + existing qa.py | timeline gates |
| Delivery | build.py + build_episode.py | 1920x1080, 60 FPS MP4 |
