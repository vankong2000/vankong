"""One-click episode build with semantic directing and 60 FPS output."""
from pathlib import Path
from .director import direct
from .srt import parse_srt, duration
from .render.cinematic import render

def build(script_text="", srt_text="", output="build/episode.mp4", audio=None):
    cues=parse_srt(srt_text) if srt_text.strip() else []
    seconds=duration(cues) if cues else 8.0
    plan=direct(script_text,seconds,60)
    Path(output).parent.mkdir(parents=True,exist_ok=True)
    render(plan.duration_frames/60.0,output,cues,script_text)
    Path(output).with_suffix(".plan.json").write_text(
        __import__("json").dumps({"fps":plan.fps,"duration_frames":plan.duration_frames,
        "beats":[b.__dict__ for b in plan.beats],"camera":plan.camera,
        "layers":plan.layers,"effects":plan.effects},ensure_ascii=False,indent=2),encoding="utf-8")
    if audio:
        from .audio import mux_video_audio
        muxed=str(Path(output).with_suffix(".muxed.mp4"))
        mux_video_audio(output,audio,muxed); Path(muxed).replace(output)
    return plan, output
