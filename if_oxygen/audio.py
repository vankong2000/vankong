from pathlib import Path
import subprocess

def probe_duration(path):
    p=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(path)],capture_output=True,text=True,check=True)
    return float(p.stdout.strip())

def mux_video_audio(video, audio, output):
    Path(output).parent.mkdir(parents=True,exist_ok=True)
    subprocess.run(["ffmpeg","-y","-i",str(video),"-i",str(audio),"-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-shortest",str(output)],check=True)
    return output
