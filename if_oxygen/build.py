"""One-click episode build: SRT/narration timing -> cinematic render -> optional audio mux."""
from pathlib import Path
from .planner import plan
from .srt import parse_srt, duration
from .render.cinematic import render

def build(script_text="", srt_text="", output="build/episode.mp4", audio=None):
    cues=parse_srt(srt_text) if srt_text.strip() else []
    seconds=duration(cues) if cues else 8.0
    timeline=plan(seconds,60)
    Path(output).parent.mkdir(parents=True,exist_ok=True)
    render(timeline.duration_seconds,output,cues)
    if audio:
        from .audio import mux_video_audio
        muxed=str(Path(output).with_suffix(".muxed.mp4"))
        mux_video_audio(output,audio,muxed)
        Path(muxed).replace(output)
    return timeline, output
