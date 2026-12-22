#!/usr/bin/env python3
import argparse, pathlib
from if_oxygen.srt import parse_srt, duration
from if_oxygen.render.cinematic import render
p=argparse.ArgumentParser()
p.add_argument("--srt"); p.add_argument("--duration",type=float,default=8)
p.add_argument("--output",default="build/episode.mp4")
a=p.parse_args()
cues=[]
if a.srt and pathlib.Path(a.srt).exists():
    cues=parse_srt(pathlib.Path(a.srt).read_text(encoding="utf-8"))
d=duration(cues) if cues else a.duration
print(render(d,a.output,cues))
