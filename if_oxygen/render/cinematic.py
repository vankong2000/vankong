"""Deterministic lightweight preview renderer."""
from pathlib import Path
import cv2
import numpy as np

W, H, FPS = 1920, 1080, 60

def render_demo(output: str, seconds: float = 8.0):
    frames = max(1, round(seconds * FPS))
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    writer = cv2.VideoWriter(output, cv2.VideoWriter_fourcc(*"mp4v"), FPS, (W, H))
    for i in range(frames):
        t = i / FPS
        frame = np.zeros((H, W, 3), np.uint8)
        y = np.linspace(0, 1, H)[:, None]
        frame[:] = (220 - 90*y).astype(np.uint8)[:,:,None]
        offset = int(80*np.sin(t*0.8))
        cv2.rectangle(frame,(0,H//2+80+offset),(W,H),(70,85,100),-1)
        cx, cy = W//2, H//2+80-int(25*abs(np.sin(t*5)))
        cv2.circle(frame,(cx,cy-120),34,(0,0,0),-1)
        cv2.line(frame,(cx,cy-85),(cx,cy+20),(0,0,0),12)
        cv2.line(frame,(cx,cy-50),(cx-55,cy-5),(0,0,0),10)
        cv2.line(frame,(cx,cy-50),(cx+55,cy-5),(0,0,0),10)
        cv2.line(frame,(cx,cy+20),(cx-45,cy+90),(0,0,0),10)
        cv2.line(frame,(cx,cy+20),(cx+45,cy+90),(0,0,0),10)
        writer.write(frame)
    writer.release()
    return output
