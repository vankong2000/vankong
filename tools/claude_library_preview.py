import sys, pathlib, math
import bpy
from mathutils import Vector
root=pathlib.Path.cwd()/"library_source"/"OXYGEN_Forge"
sys.path.insert(0,str(root))
from engine.oxygen_forge.characters import CharacterLibrary, build_character
lib=CharacterLibrary()
out=pathlib.Path("library_frames"); out.mkdir(exist_ok=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=12
scene.cycles.use_denoising=False
scene.render.resolution_x=480; scene.render.resolution_y=640; scene.render.resolution_percentage=100
scene.world.color=(0.12,0.12,0.12)
def aim(obj, point):
    obj.rotation_euler=(Vector(point)-obj.location).to_track_quat('-Z','Y').to_euler()
for i,cid in enumerate(lib.ids()):
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    model=build_character(lib.get(cid),lib.catalog)
    mats={}
    objects=[]
    for p in model.parts:
        mesh=bpy.data.meshes.new(p.name); mesh.from_pydata(p.vertices,[],p.faces); mesh.update()
        ob=bpy.data.objects.new(p.name,mesh); bpy.context.collection.objects.link(ob); objects.append(ob)
        if p.color not in mats:
            mat=bpy.data.materials.new(p.color); mat.diffuse_color=tuple((int(p.color[k:k+2],16)/255)**2.2 for k in (1,3,5))+(1,); mat.use_nodes=True
            bs=mat.node_tree.nodes.get('Principled BSDF'); bs.inputs['Base Color'].default_value=mat.diffuse_color; bs.inputs['Roughness'].default_value=.65; mats[p.color]=mat
        mesh.materials.append(mats[p.color])
        for f in mesh.polygons: f.use_smooth=p.smooth
    coords=[v for p in model.parts for v in p.vertices]
    lo=[min(v[k] for v in coords) for k in range(3)]; hi=[max(v[k] for v in coords) for k in range(3)]
    center=Vector([(lo[k]+hi[k])/2 for k in range(3)])
    h=max(hi[2]-lo[2],(hi[0]-lo[0])*1.4,(hi[1]-lo[1])*1.4)
    bpy.ops.object.camera_add(); cam=bpy.context.object; scene.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=h*1.25
    for pos,power,size in [((3,-4,5),450,4),((-3,-2,3),250,3),((0,3,4),350,3)]:
        bpy.ops.object.light_add(type='AREA',location=center+Vector(pos)); light=bpy.context.object; light.data.energy=power; light.data.shape='DISK'; light.data.size=size; aim(light,center)
    for j,offset in enumerate([(0,-3,0.3),(1.5,-2.6,0.3)]):
        cam.location=center+Vector(offset)*h; aim(cam,center)
        scene.render.filepath=str(out/('frame_%03d.png'%(2*i+j))); bpy.ops.render.render(write_still=True)
    print('RENDERED',cid,flush=True)
pathlib.Path('library_count.txt').write_text(str(len(lib.ids())))
