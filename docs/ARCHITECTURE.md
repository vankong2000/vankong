# Architecture

Input -> timeline -> shot plan -> renderer -> audio/subtitles -> QA -> final video.

Voiceover/SRT defines the master duration. Every shot boundary is quantized to a 60 FPS frame. Rendering backends are replaceable: deterministic 2.5D preview now, Blender/3D backend when available.
