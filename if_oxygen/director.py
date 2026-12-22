"""Semantic script director: converts narration into frame-accurate beats."""
from dataclasses import dataclass
import re
from .timeline import sec_to_frame

BEAT_RULES=[
 ("impact",r"explod|impact|crash|hit|دمار|انفجار|اصطدم|ضرب"),
 ("jump",r"jump|قفز|يقفز"),
 ("fall",r"fall|سقط|يسقط|وقع"),
 ("run",r"run|runs|running|يجري|يركض"),
 ("reaction",r"fear|surpris|react|خاف|خوف|تفاج|رد"),
 ("look",r"see|look|يشوف|يرى|ينظر"),
]
@dataclass(frozen=True)
class Beat:
    start_frame:int
    end_frame:int
    kind:str
    text:str

@dataclass(frozen=True)
class ShotPlan:
    fps:int
    duration_frames:int
    beats:list
    camera:list
    layers:list
    effects:list

def classify(text:str)->str:
    t=text.lower()
    for kind,pat in BEAT_RULES:
        if re.search(pat,t): return kind
    return "establish" if not t.strip() else "resolve"

def direct(script:str,duration:float,fps:int=60)->ShotPlan:
    total=max(1,sec_to_frame(float(duration),fps))
    lines=[x.strip() for x in re.split(r"[\n.!؟?]+",script or "") if x.strip()]
    if not lines: lines=["establish","action","reaction","impact","resolve"]
    n=min(len(lines),max(1,round(float(duration)*1.0)))
    step=total//n; rem=total%n; start=0; beats=[]
    for i in range(n):
        length=step+(1 if i<rem else 0)
        end=start+length
        kind=classify(lines[i])
        beats.append(Beat(start,end,kind,lines[i]))
        start=end
    camera=[]; layers=[]; effects=[]
    motions={"establish":"track","run":"pan","jump":"push_in","fall":"pull_out","reaction":"push_in","look":"pan","impact":"impact_shake","resolve":"pull_out"}
    for b in beats:
        camera.append({"start_frame":b.start_frame,"end_frame":b.end_frame,"motion":motions.get(b.kind,"track")})
        layers.append({"start_frame":b.start_frame,"end_frame":b.end_frame,"environment":"world","foreground":True,"atmosphere":0.7})
        if b.kind=="impact": effects.append({"type":"impact","frame":b.start_frame,"strength":1.0})
    return ShotPlan(fps,duration_frames=total,beats=beats,camera=camera,layers=layers,effects=effects)
