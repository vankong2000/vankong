"""One-click episode build with semantic directing and delivery encoding."""
from pathlib import Path
from .director import direct
from .srt import parse_srt, duration
from .render.cinematic import render

def build(script_text="", srt_text="", output="build/episode.mp4", audio=None):
    cues=parse_srt(srt_text) if srt_text.strip() else []
    seconds=duration(cues) if cues else 8.0
    plan=direct(script_text,seconds,60)
    out=Path(output)
    out.parent.mkdir(parents=True,exist_ok=True)
    intermediate=out.with_name(out.stem + ".intermediate.mp4")
    render(plan.duration_frames/60.0,str(intermediate),cues,script_text)
    from .finalize import finalize_video
    finalize_video(str(intermediate),str(out),audio=audio)
    if intermediate.exists():
        intermediate.unlink()
    out.with_suffix(".plan.json").write_text(
        __import__("json").dumps({"fps":plan.fps,"duration_frames":plan.duration_frames,
        "beats":[b.__dict__ for b in plan.beats],"camera":plan.camera,
        "layers":plan.layers,"effects":plan.effects},ensure_ascii=False,indent=2),encoding="utf-8")
    return plan, str(out)
