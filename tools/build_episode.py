#!/usr/bin/env python3
"""One-click production: script + SRT + optional audio -> 1080p60 MP4."""
from __future__ import annotations
import argparse,json
from pathlib import Path
from if_oxygen.srt import parse_srt
from if_oxygen.director import direct
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--script",required=True); p.add_argument("--srt",required=True)
    p.add_argument("--audio"); p.add_argument("--output",default="build/final.mp4")
    p.add_argument("--plan",default="build/episode_plan.json"); a=p.parse_args()
    script=Path(a.script).read_text(encoding="utf-8")
    srt=Path(a.srt).read_text(encoding="utf-8"); cues=parse_srt(srt)
    duration=max((c.end for c in cues),default=8.0); plan=direct(script,duration,60)
    Path(a.plan).parent.mkdir(parents=True,exist_ok=True)
    Path(a.plan).write_text(json.dumps({"fps":plan.fps,"duration_frames":plan.duration_frames,
      "beats":[b.__dict__ for b in plan.beats],"camera":plan.camera,"layers":plan.layers,
      "effects":plan.effects},ensure_ascii=False,indent=2),encoding="utf-8")
    from if_oxygen.build import build
    build(script_text=script,srt_text=srt,audio=a.audio,output=a.output)
    print(a.output)
if __name__=="__main__": main()
