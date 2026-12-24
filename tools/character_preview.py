import bpy, math, glob
from mathutils import Vector
files=sorted(glob.glob("OXYGEN_Forge/rigged/**/*.glb",recursive=True))
if not files: raise RuntimeError("No GLB files")
for i,f in enumerate(files[:3]):
 bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
 bpy.ops.import_scene.gltf(filepath=f)
 meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
 if not meshes: raise RuntimeError("No mesh "+f)
 pts=[o.matrix_world @ Vector(v) for o in meshes for v in o.bound_box]
 lo=Vector(tuple(min(p[k] for p in pts) for k in range(3))); hi=Vector(tuple(max(p[k] for p in pts) for k in range(3)))
 c=(lo+hi)/2; d=max((hi-lo).length,0.01)
 bpy.ops.object.camera_add(location=c+Vector((1.5,-2,1))*d)
 cam=bpy.context.object; cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.camera=cam
 cam.data.type='ORTHO'; cam.data.ortho_scale=d*1.25
 bpy.ops.object.light_add(type='AREA',location=c+Vector((1,-2,3))*d)
 bpy.context.object.data.energy=1500*d*d; bpy.context.object.data.shape='DISK'; bpy.context.object.data.size=2*d
 bpy.context.object.rotation_euler=(c-bpy.context.object.location).to_track_quat('-Z','Y').to_euler()
 s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=4; s.cycles.use_denoising=True
 s.render.resolution_x=640; s.render.resolution_y=360; s.render.resolution_percentage=100
 s.render.image_settings.file_format='PNG'
 for frame in range(10):
  s.frame_set(frame+1)
  angle=2*math.pi*frame/10
  cam.location=c+Vector((2.5*math.sin(angle),-2.5*math.cos(angle),0.8))*d
  cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
  s.render.filepath=f"/tmp/oxygen_frames/{i*10+frame:03d}.png"
  bpy.ops.render.render(write_still=True)
