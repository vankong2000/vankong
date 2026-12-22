from .timeline import Timeline, Shot, sec_to_frame

DEFAULT_BEATS = ("establish", "action", "reaction", "impact", "resolve")

def plan(duration_seconds: float, fps: int = 60) -> Timeline:
    total = sec_to_frame(duration_seconds, fps)
    n = max(1, min(8, round(duration_seconds / 2.5)))
    cuts = [round(i * total / n) for i in range(n + 1)]
    shots = [Shot(cuts[i], cuts[i+1], DEFAULT_BEATS[i % len(DEFAULT_BEATS)]) for i in range(n)]
    return Timeline(fps=fps, duration_frames=total, shots=shots)
