import bpy, glob, os, math
from mathutils import Vector
files=sorted(glob.glob("OXYGEN_Forge/rigged/**/*.glb",recursive=True))
if not files: raise RuntimeError("No GLB files")
files=files[:6]
out=os.path.abspath("character_preview")
os.makedirs(out,exist_ok=True)
for i in range(30):
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(files[min(i//5,len(files)-1)]))
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
    if not meshes: raise RuntimeError("No meshes")
    pts=[o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    lo=Vector(tuple(min(p[k] for p in pts) for k in range(3)))
    hi=Vector(tuple(max(p[k] for p in pts) for k in range(3)))
    center=(lo+hi)/2
    size=max((hi-lo).length,0.1)
    scene=bpy.context.scene
    bpy.ops.object.camera_add(location=center+Vector((size*1.5,-size*2,size*.9)))
    cam=bpy.context.object
    cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO'; cam.data.ortho_scale=size*1.35
    scene.camera=cam
    bpy.ops.object.light_add(type='AREA',location=center+Vector((size,-size,size*2)))
    light=bpy.context.object; light.data.energy=1000*size*size; light.data.shape='DISK'; light.data.size=size*2
    light.rotation_euler=(center-light.location).to_track_quat('-Z','Y').to_euler()
    scene.render.engine='CYCLES'; scene.cycles.samples=8
    scene.render.resolution_x=640; scene.render.resolution_y=360; scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.filepath=os.path.join(out,'frame_%03d.png'%i)
    bpy.ops.render.render(write_still=True)
