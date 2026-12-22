"""Deterministic frame-by-frame camera director."""
from dataclasses import dataclass
import math

@dataclass(frozen=True)
class CameraFrame:
    frame: int
    x: float=0.0
    y: float=0.0
    zoom: float=1.0
    rotation: float=0.0

def sample(frame:int,start_frame:int,end_frame:int,motion:str="track",strength:float=1.0)->CameraFrame:
    span=max(1,end_frame-start_frame)
    u=max(0.0,min(1.0,(frame-start_frame)/span))
    e=u*u*(3-2*u)
    s=float(strength)
    if motion=="push_in":
        z=1.0+0.22*s*e; x=y=0.0
    elif motion=="pull_out":
        z=1.0-0.18*s*e; x=y=0.0
    elif motion=="pan":
        z=1.0; x=(u*2-1)*0.22*s; y=0.0
    elif motion=="orbit":
        z=1.0+0.05*s*math.sin(math.pi*u); x=0.12*s*math.sin(2*math.pi*u); y=0.04*s*math.cos(2*math.pi*u)
    elif motion=="whip":
        x=(1-2*u)*0.45*s; y=0.04*s*math.sin(u*math.pi); z=1.08*s
    elif motion=="impact_shake":
        z=1.05*s/1.0; x=0.035*s*math.sin(frame*2.7); y=0.025*s*math.cos(frame*3.1)
    else:
        z=1.0; x=y=0.0
    return CameraFrame(frame,x,y,z,0.0)

def bake(start_frame:int,fps:int,motion:str="track",duration_frames:int|None=None):
    n=int(duration_frames if duration_frames is not None else fps)
    end=start_frame+n
    return [sample(f,start_frame,end,motion) for f in range(start_frame,end)]
