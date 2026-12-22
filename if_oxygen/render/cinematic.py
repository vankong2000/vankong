"""Reference-oriented 2.5D renderer: black Stickman, layered world, camera motion, impacts and captions."""
import cv2, math, numpy as np
from pathlib import Path
from .draw import line, circle
from ..rig import pose
from ..camera import camera_at
from ..subtitles import cue_at, wrap

W,H,FPS=1920,1080,60

def _bg(frame, t, environment):
    if environment=="space":
        frame[:]=[8,10,20]
        for i in range(90):
            x=(i*137+31)%W; y=(i*83+17)%H
            cv2.circle(frame,(x,y),1+(i%2),(190,200,220),-1)
    elif environment=="night":
        frame[:]=[18,22,34]
        cv2.rectangle(frame,(0,int(H*.72)),(W,H),(28,31,38),-1)
    else:
        top=np.array([95,150,205],dtype=np.float32); bot=np.array([205,225,238],dtype=np.float32)
        for y in range(H):
            a=y/(H-1); frame[y,:]=top*(1-a)+bot*a
        cv2.rectangle(frame,(0,int(H*.74)),(W,H),(88,105,78),-1)

def _prop(frame, kind, x,y,s):
    if kind=="sun": circle(frame,(x,y),55*s,True)
    elif kind=="cloud":
        for dx,dy,r in [(-55,10,45),(0,-5,58),(55,10,42)]: cv2.ellipse(frame,(int(x+dx*s),int(y+dy*s)),(int(r*s),int(r*.65*s)),0,0,360,(235,242,247),-1)
    elif kind=="tree":
        cv2.rectangle(frame,(int(x-14*s),int(y),int(x+14*s),int(y+150*s)),(70,50,35),-1)
        circle(frame,(x,y),80*s,True)
    elif kind=="rock":
        cv2.ellipse(frame,(int(x),int(y)),(int(45*s),int(25*s)),0,0,360,(70,72,76),-1)
    elif kind=="platform":
        cv2.rectangle(frame,(int(x-140*s),int(y),int(x+140*s),int(y+25*s)),(65,65,70),-1)
    elif kind=="explosion":
        for i in range(12):
            a=i*math.pi/6; r=(35+18*math.sin(i*2.7))*s
            cv2.line(frame,(int(x),int(y)),(int(x+math.cos(a)*r),int(y+math.sin(a)*r)),(20,20,20),max(2,int(7*s)))
    elif kind=="box":
        cv2.rectangle(frame,(int(x-45*s),int(y-45*s),int(x+45*s),int(y+45*s)),(70,70,75),-1)

def _stick(frame,cx,cy,scale,action,facing,t):
    p=pose(action,t,scale,facing)
    def P(v): return (int(cx+v[0]*260),int(cy-v[1]*260))
    circle(frame,P(p.head),34*scale,True)
    for a,b in [(p.shoulder,p.hip),(p.shoulder,p.hand_l),(p.shoulder,p.hand_r),(p.hip,p.foot_l),(p.hip,p.foot_r)]:
        line(frame,P(a),P(b),max(6,int(11*scale)))

def render(duration=8.0, output="build/IF-OXYGEN-60FPS-DEMO.mp4", cues=None):
    duration=max(0.1,float(duration)); frames=round(duration*FPS)
    Path(output).parent.mkdir(parents=True,exist_ok=True)
    writer=cv2.VideoWriter(output,cv2.VideoWriter_fourcc(*"mp4v"),FPS,(W,H))
    cues=cues or []
    for i in range(frames):
        t=i/FPS; frame=np.zeros((H,W,3),np.uint8)
        beat=int((t/duration)*5); env="space" if beat==0 else "world"
        _bg(frame,t,env)
        _prop(frame,"sun",W*.82,H*.16,1)
        _prop(frame,"cloud",W*.25,H*.22,1.2)
        _prop(frame,"tree",W*.82,H*.58,.9)
        if beat==2: _prop(frame,"explosion",W*.56,H*.49,1.0+0.25*math.sin(t*30))
        action=["idle","run","react","jump","idle"][min(beat,4)]
        x=W*.5 + (t/duration-.5)*W*.18
        y=H*.72
        _stick(frame,x,y,1.0,action,1,t)
        # subtle vignette + motion emphasis
        if beat==3:
            overlay=frame.copy(); cv2.rectangle(overlay,(0,0),(W,H),(255,255,255),-1)
            a=max(0,0.10*(1-((t/duration*5)%1)))
            frame=cv2.addWeighted(overlay,a,frame,1-a,0)
        cue=cue_at(cues,t)
        if cue:
            lines=wrap(cue.text)
            y0=H-115-35*(len(lines)-1)
            for j,txt in enumerate(lines):
                cv2.putText(frame,txt,(W//2-max(0,len(txt)*15),y0+j*42),cv2.FONT_HERSHEY_SIMPLEX,.9,(245,245,245),3,cv2.LINE_AA)
        writer.write(frame)
    writer.release()
    return output
