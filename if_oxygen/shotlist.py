"""Convert narration/SRT into an editable cinematic shot list."""
from .planner import plan
from .timeline import Timeline, Shot

def build_shotlist(duration, fps=60):
    beats=plan(duration,fps=fps)
    return Timeline(duration=duration, fps=fps, shots=beats)

def to_dict(tl):
    return {"fps":tl.fps,"duration":tl.duration,
            "shots":[{"start":s.start,"end":s.end,"kind":s.kind} for s in tl.shots]}
