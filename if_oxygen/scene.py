"""Typed scene primitives for deterministic 60fps IF OXYGEN shots."""
from dataclasses import dataclass, field
from typing import List, Dict, Any, Tuple

@dataclass
class Vec2:
    x: float=0.0
    y: float=0.0

@dataclass
class Camera:
    x: float=0.0
    y: float=0.0
    zoom: float=1.0
    shake: float=0.0
    roll: float=0.0

@dataclass
class Character:
    name: str="hero"
    x: float=0.0
    y: float=0.0
    scale: float=1.0
    action: str="idle"
    facing: int=1
    visible: bool=True

@dataclass
class Prop:
    kind: str
    x: float
    y: float
    scale: float=1.0
    rotation: float=0.0
    layer: int=0

@dataclass
class Scene:
    start: float
    end: float
    beat: str
    camera: Camera=field(default_factory=Camera)
    characters: List[Character]=field(default_factory=lambda:[Character()])
    props: List[Prop]=field(default_factory=list)
    environment: str="world"
    subtitle: str=""
    intensity: float=0.0
    data: Dict[str,Any]=field(default_factory=dict)

    @property
    def duration(self): return max(0.0,self.end-self.start)

def clamp(v, lo, hi): return max(lo,min(hi,v))
