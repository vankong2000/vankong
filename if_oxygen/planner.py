"""Deterministic cinematic planner for IF OXYGEN pacing."""
from .timeline import Shot, Timeline
BEATS=["establish","action","reaction","impact","resolve"]
def plan(duration, fps=60):
    d=max(float(duration),1/FPS); n=max(1,min(8,round(d*0.65)))
    weights=[1.25,1.0,.9,.65,1.2]; total=sum(weights)
    cuts=[]; cur=0.0
    for i in range(n):
        w=weights[i%len(weights)]
        end=d if i==n-1 else cur+d*(w/(total*(n/len(weights))))
        cuts.append(Shot(round(cur*fps)/fps,round(end*fps)/fps,BEATS[i%len(BEATS)])); cur=end
    cuts[-1].end=d
    return cuts
