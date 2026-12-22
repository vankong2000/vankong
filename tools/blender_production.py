"""True 3D Blender backend for IF OXYGEN. Run with:
blender -b --python tools/blender_production.py -- --output build/if-oxygen-blender.mp4 --seconds 30
"""
import bpy, math, sys, os
from mathutils import Vector

W,H,FPS=1920,1080,60
def args():
    a=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    out="build/if-oxygen-blender.mp4"; seconds=30.0
    for i,v in enumerate(a):
        if v=="--output" and i+1<len(a): out=a[i+1]
        if v=="--seconds" and i+1<len(a): seconds=float(a[i+1])
    return out,seconds

def material(name,color,metal=0.0,rough=.65,emission=0.0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1)
    m.use_nodes=True; bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*color,1)
    bs.inputs["Metallic"].default_value=metal; bs.inputs["Roughness"].default_value=rough
    if emission:
        bs.inputs["Emission Color"].default_value=(*color,1); bs.inputs["Emission Strength"].default_value=emission
    return m

BLACK=material("Stickman | deep matte black",(.006,.008,.012),rough=.38)
FLOOR=material("Ground | graphite",(.055,.075,.085),rough=.9)
BLUE=material("Atmosphere | midnight blue",(.018,.045,.09),rough=1)
METAL=material("Machine | brushed titanium",(.18,.28,.34),.72,.28)
GLOW=material("Device | cyan energy",(.02,.75,.95),.25,.22,3.5)
ORANGE=material("Impact | hot amber",(1,.19,.025),.05,.3,2.5)
WHITE=material("Key light panels",(.8,.9,1),rough=.4,emission=.2)

def smooth(o):
    if o.type=="MESH":
        for p in o.data.polygons: p.use_smooth=True
    return o

def sphere(name,loc,scale,mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; o.data.materials.append(mat); return smooth(o)

def cube(name,loc,scale,mat,bevel=.08):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(mat)
    if bevel:
        mod=o.modifiers.new("Soft machined edges","BEVEL"); mod.width=bevel; mod.segments=3
        o.modifiers.new("Weighted corner normals","WEIGHTED_NORMAL")
    return o

def segment(name,radius,mat):
    bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=radius,depth=1,location=(0,0,0))
    o=bpy.context.object; o.name=name; o.data.materials.append(mat); return smooth(o)

def place_segment(o,a,b,frame=None):
    va,vb=Vector(a),Vector(b); d=vb-va
    o.location=(va+vb)*.5; o.rotation_mode="QUATERNION"; o.rotation_quaternion=d.to_track_quat("Z","Y"); o.scale=(1,1,d.length)
    if frame is not None:
        o.keyframe_insert(data_path="location",frame=frame)
        o.keyframe_insert(data_path="rotation_quaternion",frame=frame)
        o.keyframe_insert(data_path="scale",frame=frame)

def make_character():
    rig={}
    rig["head"]=sphere("Stickman / head",(0,0,0),(.22,.22,.22),BLACK)
    for n,r in [("torso",.075),("upper_arm_L",.047),("upper_arm_R",.047),("forearm_L",.04),("forearm_R",.04),("thigh_L",.055),("thigh_R",.055),("shin_L",.045),("shin_R",.045)]:
        rig[n]=segment("Stickman / "+n,r,BLACK)
    rig["hands"]=[sphere("Stickman / hand L",(0,0,0),(.065,.065,.065),BLACK),sphere("Stickman / hand R",(0,0,0),(.065,.065,.065),BLACK)]
    rig["feet"]=[sphere("Stickman / foot L",(0,0,0),(.12,.07,.06),BLACK),sphere("Stickman / foot R",(0,0,0),(.12,.07,.06),BLACK)]
    return rig

def character_frame(rig,frame,action,u):
    phase=u*math.tau*2.4
    stride=math.sin(phase)
    x=-2.4+4.8*(frame/(30*FPS))
    y=0.0; z=1.35
    lean=0.0; armL=-.25; armR=.25; legL=.0; legR=.0
    if action in ("walk","run","sprint"):
        amp={"walk":.34,"run":.62,"sprint":.78}[action]
        legL=stride*amp; legR=-stride*amp; armL=-legL*.9; armR=-legR*.9
        z+=abs(math.sin(phase*2))*(.04 if action=="walk" else .09); lean=.12 if action!="walk" else .04
    elif action=="jump":
        z+=1.2*math.sin(math.pi*u); armL=-1.1; armR=1.1; legL=-.45; legR=.45
    elif action in ("fall","slip"):
        z=max(.45,1.35-.8*u); lean=1.0*u; armL=-1.4; armR=1.4; legL=-.8; legR=.8
    elif action in ("fear","reaction"):
        armL=-1.45; armR=1.45; z+=.05*math.sin(u*math.tau*5)
    elif action=="dodge":
        x+=.8*math.sin(math.pi*u); z-=.3*math.sin(math.pi*u); lean=-.8; armL=-1; armR=1
    elif action=="push":
        lean=.55; armL=-1.15; armR=-1.15; x+=.45*u
    elif action=="throw":
        armL=-.2; armR=-1.5*math.sin(math.pi*u)
    elif action=="catch":
        armL=-1.15; armR=1.15
    elif action=="climb":
        z+=.55*u; armL=math.sin(phase)*1.0; armR=-math.sin(phase)*1.0; legL=-armL*.6; legR=-armR*.6
    elif action=="crawl":
        z=.62; lean=.8; armL=math.sin(phase); armR=-armL; legL=-armL*.5; legR=-legL
    elif action=="fly":
        z+=.9; armL=-1.1; armR=1.1; legL=-.4; legR=.4
    elif action=="fight":
        lean=.28; armL=-1.4*math.sin(math.pi*u); armR=.65
    elif action=="impact":
        lean=.35; armL=1.2; armR=-1.2
    hip=(x,y,z); shoulder=(x+lean*.18,y,z+.78); head=(x+lean*.22,y,z+1.12)
    def endpoint(origin,angle,length,side,forward=0):
        return (origin[0]+math.sin(angle)*length*side+forward,origin[1],origin[2]+math.cos(angle)*length)
    elbowL=endpoint(shoulder,armL*.55,.34,-1); elbowR=endpoint(shoulder,armR*.55,.34,1)
    handL=endpoint(elbowL,armL,.34,-1); handR=endpoint(elbowR,armR,.34,1)
    kneeL=endpoint(hip,legL*.55,.43,-1); kneeR=endpoint(hip,legR*.55,.43,1)
    footL=endpoint(kneeL,legL,.43,-1); footR=endpoint(kneeR,legR,.43,1)
    rig["head"].location=head; rig["head"].keyframe_insert(data_path="location",frame=frame)
    pairs={"torso":(hip,shoulder),"upper_arm_L":(shoulder,elbowL),"upper_arm_R":(shoulder,elbowR),
      "forearm_L":(elbowL,handL),"forearm_R":(elbowR,handR),"thigh_L":(hip,kneeL),"thigh_R":(hip,kneeR),
      "shin_L":(kneeL,footL),"shin_R":(kneeR,footR)}
    for name,(a,b) in pairs.items(): place_segment(rig[name],a,b,frame)
    for o,p in zip(rig["hands"],(handL,handR)): o.location=p; o.keyframe_insert(data_path="location",frame=frame)
    for o,p in zip(rig["feet"],(footL,footR)): o.location=p; o.keyframe_insert(data_path="location",frame=frame)

def add_environment():
    cube("Stage / ground",(0,0,-.22),(40,30,.4),FLOOR,.12)
    cube("Cyclorama",(0,4,8),(40,.3,18),BLUE,.2)
    for x in range(-18,20,3):
        cube("Set / vertical light", (x,3.75,3.2),(.025,.04,6),GLOW,0)
    for x in (-7,7):
        cube("Set / architectural pillar",(x,1,2.3),(.45,.6,4.6),METAL,.08)
    # stage floor inlays
    for x in range(-18,19,2):
        cube("Floor / inlay",(x,-.2,-.005),(.018,18,.012),METAL,0)

def add_props():
    box=cube("Prop / impact crate",(3.0,0,.65),(1.25,1.1,1.3),METAL,.12)
    device=cube("Prop / energy device",(2.7,-.25,1.75),(.55,.42,.75),METAL,.1)
    core=sphere("Prop / glowing core",(2.7,-.49,1.8),(.19,.06,.19),GLOW)
    # glowing rings and orbital machinery
    bpy.ops.mesh.primitive_torus_add(major_radius=.48,minor_radius=.035,major_segments=48,minor_segments=12,location=(2.7,0,1.75),rotation=(math.pi/2,0,0))
    ring=bpy.context.object; ring.name="Prop / containment ring"; ring.data.materials.append(GLOW)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,radius=1,location=(7,2,3.6))
    planet=bpy.context.object; planet.name="Set / distant planet"; planet.scale=(1.4,1.4,1.4); planet.data.materials.append(METAL)
    for o in (device,core,ring):
        o.keyframe_insert(data_path="location",frame=1)
        o.location.x+=.35; o.keyframe_insert(data_path="location",frame=FPS*30)
    return box,device,core,ring

def lighting_camera(scene):
    bpy.ops.object.light_add(type="AREA",location=(-4,-6,8)); key=bpy.context.object; key.name="Lighting / cinematic key"; key.data.energy=1800; key.data.shape="DISK"; key.data.size=7
    key.rotation_euler=(math.radians(25),0,math.radians(-25))
    bpy.ops.object.light_add(type="AREA",location=(5,2,5)); rim=bpy.context.object; rim.name="Lighting / cyan rim"; rim.data.energy=2200; rim.data.color=(.12,.55,1); rim.data.size=5; rim.rotation_euler=(math.radians(55),0,math.radians(145))
    bpy.ops.object.light_add(type="AREA",location=(0,-3,3)); fill=bpy.context.object; fill.name="Lighting / soft fill"; fill.data.energy=450; fill.data.size=6; fill.rotation_euler=(0,0,0)
    bpy.ops.object.camera_add(location=(0,-13,3.4)); cam=bpy.context.object; cam.name="Camera / cinematic tracking"; cam.data.lens=48
    target=Vector((0,0,1.5)); cam.rotation_euler=(target-Vector(cam.location)).to_track_quat("-Z","Y").to_euler()
    scene.camera=cam
    for frame,xx,zoom in [(1,-.7,48),(FPS*5,0,54),(FPS*12,.5,46),(FPS*20,-.4,52),(FPS*30,0,48)]:
        cam.location.x=xx; cam.data.lens=zoom; cam.keyframe_insert(data_path="location",frame=frame); cam.data.keyframe_insert(data_path="lens",frame=frame)
    return cam

def main():
    out,seconds=args(); frames=max(2,int(seconds*FPS))
    bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
    scene=bpy.context.scene
    scene.render.engine="BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys() else "BLENDER_EEVEE"
    if hasattr(scene,"eevee") and hasattr(scene.eevee,"taa_render_samples"): scene.eevee.taa_render_samples=16
    scene.render.resolution_x=W; scene.render.resolution_y=H; scene.render.resolution_percentage=100
    scene.render.fps=FPS; scene.frame_start=1; scene.frame_end=frames
    scene.render.image_settings.file_format="PNG"; scene.render.image_settings.color_mode="RGB"
    frames_dir=os.path.abspath(os.path.join(os.path.dirname(out),"frames")); os.makedirs(frames_dir,exist_ok=True)
    scene.render.filepath=os.path.join(frames_dir,"frame_"); scene.render.use_file_extension=True
    scene.view_settings.view_transform="AgX"
    scene.world.color=(.015,.02,.04)
    add_environment(); box,device,core,ring=add_props(); rig=make_character(); lighting_camera(scene)
    beats=[("walk","walk"),("run","run"),("jump","jump"),("fall","fall"),("dodge","dodge"),("push","push"),("throw","throw"),("catch","catch"),("climb","climb"),("crawl","crawl"),("fly","fly"),("fight","fight"),("impact","impact"),("reaction","reaction")]
    count=len(beats)
    for idx,(label,action) in enumerate(beats):
        start=1+int(idx*frames/count); end=1+int((idx+1)*frames/count)-1
        for fr in range(start,end+1,3):
            u=(fr-start)/max(1,end-start)
            character_frame(rig,fr,action,u)
    # Keyframe a physical prop response during push/impact.
    for fr in (1,frames):
        box.keyframe_insert(data_path="location",frame=fr)
    box.location.x=4.3; box.keyframe_insert(data_path="location",frame=int(frames*.46))
    box.location.x=3.0; box.keyframe_insert(data_path="location",frame=int(frames*.58))
    # Animated explosion light burst.
    bpy.ops.object.light_add(type="POINT",location=(2.8,-.2,1.8)); flash=bpy.context.object; flash.data.energy=0
    for fr,power in [(1,0),(int(frames*.88),0),(int(frames*.88)+2,2400),(int(frames*.88)+12,0)]:
        flash.data.energy=power; flash.data.keyframe_insert(data_path="energy",frame=fr)
    for obj in bpy.data.objects:
        if obj.animation_data and obj.animation_data.action:
            for fc in obj.animation_data.action.fcurves:
                for kp in fc.keyframe_points: kp.interpolation="BEZIER"
    scene.frame_set(1)
    os.makedirs(os.path.dirname(os.path.abspath(out)),exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out)+".blend")
    bpy.ops.render.render(animation=True)
    print("BLENDER_RENDER_COMPLETE",frames_dir,frames,FPS)

if __name__=="__main__": main()
