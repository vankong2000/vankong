from pathlib import Path
from .planner import plan
from .srt import parse_srt, duration
from .render.cinematic import render_demo

def build(script_text="", srt_text="", output="build/episode.mp4"):
    cues=parse_srt(srt_text) if srt_text.strip() else []
    seconds=duration(cues) if cues else 8.0
    timeline=plan(seconds,60)
    Path(output).parent.mkdir(parents=True,exist_ok=True)
    render_demo(output,timeline.duration_seconds)
    return timeline, output
