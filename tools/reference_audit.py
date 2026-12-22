#!/usr/bin/env python3
"""Audit canonical IF OXYGEN reference videos with ffprobe/ffmpeg."""
from __future__ import annotations
import argparse, json, subprocess
from pathlib import Path
DEFAULTS=["فيديو مرجعي1.mp4","فيديو مرجعي2.mp4","فيديو مرجعي3.mp4"]
def run(*args):
    return subprocess.check_output(args,text=True,stderr=subprocess.STDOUT).strip()
def probe(path):
    data=json.loads(run("ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)))
    v=next(s for s in data["streams"] if s.get("codec_type")=="video")
    n,d=(int(x) for x in v["r_frame_rate"].split("/"))
    return {"path":str(path),"duration":float(data["format"].get("duration",0)),"width":int(v.get("width",0)),"height":int(v.get("height",0)),"fps":n/d if d else 0,"frames":int(v.get("nb_frames",0) or 0),"codec":v.get("codec_name","")}
def sample(path,out,count):
    meta=probe(path); dur=max(meta["duration"],.1); stem=Path(path).stem
    dst=out/stem; dst.mkdir(parents=True,exist_ok=True)
    times=[dur*i/(count-1) for i in range(count)] if count>1 else [0]
    for i,t in enumerate(times):
        subprocess.run(["ffmpeg","-y","-loglevel","error","-ss",f"{t:.3f}","-i",str(path),"-frames:v","1","-q:v","3",str(dst/f"{i:03d}.jpg")],check=True)
    sheet=out/f"{stem}_contact.jpg"
    subprocess.run(["ffmpeg","-y","-loglevel","error","-pattern_type","glob","-i",str(dst/"*.jpg"),"-vf","scale=480:-1,tile=6x4","-frames:v","1","-q:v","3",str(sheet)],check=True)
    return {"meta":meta,"samples":count,"contact_sheet":str(sheet)}
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("videos",nargs="*",default=DEFAULTS); ap.add_argument("--out",default="build/reference_audit"); ap.add_argument("--samples",type=int,default=24); a=ap.parse_args()
    out=Path(a.out); out.mkdir(parents=True,exist_ok=True); report={"references":[]}
    for raw in a.videos:
        p=Path(raw)
        if not p.exists(): report["references"].append({"path":raw,"status":"missing"}); continue
        try: report["references"].append({"status":"ok",**sample(p,out,a.samples)})
        except subprocess.CalledProcessError as e: report["references"].append({"path":raw,"status":"ffmpeg_error","error":str(e)})
    (out/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8"); print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=="__main__": main()
