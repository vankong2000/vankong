"""Deterministic cinematic planner for IF OXYGEN pacing."""
from .timeline import Shot, Timeline, sec_to_frame

BEATS=["establish","action","reaction","impact","resolve"]

def plan(duration, fps=60):
    frames=max(1,sec_to_frame(float(duration),fps))
    n=max(1,min(8,round(float(duration)*0.65)))
    base=frames//n
    extra=frames%n
    shots=[]; start=0
    for i in range(n):
        length=base+(1 if i<extra else 0)
        end=start+length
        shots.append(Shot(start,end,BEATS[i%len(BEATS)]))
        start=end
    return Timeline(fps=fps,duration_frames=frames,shots=shots)
