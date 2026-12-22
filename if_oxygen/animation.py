"""Frame-accurate procedural animation sampling for the IF OXYGEN rig."""
from dataclasses import dataclass
from typing import Iterable

@dataclass(frozen=True)
class KeyPose:
    frame: int
    action: str

@dataclass(frozen=True)
class FrameState:
    frame: int
    action: str
    blend: float = 0.0

def ease(x: float) -> float:
    x=max(0.0,min(1.0,float(x)))
    return x*x*(3.0-2.0*x)

def sample(frame: int, keyframes: Iterable[KeyPose]) -> FrameState:
    keys=sorted(keyframes,key=lambda k:k.frame)
    if not keys:
        return FrameState(int(frame),"idle",0.0)
    f=int(frame)
    if f<=keys[0].frame:
        return FrameState(f,keys[0].action,0.0)
    for a,b in zip(keys,keys[1:]):
        if a.frame<=f<b.frame:
            span=max(1,b.frame-a.frame)
            return FrameState(f,a.action,ease((f-a.frame)/span))
    return FrameState(f,keys[-1].action,0.0)

def bake(start_frame: int, fps: int, keyframes: Iterable[KeyPose], end_frame: int|None=None):
    keys=sorted(keyframes,key=lambda k:k.frame)
    if end_frame is None:
        end_frame=keys[-1].frame if keys else start_frame+fps
    return [sample(f,keys) for f in range(int(start_frame),int(end_frame))]

def blend_actions(a: str,b: str,t: float) -> str:
    return b if ease(t)>=0.5 else a
