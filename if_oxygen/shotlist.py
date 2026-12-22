"""Convert narration/SRT into an editable cinematic shot list."""
from .planner import plan
def build_shotlist(duration, fps=60):
    return plan(duration,fps)
def to_dict(tl):
    return {"fps":tl.fps,"duration":tl.duration_seconds,
            "duration_frames":tl.duration_frames,
            "shots":[{"start_frame":s.start_frame,"end_frame":s.end_frame,"kind":s.kind} for s in tl.shots]}
