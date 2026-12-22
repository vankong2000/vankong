"""Final H.264/AAC delivery encoder for IF OXYGEN.

The renderer writes a deterministic intermediate. This module performs the
delivery-grade transcode with ffmpeg when available, preserving 1920x1080/60fps.
"""
from __future__ import annotations
import shutil
import subprocess
from pathlib import Path

def finalize_video(source: str, output: str, *, audio: str | None = None) -> str:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg is required for final H.264/AAC delivery encoding")
    src, dst = Path(source), Path(output)
    dst.parent.mkdir(parents=True, exist_ok=True)
    cmd = [ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", str(src)]
    if audio:
        cmd += ["-i", str(audio), "-map", "0:v:0", "-map", "1:a:0", "-shortest"]
    else:
        cmd += ["-map", "0:v:0"]
    cmd += [
        "-r", "60",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
    ]
    if audio:
        cmd += ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]
    cmd += [str(dst)]
    subprocess.run(cmd, check=True)
    return str(dst)
