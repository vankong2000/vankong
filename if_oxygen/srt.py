from dataclasses import dataclass
import re
@dataclass(frozen=True)
class Cue:
 index:int
 start:float
 end:float
 text:str
_TS=re.compile(r"(\d+):(\d\d):(\d\d),(\d{3})")
def _time(s):
 m=_TS.fullmatch(s.strip())
 if not m: raise ValueError(f"invalid SRT timestamp: {s}")
 h,mi,se,ms=map(int,m.groups())
 return h*3600+mi*60+se+ms/1000
def parse_srt(text):
 if not text or not text.strip(): return []
 normalized=text.replace("\\\\n","\n").replace("\\r\\n","\n").replace("\\r","\n").replace("\r\n","\n").replace("\r","\n").strip()
 blocks=re.split(r"\n\s*\n",normalized)
 out=[]
 for b in blocks:
  lines=[x.strip() for x in b.split("\n") if x.strip()]
  if len(lines)<3: continue
  try:
   idx=int(lines[0]); start,end=[_time(x) for x in lines[1].split(" --> ",1)]
  except (ValueError,IndexError): continue
  out.append(Cue(idx,start,end," ".join(lines[2:])))
 return out
def duration(cues):
 return max((c.end for c in cues),default=0.0)
