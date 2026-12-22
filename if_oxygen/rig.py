"""Procedural black-stickman rig. Every pose is deterministic from time/frame."""
import math
from dataclasses import dataclass

@dataclass
class Pose:
    head=(0.0,0.0); shoulder=(0.0,0.0); hip=(0.0,0.0)
    hand_l=(0.0,0.0); hand_r=(0.0,0.0); foot_l=(0.0,0.0); foot_r=(0.0,0.0)

def pose(action, t, scale=1.0, facing=1):
    s=scale; w=facing
    bob=0.0
    if action=="run":
        bob=abs(math.sin(t*16))*0.025*s
        arm=math.sin(t*16)*0.42*s
        leg=math.sin(t*16)*0.48*s
    elif action=="jump":
        bob=0.12*s*math.sin(min(t*math.pi,math.pi))
        arm=0.25*s; leg=0.18*s
    elif action=="fall":
        bob=-0.15*s*min(t,1.0); arm=0.55*s; leg=0.35*s
    elif action=="react":
        bob=0.03*s*math.sin(t*28); arm=0.5*s; leg=0.08*s
    else:
        bob=0.012*s*math.sin(t*3); arm=0.16*s; leg=0.05*s
    hip=(0,bob); shoulder=(0,0.48*s+bob); head=(0,0.82*s+bob)
    return Pose(head,shoulder,hip,
        (-0.32*s*w,0.22*s+bob+arm*math.sin(t*8)),
        (0.32*s*w,0.22*s+bob-arm*math.sin(t*8)),
        (-0.20*s*w,-0.50*s+bob+leg*math.sin(t*8)),
        (0.20*s*w,-0.50*s+bob-leg*math.sin(t*8)))

def keyframes(action):
    return {"idle":[0,1],"run":[0,.125,.25,.375,.5],"jump":[0,.5,1],
            "fall":[0,.25,.5,1],"react":[0,.15,.3,.6,1]}.get(action,[0,1])
