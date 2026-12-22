"""IF OXYGEN production 2.5D renderer: frame-accurate camera, layered staging, FX and black Stickman."""
import cv2, math, numpy as np
from pathlib import Path
from .draw import line, circle
from ..rig import pose
from ..subtitles import cue_at, wrap
from ..director import direct
from ..camera_director import sample as camera_sample
from ..fx import burst

W,H,FPS=1920,1080,60

def _bg(frame,t,environment="world"):
    if environment=="space":
        frame[:]=[7,9,18]
        for i in range(150):
            x=(i*137+31)%W; y=(i*83+17)%H
            r=1+(i%3==0); cv2.circle(frame,(x,y),r,(180,190,215),-1)
    elif environment=="night":
        frame[:]=[13,18,30]
        cv2.rectangle(frame,(0,int(H*.72)),(W,H),(25,28,36),-1)
    else:
        top=np.array([72,125,190],np.float32); bot=np.array([210,228,238],np.float32)
        for y in range(H):
            a=y/(H-1); frame[y,:]=top*(1-a)+bot*a
        cv2.rectangle(frame,(0,int(H*.74)),(W,H),(78,98,70),-1)

def _prop(frame,kind,x,y,s,alpha=1.0):
    layer=frame.copy()
    if kind=="sun": circle(layer,(x,y),55*s,True)
    elif kind=="cloud":
        for dx,dy,r in [(-55,10,45),(0,-5,58),(55,10,42)]:
            cv2.ellipse(layer,(int(x+dx*s),int(y+dy*s)),(int(r*s),int(r*.65*s)),0,0,360,(235,242,247),-1)
    elif kind=="tree":
        cv2.rectangle(layer,(int(x-14*s),int(y),int(x+14*s),int(y+150*s)),(70,50,35),-1); circle(layer,(x,y),80*s,True)
    elif kind=="rock": cv2.ellipse(layer,(int(x),int(y)),(int(45*s),int(25*s)),0,0,360,(70,72,76),-1)
    elif kind=="platform": cv2.rectangle(layer,(int(x-140*s),int(y),int(x+140*s),int(y+25*s)),(65,65,70),-1)
    elif kind=="box": cv2.rectangle(layer,(int(x-45*s),int(y-45*s),int(x+45*s),int(y+45*s)),(70,70,75),-1)
    elif kind=="explosion":
        for i in range(18):
            a=i*math.pi/9; r=(30+30*math.sin(i*2.7))*s
            cv2.line(layer,(int(x),int(y)),(int(x+math.cos(a)*r),int(y+math.sin(a)*r)),(35,35,35),max(2,int(7*s)))
    if alpha<1: cv2.addWeighted(layer,alpha,frame,1-alpha,0,frame)
    else: frame[:]=layer

def _stick(frame,cx,cy,scale,action,facing,t):
    p=pose(action,t,scale,facing)
    def P(v): return (int(cx+v[0]*260),int(cy-v[1]*260))
    circle(frame,P(p.head),34*scale,True)
    for a,b in [(p.shoulder,p.hip),(p.shoulder,p.hand_l),(p.shoulder,p.hand_r),(p.hip,p.foot_l),(p.hip,p.foot_r)]:
        line(frame,P(a),P(b),max(6,int(11*scale)))

def _particles(frame, particles, frame_no):
    for p in particles:
        age=frame_no-p.birth
        if age<0 or age>p.life: continue
        a=1-age/p.life; x=W*.56+p.vx*age*28; y=H*.55+p.vy*age*28+.45*age*age
        cv2.circle(frame,(int(x),int(y)),max(1,int(p.size*900)),(70,70,70),-1)

def _subtitle(frame,cues,t):
    cue=cue_at(cues,t)
    if not cue: return
    lines=wrap(cue.text); y0=H-120-38*(len(lines)-1)
    for j,txt in enumerate(lines):
        size=.86; thickness=3
        box=cv2.getTextSize(txt,cv2.FONT_HERSHEY_SIMPLEX,size,thickness)[0]
        x=(W-box[0])//2
        cv2.rectangle(frame,(x-16,y0+j*42-30),(x+box[0]+16,y0+j*42+9),(0,0,0),-1)
        cv2.putText(frame,txt,(x,y0+j*42),cv2.FONT_HERSHEY_SIMPLEX,size,(245,245,245),thickness,cv2.LINE_AA)

def render(duration=8.0, output="build/IF-OXYGEN-60FPS-DEMO.mp4", cues=None, script=""):
    duration=max(.1,float(duration)); frames=round(duration*FPS); cues=cues or []
    plan=direct(script or "establish action reaction impact resolve",duration,FPS)
    Path(output).parent.mkdir(parents=True,exist_ok=True)
    writer=cv2.VideoWriter(output,cv2.VideoWriter_fourcc(*"mp4v"),FPS,(W,H))
    particles=[]
    for i in range(frames):
        t=i/FPS; frame=np.zeros((H,W,3),np.uint8)
        beat=next((b for b in plan.beats if b.start_frame<=i<b.end_frame),plan.beats[-1])
        cam=next((c for c in plan.camera if c["start_frame"]<=i<c["end_frame"]),plan.camera[-1])
        cs=camera_sample(i,cam["start_frame"],cam["end_frame"],cam["motion"],1.0)
        env="space" if beat.kind in {"jump","impact"} and i%2==0 else ("night" if beat.kind=="reaction" else "world")
        _bg(frame,t,env)
        # depth layers
        _prop(frame,"sun",W*.82+cs.x*W*.1,H*.16,1)
        _prop(frame,"cloud",W*.25+cs.x*W*.18,H*.22,1.2)
        _prop(frame,"tree",W*.82+cs.x*W*.08,H*.58,.9)
        if beat.kind=="impact" and i==beat.start_frame: particles.extend(burst(i,72,"debris"))
        if beat.kind=="impact":
            _prop(frame,"explosion",W*.56,H*.49,1.0+0.35*math.sin(t*34))
            overlay=frame.copy(); overlay[:]=(255,255,255)
            flash=max(0,.13*(1-((i-beat.start_frame)/max(1,beat.end_frame-beat.start_frame))))
            cv2.addWeighted(overlay,flash,frame,1-flash,0,frame)
        _particles(frame,particles,i)
        action=beat.kind if beat.kind in {"run","jump","fall","reaction"} else ("react" if beat.kind=="reaction" else "idle")
        x=W*.5+(t/duration-.5)*W*.18+cs.x*W*.2; y=H*.72+cs.y*H*.08
        _stick(frame,x,y,cs.zoom,action,1,t)
        # cinematic vignette / atmosphere
        vig=np.zeros_like(frame)
        cv2.ellipse(vig,(W//2,H//2),(int(W*.72),int(H*.58)),0,0,360,(30,30,30),-1)
        mask=cv2.GaussianBlur(vig,(0,0),80); frame=cv2.addWeighted(frame,1.0,mask,.12,0)
        _subtitle(frame,cues,t)
        writer.write(frame)
    writer.release()
    return output
