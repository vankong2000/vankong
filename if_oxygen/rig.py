"""Procedural articulated Stickman poses. Coordinates are normalized around the hip."""
from dataclasses import dataclass
import math

@dataclass(frozen=True)
class Pose:
    head: tuple[float,float]
    shoulder: tuple[float,float]
    hip: tuple[float,float]
    hand_l: tuple[float,float]
    hand_r: tuple[float,float]
    foot_l: tuple[float,float]
    foot_r: tuple[float,float]

def pose(action, t, scale=1.0, facing=1):
    t=float(t); s=float(scale); f=1 if facing>=0 else -1
    phase=t*({"walk":7.5,"run":13.0,"sprint":17.0}.get(action,8.0))
    bob=0.0; lean=0.0; arm_l=.22; arm_r=-.22; leg_l=-.12; leg_r=.12
    if action in {"walk","run","sprint"}:
        amp={"walk":.30,"run":.48,"sprint":.58}[action]
        swing=math.sin(phase)*amp
        leg_l=swing; leg_r=-swing
        arm_l=-swing*.85; arm_r=swing*.85
        bob=abs(math.sin(phase*2))*(.025 if action=="walk" else .045)
        lean=.10 if action!="walk" else .035
    elif action in {"jump","fly","float"}:
        bob=.18*math.sin(min(1,max(0,t))*math.pi) if action=="jump" else .08*math.sin(t*3)
        arm_l=.95; arm_r=-.95; leg_l=-.48; leg_r=.48; lean=-.08
    elif action in {"fall","slip"}:
        bob=-.12*min(1,max(0,t)); lean=.65; arm_l=1.0; arm_r=-1.0; leg_l=-.7; leg_r=.7
    elif action in {"react","fear","surprise","confusion"}:
        bob=.025*math.sin(t*22); arm_l=1.25; arm_r=-1.25; leg_l=-.1; leg_r=.1
    elif action=="anger":
        arm_l=.85; arm_r=-.85; lean=.18
    elif action in {"fight","hit"}:
        arm_l=-1.25; arm_r=.35 if action=="fight" else -1.35; leg_l=-.25; leg_r=.30; lean=.28
    elif action=="push":
        arm_l=-.15; arm_r=-.15; lean=.48; leg_l=-.3; leg_r=.3
    elif action=="throw":
        arm_l=-.2; arm_r=-1.55*math.sin(min(1,max(0,t))*math.pi); lean=.22
    elif action=="catch":
        arm_l=.95; arm_r=-.95; leg_l=-.15; leg_r=.15
    elif action=="climb":
        arm_l=-1.1*math.sin(t*8); arm_r=1.1*math.sin(t*8); leg_l=.55*math.sin(t*8); leg_r=-leg_l; bob=.06*math.sin(t*8)
    elif action=="crawl":
        bob=-.16; lean=.8; arm_l=.65*math.sin(t*9); arm_r=-arm_l; leg_l=-.4*math.sin(t*9); leg_r=-leg_l
    elif action=="dodge":
        lean=-.7*math.sin(min(1,max(0,t))*math.pi); bob=-.08; arm_l=.9; arm_r=-.9; leg_l=-.45; leg_r=.45
    elif action in {"look","point"}:
        arm_r=-1.25 if action=="point" else -.15; arm_l=.1
    elif action=="land":
        bob=-.10*abs(math.sin(t*10)); leg_l=-.4; leg_r=.4; arm_l=.55; arm_r=-.55
    elif action=="carry":
        arm_l=-.7; arm_r=.7; lean=.12
    # Construct articulated joint positions with shoulder/hip rotation and limb endpoints.
    hip=(lean*.16,bob)
    shoulder=(lean*.16,.48*s+bob)
    head=(lean*.22,.82*s+bob)
    def arm(a,side):
        length=.43*s
        return (shoulder[0]+math.sin(a)*length*side, shoulder[1]+math.cos(a)*length)
    def leg(a,side):
        length=.52*s
        return (hip[0]+math.sin(a)*length*side, hip[1]-math.cos(a)*length)
    return Pose(head,shoulder,hip,arm(arm_l,f),arm(arm_r,-f),leg(leg_l,f),leg(leg_r,-f))

def keyframes(action):
    return {"idle":[0,1],"walk":[0,.25,.5,.75,1],"run":[0,.125,.25,.375,.5],
            "sprint":[0,.1,.2,.3,.4],"jump":[0,.25,.5,.75,1],"fall":[0,.25,.5,1],
            "react":[0,.15,.3,.6,1],"fight":[0,.2,.4,.6,.8,1],"climb":[0,.25,.5,.75,1],
            "crawl":[0,.25,.5,.75,1],"dodge":[0,.25,.5,1],"throw":[0,.3,.6,1],
            "catch":[0,.3,.6,1],"carry":[0,.5,1],"fly":[0,.5,1],"float":[0,.5,1]}.get(action,[0,1])
