import argparse, pathlib
from .build import build

def main():
    p=argparse.ArgumentParser(prog="if-oxygen")
    p.add_argument("--script",default="")
    p.add_argument("--srt",default="")
    p.add_argument("--audio",default="")
    p.add_argument("--output",default="build/episode.mp4")
    a=p.parse_args()
    srt=pathlib.Path(a.srt).read_text(encoding="utf-8") if a.srt else ""
    script=pathlib.Path(a.script).read_text(encoding="utf-8") if a.script else ""
    tl,out=build(script,srt,a.output,a.audio or None)
    print(f"rendered: {out} | {tl.duration_frames} frames @ {tl.fps} FPS")
