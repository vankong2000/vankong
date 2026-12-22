"""SFX event planning. Actual audio assets are optional; timing is not."""
from dataclasses import dataclass
@dataclass
class SFXEvent:
    at: float
    kind: str
    gain: float=1.0
    duration: float=0.25

def events_for_beat(beat, start):
    m={"impact":"hit","action":"whoosh","reaction":"accent","resolve":"soft_hit"}
    return [SFXEvent(start,m.get(beat,"accent"))]
