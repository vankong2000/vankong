"""Cinematic 2.5D renderer: articulated actions, responsive props, parallax sets and camera moves."""
import cv2, math, numpy as np
from pathlib import Path
from .draw import line, circle
from ..rig import pose
from ..subtitles import cue_at, wrap
from ..director import direct
from ..camera_director import sample as camera_sample
from ..fx import burst

W,H,FPS=1920,1080,60
INK=(8,8,10); WHITE=(245,247,250)

def _gradient(frame, top, bottom):
    for y in range(H):
        u=y/(H-1); frame[y,:]=(np.array(top)*(1-u)+np.array(bottom)*u).astype(np.uint8)

def _bg(frame,t,environment="world"):
    if environment=="space":
        _gradient(frame,(5,8,24),(24,18,42))
        for i in range(230):
            x=(i*137+31)%W; y=(i*83+17)%int(H*.82)
            cv2.circle(frame,(x,y),1+(i%3==0),(190,205,235),-1,cv2.LINE_AA)
        cv2.ellipse(frame,(int(W*.78),int(H*.58)),(190,54),-12,0,360,(55,72,125),3,cv2.LINE_AA)
    elif environment=="night":
        _gradient(frame,(7,13,34),(34,42,65))
        for i in range(14):
            x=i*155+30; h=170+(i*71)%260
            cv2.rectangle(frame,(x,H*.76-h),(x+105,H*.76),(20,28,48),-1)
            for yy in range(int(H*.76-h+22),int(H*.76-15),34):
                for xx in range(x+15,x+95,27): cv2.rectangle(frame,(xx,yy),(xx+9,yy+14),(105,133,164),-1)
    elif environment=="city":
        _gradient(frame,(82,139,190),(210,220,225))
        for i in range(11):
            x=i*190-30; h=180+(i*47)%310
            cv2.rectangle(frame,(x,int(H*.76-h)),(x+145,int(H*.76)),(93,108,121),-1)
            for yy in range(int(H*.76-h+20),int(H*.76-15),42):
                for xx in range(x+18,x+130,34): cv2.rectangle(frame,(xx,yy),(xx+13,yy+18),(205,190,135),-1)
    elif environment=="laboratory":
        _gradient(frame,(22,40,58),(68,93,105))
        for x in range(100,W,320):
            cv2.rectangle(frame,(x,130),(x+210,760),(35,68,78),5)
            cv2.line(frame,(x,180),(x+210,180),(60,205,215),5)
            cv2.circle(frame,(x+105,410),48,(35,145,155),4)
    else:
        _gradient(frame,(64,119,177),(196,218,229))
        cv2.circle(frame,(int(W*.82),int(H*.16)),68,(235,220,165),-1,cv2.LINE_AA)
        for x,y,sz in [(260,240,1.0),(800,175,.8),(1420,260,1.2)]:
            for dx,dy,r in [(-45,12,42),(0,-5,55),(55,10,38)]:
                cv2.circle(frame,(int(x+dx*sz),int(y+dy*sz)),int(r*sz),(238,244,247),-1,cv2.LINE_AA)
    cv2.rectangle(frame,(0,int(H*.78)),(W,H),(42,54,49),-1)
    cv2.line(frame,(0,int(H*.78)),(W,int(H*.78)),(170,180,170),3,cv2.LINE_AA)

def _prop(frame,kind,x,y,s=1.0):
    x,y=int(x),int(y); s=float(s)
    if kind in {"box","device","machine","robot"}:
        w=int((90 if kind=="box" else 115)*s); h=int((90 if kind=="box" else 150)*s)
        cv2.rectangle(frame,(x-w//2,y-h),(x+w//2,y),(54,65,77),-1,cv2.LINE_AA)
        cv2.rectangle(frame,(x-w//2,y-h),(x+w//2,y),(160,181,194),4,cv2.LINE_AA)
        cv2.circle(frame,(x,y-h//2),int(18*s),(20,210,220),-1,cv2.LINE_AA)
        cv2.line(frame,(x-w//3,y-h//4),(x+w//3,y-h//4),(120,220,230),3,cv2.LINE_AA)
    elif kind=="rock":
        cv2.ellipse(frame,(x,y),(int(65*s),int(36*s)),-8,0,360,(76,80,85),-1,cv2.LINE_AA)
        cv2.line(frame,(x-30,y-8),(x+5,y-26),(130,135,139),4,cv2.LINE_AA)
    elif kind=="platform":
        cv2.rectangle(frame,(int(x-170*s),int(y-18*s)),(int(x+170*s),y),(72,84,98),-1)
        cv2.line(frame,(int(x-170*s),int(y-18*s)),(int(x+170*s),int(y-18*s)),(170,190,205),5)
    elif kind=="tree":
        cv2.rectangle(frame,(int(x-13*s),int(y-10*s)),(int(x+13*s),int(y+145*s)),(74,53,39),-1)
        for dx,dy,r in [(0,-20,66),(-42,10,43),(42,12,45)]:
            cv2.circle(frame,(int(x+dx*s),int(y+dy*s)),int(r*s),(43,91,58),-1,cv2.LINE_AA)
    elif kind=="explosion":
        for i in range(22):
            a=i*math.tau/22; r=(38+24*math.sin(i*3.1))*s
            cv2.line(frame,(x,y),(int(x+math.cos(a)*r*3),int(y+math.sin(a)*r*3)),(45,55,65),max(3,int(10*s)),cv2.LINE_AA)
        cv2.circle(frame,(x,y),int(42*s),(230,220,190),-1,cv2.LINE_AA)
    elif kind=="planet":
        cv2.circle(frame,(x,y),int(95*s),(88,112,160),-1,cv2.LINE_AA)
        cv2.ellipse(frame,(x,y),(int(150*s),int(35*s)), -18,0,360,(170,180,200),6,cv2.LINE_AA)

def _stick(frame,cx,cy,scale,action,t,facing=1):
    p=pose(action,t,scale,facing)
    def P(v): return (int(cx+v[0]*300),int(cy-v[1]*300))
    # soft contact shadow
    cv2.ellipse(frame,(int(cx),int(cy+18*scale)),(int(72*scale),int(13*scale)),0,0,360,(24,29,28),-1,cv2.LINE_AA)
    # articulated limbs, thicker torso and clean round joints
    for a,b,width in [(p.hip,p.foot_l,17),(p.hip,p.foot_r,17),(p.shoulder,p.hand_l,15),(p.shoulder,p.hand_r,15),(p.shoulder,p.hip,21)]:
        cv2.line(frame,P(a),P(b),INK,width,cv2.LINE_AA)
        cv2.circle(frame,P(a),width//2,INK,-1,cv2.LINE_AA)
        cv2.circle(frame,P(b),width//2,INK,-1,cv2.LINE_AA)
    cv2.circle(frame,P(p.head),int(36*scale),INK,-1,cv2.LINE_AA)

def _subtitle(frame,cues,t):
    cue=cue_at(cues,t)
    if not cue: return
    lines=wrap(cue.text); y0=H-112-42*(len(lines)-1)
    for j,txt in enumerate(lines):
        size=.9; thick=2; (tw,th),_=cv2.getTextSize(txt,cv2.FONT_HERSHEY_SIMPLEX,size,thick)
        x=(W-tw)//2; y=y0+j*44
        cv2.rectangle(frame,(x-22,y-th-16),(x+tw+22,y+13),(5,7,12),-1)
        cv2.putText(frame,txt,(x,y),cv2.FONT_HERSHEY_SIMPLEX,size,WHITE,thick,cv2.LINE_AA)

def _camera(frame,cam):
    matrix=cv2.getRotationMatrix2D((W/2,H/2),cam.rotation,cam.zoom)
    matrix[0,2]+=cam.x*W; matrix[1,2]+=cam.y*H
    return cv2.warpAffine(frame,matrix,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)

def render(duration=8.0, output="build/IF-OXYGEN-60FPS-DEMO.mp4", cues=None, script=""):
    duration=max(.1,float(duration)); frames=round(duration*FPS); cues=cues or []
    plan=direct(script or "establish action reaction impact resolve",duration,FPS)
    Path(output).parent.mkdir(parents=True,exist_ok=True)
    writer=cv2.VideoWriter(output,cv2.VideoWriter_fourcc(*"mp4v"),FPS,(W,H))
    if not writer.isOpened(): raise RuntimeError("OpenCV could not open the intermediate video writer")
    particles=[]; last_env=None
    action_map={"walk":"walk","run":"run","sprint":"sprint","jump":"jump","fall":"fall","reaction":"react",
      "fear":"fear","surprise":"surprise","dodge":"dodge","throw":"throw","catch":"catch","push":"push",
      "climb":"climb","crawl":"crawl","fly":"fly","fight":"fight","hit":"hit","look":"look","point":"point",
      "land":"land","device":"look","impact":"react","resolve":"idle","establish":"idle"}
    for i in range(frames):
        t=i/FPS
        beat=next((b for b in plan.beats if b.start_frame<=i<b.end_frame),plan.beats[-1])
        camshot=next((c for c in plan.camera if c["start_frame"]<=i<c["end_frame"]),plan.camera[-1])
        local=(i-beat.start_frame)/max(1,beat.end_frame-beat.start_frame)
        cs=camera_sample(i,camshot["start_frame"],camshot["end_frame"],camshot["motion"],1.0)
        env="space" if beat.kind in {"jump","fly"} else ("laboratory" if beat.kind in {"device","throw","catch"} else ("city" if beat.kind in {"impact","fight","push"} else ("night" if beat.kind in {"reaction","fear"} else "world")))
        frame=np.zeros((H,W,3),np.uint8); _bg(frame,t,env)
        # Foreground/background staging changes with shot, not a static prop strip.
        if env=="world": _prop(frame,"tree",W*.84,H*.62,.9)
        if env=="space": _prop(frame,"planet",W*.78,H*.36,.9)
        if beat.kind in {"device","throw","catch","push"}:
            _prop(frame,"device" if beat.kind!="push" else "box",W*.68,H*.78,.95)
        elif beat.kind in {"fall","dodge","climb"}: _prop(frame,"rock" if beat.kind!="climb" else "platform",W*.72,H*.78,1)
        if beat.kind=="impact":
            if i==beat.start_frame: particles.extend(burst(i,90,"debris"))
            _prop(frame,"explosion",W*.68,H*.48,1.0+.45*math.sin(local*math.pi))
            flash=.20*max(0,1-local*5)
            frame=cv2.addWeighted(frame,np.float32(1-flash),np.full_like(frame,255),float(flash),0)
        # Character framing and action-specific staging.
        travel=math.sin(local*math.pi)*.12
        cx=W*(.46+travel)+cs.x*W*.55
        cy=H*(.76-(.13 if beat.kind in {"jump","fly"} else 0)+cs.y*.3)
        scale=1.05*cs.zoom
        _stick(frame,cx,cy,scale,action_map.get(beat.kind,"idle"),local,1)
        # Motion trails and impact debris.
        if beat.kind in {"run","sprint"}:
            for k in range(4):
                xx=int(cx-(k+1)*35); yy=int(cy-110-k*12)
                cv2.line(frame,(xx,yy),(xx-45,yy),(135,155,165),3-k//2,cv2.LINE_AA)
        for p in particles:
            age=i-p.birth
            if 0<=age<=p.life:
                x=int(W*.68+p.vx*age*26); y=int(H*.48+p.vy*age*26+.42*age*age)
                cv2.circle(frame,(x,y),max(2,int(p.size*5)),(85,91,100),-1,cv2.LINE_AA)
        # Cinematic letterbox and subtle edge falloff.
        cv2.rectangle(frame,(0,0),(W,28),(3,5,9),-1); cv2.rectangle(frame,(0,H-28),(W,H),(3,5,9),-1)
        frame=_camera(frame,cs)
        _subtitle(frame,cues,t)
        writer.write(frame)
    writer.release()
    return output
