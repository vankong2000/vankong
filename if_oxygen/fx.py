"""Procedural particle effects used by the cinematic renderer."""
from dataclasses import dataclass
import math

@dataclass(frozen=True)
class Particle:
    birth:int
    life:int
    vx:float
    vy:float
    size:float

def burst(frame:int,count:int=48,kind:str="debris"):
    out=[]
    for i in range(max(1,int(count))):
        a=(i/max(1,count))*math.tau
        speed=0.35+0.9*((i*37)%100)/100
        out.append(Particle(int(frame),28+(i*11)%34,math.cos(a)*speed,math.sin(a)*speed-0.25,0.7+((i*17)%10)/10))
    return out
