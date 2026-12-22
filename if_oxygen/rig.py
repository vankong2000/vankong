"""Procedural black-stickman rig. Deterministic frame-accurate poses for production and visual QA."""
import math
from dataclasses import dataclass

@dataclass
class Pose:
    head: tuple[float,float]
    shoulder: tuple[float,float]
    hip: tuple[float,float]
    hand_l: tuple[float,float]
    hand_r: tuple[float,float]
    foot_l: tuple[float,float]
    foot_r: tuple[float,float]

def pose(action, t, scale=1.0, facing=1):
    s=float(scale); w=facing; t=float(t)
    bob=0.012*s*math.sin(t*3); arm=0.16*s; leg=0.05*s
    if action in {"walk","run","sprint"}:
        rate={"walk":10,"run":16,"sprint":20}[action]
        bob=abs(math.sin(t*rate))*0.025*s; arm=math.sin(t*rate)*0.42*s; leg=math.sin(t*rate)*0.48*s
    elif action in {"jump","fly","float"}:
        bob=0.12*s*math.sin(min(t*math.pi,math.pi)); arm=0.25*s; leg=0.18*s
    elif action=="fall":
        bob=-0.15*s*min(max(t,0),1); arm=0.55*s; leg=0.35*s
    elif action in {"react","fear","surprise","confusion","anger"}:
        bob=0.03*s*math.sin(t*28); arm=0.5*s; leg=0.08*s
    elif action in {"fight","hit","push","throw","point"}:
        arm=0.55*s; leg=0.18*s
    elif action in {"crawl","climb","dodge","slip"}:
        bob=-0.10*s; arm=0.45*s; leg=0.32*s
    elif action in {"land","catch","carry"}:
        bob=-0.07*s*abs(math.sin(t*8)); arm=0.28*s; leg=0.24*s
    hip=(0,bob); shoulder=(0,0.48*s+bob); head=(0,0.82*s+bob)
    return Pose(head,shoulder,hip,
        (-0.32*s*w,0.22*s+bob+arm*math.sin(t*8)),
        (0.32*s*w,0.22*s+bob-arm*math.sin(t*8)),
        (-0.20*s*w,-0.50*s+bob+leg*math.sin(t*8)),
        (0.20*s*w,-0.50*s+bob-leg*math.sin(t*8)))

def keyframes(action):
    return {"idle":[0,1],"walk":[0,.25,.5,.75,1],"run":[0,.125,.25,.375,.5],
            "sprint":[0,.1,.2,.3,.4],"jump":[0,.5,1],"fall":[0,.25,.5,1],
            "react":[0,.15,.3,.6,1],"fight":[0,.2,.4,.6,1],"climb":[0,.25,.5,.75,1],
            "crawl":[0,.25,.5,.75,1],"dodge":[0,.25,.5,1],"throw":[0,.3,.6,1],
            "catch":[0,.3,.6,1],"carry":[0,.5,1],"fly":[0,.5,1],"float":[0,.5,1]}.get(action,[0,1])
