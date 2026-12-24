import bpy, glob, os
from mathutils import Vector
files=sorted(glob.glob('OXYGEN_Forge/rigged/*.blend'))
assert len(files)==70, len(files)
os.makedirs('preview',exist_ok=True)
for i,f in enumerate(files):
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(f))
    scene=bpy.context.scene
    meshes=[o for o in scene.objects if o.type=='MESH' and not o.hide_render]
    assert meshes, f
    pts=[o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    lo=Vector(tuple(min(p[k] for p in pts) for k in range(3)))
    hi=Vector(tuple(max(p[k] for p in pts) for k in range(3)))
    center=(lo+hi)/2
    size=max((hi-lo).length,0.1)
    bpy.ops.object.camera_add(location=center+Vector((1.5,-2,.9))*size)
    cam=bpy.context.object
    cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO'; cam.data.ortho_scale=size*1.4; scene.camera=cam
    bpy.ops.object.light_add(type='AREA',location=center+Vector((1,-1,2))*size)
    light=bpy.context.object; light.data.energy=1000*size*size; light.data.size=size*2
    light.rotation_euler=(center-light.location).to_track_quat('-Z','Y').to_euler()
    scene.render.engine='CYCLES'; scene.cycles.samples=4
    scene.render.resolution_x=640; scene.render.resolution_y=360; scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.filepath=os.path.abspath('preview/%03d.png'%i)
    bpy.ops.render.render(write_still=True)
