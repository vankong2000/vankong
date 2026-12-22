from dataclasses import dataclass
from typing import List

FPS = 60

def sec_to_frame(seconds: float, fps: int = FPS) -> int:
    return max(0, int(seconds * fps + 0.5))

def frame_to_sec(frame: int, fps: int = FPS) -> float:
    return frame / fps

@dataclass(frozen=True)
class Shot:
    start_frame: int
    end_frame: int
    kind: str
    text: str = ""

    @property
    def duration_frames(self):
        return max(0, self.end_frame - self.start_frame)

@dataclass
class Timeline:
    fps: int = FPS
    duration_frames: int = 0
    shots: List[Shot] = None

    def __post_init__(self):
        if self.shots is None:
            self.shots = []

    @property
    def duration_seconds(self):
        return self.duration_frames / self.fps
