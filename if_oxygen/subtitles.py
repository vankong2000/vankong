"""Readable subtitle styling and frame-accurate cue lookup."""
from .srt import Cue

def cue_at(cues, t):
    for c in cues:
        if c.start <= t < c.end: return c
    return None

def wrap(text, max_chars=42):
    words=text.split(); lines=[]; cur=""
    for word in words:
        if len(cur)+len(word)+1>max_chars and cur:
            lines.append(cur); cur=word
        else: cur=(cur+" "+word).strip()
    if cur: lines.append(cur)
    return lines[:3]
