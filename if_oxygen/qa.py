from pathlib import Path
import subprocess

def probe(path: str):
    p = subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height,r_frame_rate,avg_frame_rate","-of","default=noprint_wrappers=1",path],capture_output=True,text=True,check=True)
    return p.stdout

def check_60fps(path: str) -> bool:
    out = probe(path)
    return "r_frame_rate=60/1" in out or "avg_frame_rate=60/1" in out
