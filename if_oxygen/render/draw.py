"""Small deterministic drawing helpers; no external art assets required."""
import math, cv2, numpy as np

def line(img,a,b,width=8):
    cv2.line(img,tuple(map(int,a)),tuple(map(int,b)),(8,8,8),width,cv2.LINE_AA)
def circle(img,c,r,fill=True):
    cv2.circle(img,tuple(map(int,c)),int(r),(8,8,8),-1 if fill else 4,cv2.LINE_AA)
def stickman(img, cx, cy, scale, action, facing=1):
    from ..rig import pose
    p=pose(action,0.0,scale,facing)
    pts={k:(cx+x*260,cy-y*260) for k,(x,y) in vars(p).items()}
    circle(img,pts["head"],34*scale)
    for a,b in [("shoulder","hip"),("shoulder","hand_l"),("shoulder","hand_r"),("hip","foot_l"),("hip","foot_r")]:
        line(img,pts[a],pts[b],max(5,int(10*scale)))
