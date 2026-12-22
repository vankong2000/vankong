#!/usr/bin/env python3
"""30-second silent visual QA render: actions, characters, cameras and props."""
from pathlib import Path
from if_oxygen.build import build

SCRIPT = """Stickman walks into the scene.
Stickman runs and sprints past the camera.
Stickman jumps and falls.
Stickman dodges an obstacle.
Stickman pushes a box.
Stickman throws and catches a device.
Stickman climbs and crawls.
Stickman flies through the space.
Stickman fights and reacts.
The machine explodes with impact and the Stickman resolves the scene."""

def main():
    out="build/visual-test-30s.mp4"
    Path("build").mkdir(exist_ok=True)
    build(script_text=SCRIPT, srt_text="", audio=None, output=out, duration_seconds=30.0)
    print(out)

if __name__=="__main__":
    main()

# CI validation trigger: render the complete silent 30-second delivery.
