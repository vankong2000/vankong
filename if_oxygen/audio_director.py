"""Audio event planner synchronized to visual beats."""
from __future__ import annotations
SFX_BY_BEAT={"run":"footstep","jump":"whoosh","fall":"fall_whoosh","impact":"impact","reaction":"sting","look":"soft_whoosh","establish":"ambience","resolve":"resolve"}
def events(beats):
    return [{"frame":b.start_frame,"kind":SFX_BY_BEAT.get(b.kind,"ambience"),
             "gain":1.0 if b.kind=="impact" else .65,"duck_voice":b.kind=="impact"} for b in beats]
