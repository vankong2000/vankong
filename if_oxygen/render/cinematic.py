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
    """Layered illustrated sets with atmospheric depth, perspective and surface detail."""
    palettes={
      "space":((3,6,19),(25,19,43),(15,23,43)),
      "night":((5,10,25),(24,34,57),(13,21,39)),
      "city":((49,83,119),(150,169,177),(35,45,55)),
      "laboratory":((9,22,34),(43,70,79),(18,36,43)),
      "world":((40,83,127),(166,194,205),(43,57,54))}
    top,bottom,ground=palettes.get(environment,palettes["world"])
    yy=np.linspace(0,1,H,dtype=np.float32)[:,None,None]
    grad=np.array(top,dtype=np.float32)[None,None,:]*(1-yy)+np.array(bottom,dtype=np.float32)[None,None,:]*yy
    frame[:]=np.broadcast_to(grad,(H,W,3)).astype(np.uint8)
    # Distant atmospheric silhouettes and layered architecture.
    if environment in ("city","night","laboratory"):
        rng=np.random.default_rng(19 if environment=="city" else 27)
        base=int(H*.76)
        for layer,(color,scale,alpha) in enumerate([((31,43,57),.72,.45),((22,32,44),1,.75)]):
            x=-30
            while x<W:
                bw=int(rng.integers(90,190)*scale); bh=int(rng.integers(170,430)*scale)
                y=base-bh
                cv2.rectangle(frame,(x,y),(x+bw,base),color,-1)
                if layer:
                    for wy in range(y+22,base-18,34):
                        for wx in range(x+14,x+bw-10,27):
                            if rng.random()>.28:
                                cv2.rectangle(frame,(wx,wy),(wx+8,wy+13),(75,111,127),-1)
                x+=bw+int(rng.integers(8,25))
        if environment=="laboratory":
            for x in range(90,W,300):
                cv2.rectangle(frame,(x,115),(x+205,760),(27,57,69),-1)
                cv2.rectangle(frame,(x+12,135),(x+193,730),(35,79,91),3)
                cv2.line(frame,(x+18,190),(x+188,190),(42,173,190),4,cv2.LINE_AA)
                cv2.circle(frame,(x+105,420),53,(31,115,132),3,cv2.LINE_AA)
    elif environment=="space":
        for i in range(310):
            x=(i*137+31)%W; y=(i*83+17)%int(H*.82)
            cv2.circle(frame,(x,y),1+(i%5==0),(150,174,207),-1,cv2.LINE_AA)
        cv2.ellipse(frame,(int(W*.79),int(H*.55)),(240,76),-15,0,360,(50,68,111),5,cv2.LINE_AA)
        cv2.circle(frame,(int(W*.79),int(H*.55)),145,(44,57,91),-1,cv2.LINE_AA)
        cv2.circle(frame,(int(W*.75),int(H*.51)),145,(62,79,119),-1,cv2.LINE_AA)
    else:
        # Distant mountain ridges, atmospheric haze and cloud banks.
        for layer,(col,amp,base) in enumerate([((104,132,147),95,610),((66,94,105),125,700)]):
            pts=[(0,H)]
            for x in range(0,W+80,80):
                y=base+int(amp*math.sin(x*.003+layer*1.7)+amp*.35*math.sin(x*.009))
                pts.append((x,y))
            pts.append((W,H))
            cv2.fillPoly(frame,[np.array(pts,np.int32)],col)
        if environment=="world":
            cv2.circle(frame,(int(W*.82),int(H*.17)),67,(226,213,174),-1,cv2.LINE_AA)
            for x,y,s in [(260,240,1),(800,175,.8),(1420,260,1.2)]:
                for dx,dy,r in [(-45,12,42),(0,-5,55),(55,10,38)]:
                    cv2.circle(frame,(int(x+dx*s),int(y+dy*s)),int(r*s),(220,232,235),-1,cv2.LINE_AA)
    # Perspective ground plane with converging seams and textured detail.
    gy=int(H*.78)
    cv2.rectangle(frame,(0,gy),(W,H),ground,-1)
    cv2.line(frame,(0,gy),(W,gy),(153,166,160),3,cv2.LINE_AA)
    van=(W//2,gy)
    for x in range(-W,W*2,180):
        cv2.line(frame,van,(x,H),(57,70,67),2,cv2.LINE_AA)
    for k in range(1,7):
        y=int(gy+(H-gy)*(k/7)**1.7)
        cv2.line(frame,(0,y),(W,y),(51,63,59),2,cv2.LINE_AA)
    # Atmospheric haze at the horizon.
    haze=np.zeros_like(frame); haze[:]=(150,165,170)
    alpha=np.zeros((H,W),np.float32); alpha[gy-90:gy,:]=np.linspace(.12,0,90)[:,None]
    cv2.addWeighted(frame,1,haze,0,0,frame)
    frame[gy-90:gy]=np.clip(frame[gy-90:gy].astype(np.float32)*(1-alpha[gy-90:gy])+haze[gy-90:gy].astype(np.float32)*alpha[gy-90:gy],0,255).astype(np.uint8)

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
    # Elbows and knees create readable articulated anatomy rather than single straight limbs.
    sh,hip=P(p.shoulder),P(p.hip)
    hl,hr=P(p.hand_l),P(p.hand_r); fl,fr=P(p.foot_l),P(p.foot_r)
    def joint(a,b,r):
        cv2.circle(frame,a,r,INK,-1,cv2.LINE_AA); cv2.circle(frame,b,r,INK,-1,cv2.LINE_AA)
    def limb(a,b,width):
        cv2.line(frame,a,b,INK,width,cv2.LINE_AA); joint(a,b,max(5,width//2))
    cv2.ellipse(frame,(int(cx),int(cy+20*scale)),(int(84*scale),int(16*scale)),0,0,360,(12,17,18),-1,cv2.LINE_AA)
    # Elbow interpolation follows the hand direction with a natural outward bend.
    def elbow(a,b,side,arm=True):
        dx=b[0]-a[0]; dy=b[1]-a[1]
        return (int(a[0]+dx*.52+side*(abs(dy)*.16+10*scale)),int(a[1]+dy*.52))
    el=elbow(sh,hl,-1); er=elbow(sh,hr,1)
    kl=(int(hip[0]+(fl[0]-hip[0])*.52-9*scale),int(hip[1]+(fl[1]-hip[1])*.52))
    kr=(int(hip[0]+(fr[0]-hip[0])*.52+9*scale),int(hip[1]+(fr[1]-hip[1])*.52))
    limb(hip,kl,19); limb(kl,fl,16); limb(hip,kr,19); limb(kr,fr,16)
    limb(sh,el,15); limb(el,hl,13); limb(sh,er,15); limb(er,hr,13)
    limb(sh,hip,23)
    head=P(p.head)
    cv2.circle(frame,head,int(38*scale),INK,-1,cv2.LINE_AA)
    # Fine rim highlight separates the silhouette from dark environments.
    cv2.circle(frame,head,int(38*scale)+2,(48,55,63),2,cv2.LINE_AA)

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
