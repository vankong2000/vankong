import bpy, sys, pathlib, math
from mathutils import Vector, Matrix
root=pathlib.Path.cwd()/"library_source"/"OXYGEN_Forge"
sys.path.insert(0,str(root))
from engine.oxygen_forge.characters import CharacterLibrary, build_character
lib=CharacterLibrary()
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.render.engine='CYCLES'; scene.cycles.samples=4; scene.cycles.use_denoising=False
scene.render.resolution_x=640; scene.render.resolution_y=360; scene.render.resolution_percentage=100
scene.frame_start=1; scene.frame_end=360; scene.render.fps=12
scene.world.color=(0.16,0.16,0.16)
out=pathlib.Path('motion_frames'); out.mkdir(exist_ok=True)
def aim(obj,pt): obj.rotation_euler=(Vector(pt)-obj.location).to_track_quat('-Z','Y').to_euler()
def mat(name,col):
 m=bpy.data.materials.new(name); m.diffuse_color=(*col,1); return m
floor=mat('stage',(0.22,0.28,0.34))
bpy.ops.mesh.primitive_plane_add(size=200); bpy.context.object.data.materials.append(floor)
ids=lib.ids()[:2]
for i,cid in enumerate(ids):
 model=build_character(lib.get(cid),lib.catalog)
 coords=[v for p in model.parts for v in p.vertices]
 lo=[min(v[k] for v in coords) for k in range(3)]; hi=[max(v[k] for v in coords) for k in range(3)]
 h=hi[2]-lo[2]; scale=2.0/h
 rootob=bpy.data.objects.new('actor_'+str(i),None); bpy.context.collection.objects.link(rootob)
 rootob.scale=(scale,)*3
 rootob.location=((-1.15 if i==0 else 1.15),0,-lo[2]*scale)
 mats={}
 for p in model.parts:
  mesh=bpy.data.meshes.new(p.name); mesh.from_pydata(p.vertices,[],p.faces); mesh.update()
  ob=bpy.data.objects.new(p.name,mesh); bpy.context.collection.objects.link(ob); ob.parent=rootob
  if p.color not in mats:
   m=bpy.data.materials.new(p.color); m.use_nodes=True
   bs=m.node_tree.nodes.get('Principled BSDF'); bs.inputs['Base Color'].default_value=tuple((int(p.color[k:k+2],16)/255)**2.2 for k in (1,3,5))+(1,); bs.inputs['Roughness'].default_value=.65; mats[p.color]=m
  mesh.materials.append(mats[p.color])
  for f in mesh.polygons: f.use_smooth=p.smooth
  name=p.name.lower()
  print('PART',cid,p.name,flush=True)
  # Rigid part motion around its upper attachment, in the original mesh coordinates.
  arm=any(x in name for x in ('arm','hand','wrist','finger','thumb','palm'))
  leg=any(x in name for x in ('leg','thigh','shin','foot','shoe','boot'))
  if arm or leg:
   center=[sum(v[k] for v in p.vertices)/len(p.vertices) for k in range(3)]
   side=1 if center[0] >= (lo[0]+hi[0])/2 else -1
   pivot=Vector((center[0],center[1],max(v[2] for v in p.vertices)))
   for frame in range(1,361,6):
    t=(frame-1)/12; angle=side*(.23 if arm else -.20)*math.sin(t*5+i)
    ob.rotation_euler[0]=angle
    rot=ob.rotation_euler.to_matrix(); ob.location=pivot-rot@pivot
    ob.keyframe_insert(data_path='rotation_euler',frame=frame); ob.keyframe_insert(data_path='location',frame=frame)
 for f in range(1,361,12):
  t=(f-1)/12
  rootob.location.x=(-1.15 if i==0 else 1.15)+.12*math.sin(t*.6+i)
  rootob.keyframe_insert(data_path='location',frame=f)
bpy.ops.object.camera_add(); cam=bpy.context.object; scene.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=5.6
for pos,power,size in [((2,-4,6),800,5),((-4,-2,4),600,4),((0,4,5),900,4)]:
 bpy.ops.object.light_add(type='AREA',location=pos); ob=bpy.context.object; ob.data.energy=power; ob.data.size=size; aim(ob,(0,0,1))
for f in (1,120,240,360):
 cam.location=(1.1*math.sin(f/120),-7,2.5); aim(cam,(0,0,1)); cam.keyframe_insert(data_path='location',frame=f); cam.keyframe_insert(data_path='rotation_euler',frame=f)
for f in range(1,361):
 scene.frame_set(f); scene.render.filepath=str(out/('frame_%04d.png'%f)); bpy.ops.render.render(write_still=True)

# Trigger motion test after workflow registration.
