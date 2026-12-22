"""Headless Blender scene bootstrap for IF OXYGEN.
Run: blender -b --python tools/blender_scene.py -- --output build/blender.mp4
"""
import bpy, math, sys
from mathutils import Vector

W,H,FPS=1920,1080,60

def mat(name,color):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); return m

BLACK=mat("IF_OXYGEN_BLACK",(0.005,0.005,0.005))
WORLD=mat("WORLD_COLOR",(0.18,0.42,0.70))

def sphere(name,loc,scale,material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; o.data.materials.append(material); return o

def bone(name,a,b,r=0.045):
    d=Vector(b)-Vector(a); mid=(Vector(a)+Vector(b))/2
    bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=r,depth=d.length,location=mid)
    o=bpy.context.object; o.name=name; o.data.materials.append(BLACK)
    o.rotation_mode="QUATERNION"; o.rotation_quaternion=d.to_track_quat("Z","Y"); return o

def build_stickman():
    sphere("Head",(0,0,2.0),(.25,.25,.25),BLACK)
    bone("Body",(0,0,1.75),(0,0,1.0),.07)
    bone("ArmL",(0,0,1.6),(-.45,0,1.2),.055); bone("ArmR",(0,0,1.6),(.45,0,1.2),.055)
    bone("LegL",(0,0,1.0),(-.35,0,.25),.06); bone("LegR",(0,0,1.0),(.35,0,.25),.06)

def main():
    sc=bpy.context.scene; sc.render.resolution_x=W; sc.render.resolution_y=H; sc.render.resolution_percentage=50
    sc.render.fps=FPS; sc.render.image_settings.file_format="FFMPEG"; sc.render.ffmpeg.format="MPEG4"; sc.render.ffmpeg.codec="H264"
    sc.world.color=(.05,.08,.12)
    bpy.ops.object.camera_add(location=(0,-8,2.5)); cam=bpy.context.object; sc.camera=cam
    cam.rotation_euler=(math.radians(78),0,0)
    build_stickman()
    out="build/blender.mp4"
    if "--output" in sys.argv:
        out=sys.argv[sys.argv.index("--output")+1]
    sc.render.filepath=out
    sc.frame_start=1; sc.frame_end=FPS*5
    bpy.ops.wm.save_as_mainfile(filepath="build/if_oxygen_scene.blend")
    bpy.ops.render.render(animation=True)

if __name__=="__main__": main()
