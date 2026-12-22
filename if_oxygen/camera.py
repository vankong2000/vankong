"""Cinematic camera math: deterministic, frame-quantized and reusable."""
import math
from .scene import Camera, clamp

def ease_in_out(t):
    t=clamp(t,0.0,1.0)
    return t*t*(3-2*t)

def camera_at(base: Camera, local_t: float, duration: float, mode="push"):
    p=ease_in_out(local_t/max(duration,1e-6))
    c=Camera(base.x,base.y,base.zoom,base.shake,base.roll)
    if mode=="push":
        c.zoom=base.zoom*(1.0+0.10*p)
    elif mode=="pull":
        c.zoom=base.zoom*(1.0-0.08*p)
    elif mode=="pan_right":
        c.x=base.x+0.12*p
    elif mode=="pan_left":
        c.x=base.x-0.12*p
    elif mode=="impact":
        c.zoom=base.zoom*(1.0+0.16*p)
        c.shake=base.shake+0.018*math.sin(local_t*90)
    return c
