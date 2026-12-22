"""Semantic script director: converts narration into frame-accurate visual beats."""
from dataclasses import dataclass
import re
from .timeline import sec_to_frame

BEAT_RULES=[
 ("impact",r"explod|explosion|impact|crash|shake|shakes|collapse|building.*(shake|fall)|دمار|انفجار|انفج|اصطدم|ضرب|ينهار|اهتز"),
 ("jump",r"jump|jumps|jumping|قفز|يقفز"),
 ("fall",r"fall|falls|falling|drop|drops|gravity|سقط|يسقط|وقع|جاذبية"),
 ("sprint",r"sprint|اندفع|ينطلق بسرعة"),
 ("run",r"run|runs|running|يجري|يركض"),
 ("walk",r"walk|walks|walking|struggle to move|struggles to move|move|moves|يمشي|يسير|يتحرك|يكافح"),
 ("dodge",r"dodge|dodges|يتفادى|تفادى"),
 ("throw",r"throw|throws|يرمي|رمي"),
 ("catch",r"catch|catches|يمسك|يلتقط"),
 ("push",r"push|pushes|يدفع|دفع"),
 ("climb",r"climb|climbs|يتسلق|تسلق"),
 ("crawl",r"crawl|crawls|يزحف|زحف"),
 ("fly",r"fly|flies|flying|يطير|تحليق"),
 ("fight",r"fight|fights|يقاتل|قتال"),
 ("look",r"see|sees|look|looks|يشوف|يرى|ينظر"),
 ("reaction",r"fear|surpris|react|struggle|خاف|خوف|تفاج|رد|دهش"),
 ("device",r"device|machine|robot|computer|جهاز|آلة|روبوت|كمبيوتر"),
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
    t=text.lower().strip()
    for kind,pat in BEAT_RULES:
        if re.search(pat,t): return kind
    return "establish" if not t else "resolve"

def direct(script:str,duration:float,fps:int=60)->ShotPlan:
    total=max(1,sec_to_frame(float(duration),fps))
    lines=[x.strip() for x in re.split(r"[\\n.!؟?]+",script or "") if x.strip()]
    if not lines: lines=["establish","action","reaction","impact","resolve"]
    n=min(len(lines),max(1,round(float(duration)*1.0)))
    step=total//n; rem=total%n; start=0; beats=[]
    for i in range(n):
        length=step+(1 if i<rem else 0); end=start+length
        beats.append(Beat(start,end,classify(lines[i]),lines[i])); start=end
    motions={"establish":"track","run":"pan","walk":"pan","sprint":"pan","jump":"push_in","fall":"pull_out",
      "reaction":"push_in","look":"pan","impact":"impact_shake","resolve":"pull_out","dodge":"whip",
      "throw":"push_in","catch":"pull_out","push":"impact_shake","climb":"pull_out","crawl":"track",
      "fly":"orbit","fight":"impact_shake","device":"orbit"}
    camera=[]; layers=[]; effects=[]
    for b in beats:
        camera.append({"start_frame":b.start_frame,"end_frame":b.end_frame,"motion":motions.get(b.kind,"track")})
        layers.append({"start_frame":b.start_frame,"end_frame":b.end_frame,
          "environment":"space" if b.kind in {"jump","fly"} else ("city" if b.kind in {"impact","fight","push"} else ("laboratory" if b.kind=="device" else "world")),
          "foreground":True,"atmosphere":0.7})
        if b.kind=="impact": effects.append({"type":"impact","frame":b.start_frame,"strength":1.0})
    return ShotPlan(fps,total,beats,camera,layers,effects)
