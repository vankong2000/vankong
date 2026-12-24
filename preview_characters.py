import bpy, glob, os, math
from mathutils import Vector
files=sorted(glob.glob("OXYGEN_Forge/rigged/**/*.glb",recursive=True))
if not files: raise RuntimeError("No GLB files")
out=os.path.abspath("character_preview")
os.makedirs(out,exist_ok=True)
scene=bpy.context.scene
# Prefer Eevee for deterministic headless rendering: some Ubuntu Blender builds
# ship Cycles without OpenImageDenoiser, which makes an otherwise valid render fail.
engine_ids={item.identifier for item in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items}
if 'BLENDER_EEVEE_NEXT' in engine_ids:
    scene.render.engine='BLENDER_EEVEE_NEXT'
elif 'BLENDER_EEVEE' in engine_ids:
    scene.render.engine='BLENDER_EEVEE'
else:
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.cycles.samples=16
    scene.cycles.use_denoising=False
    for layer in scene.view_layers:
        layer.cycles.use_denoising=False
print("PREVIEW_RENDER_ENGINE", scene.render.engine)
scene.world.color=(0.35,0.35,0.35)
if scene.world.use_nodes:
    bg=scene.world.node_tree.nodes.get('Background')
    if bg: bg.inputs['Strength'].default_value=0.8
scene.display.shading.light='STUDIO'
scene.display.shading.color_type='MATERIAL'
scene.display.shading.show_shadows=True
scene.display.shading.show_cavity=True
scene.render.resolution_x=640
scene.render.resolution_y=360
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
selected_files=files[:6]
for j, file in enumerate(selected_files):
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(file))
    meshes=[o for o in scene.objects if o.type=='MESH']
    if not meshes: raise RuntimeError("No meshes: "+file)
    bpy.context.view_layer.update()
    pts=[o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    lo=Vector(tuple(min(p[k] for p in pts) for k in range(3)))
    hi=Vector(tuple(max(p[k] for p in pts) for k in range(3)))
    center=(lo+hi)/2
    size=max((hi-lo).length,0.1)
    bpy.ops.object.camera_add()
    cam=bpy.context.object
    cam.data.type='ORTHO'
    cam.data.ortho_scale=size*1.35
    cam.data.clip_end=max(1000,size*20)
    scene.camera=cam
    bpy.ops.object.light_add(type='AREA',location=center+Vector((size,-size,size*2)))
    light=bpy.context.object
    light.data.energy=1000*size*size
    light.data.size=size*2
    light.rotation_euler=(center-light.location).to_track_quat('-Z','Y').to_euler()
    for k in range(5):
        angle=(k-2)*0.18
        cam.location=center+Vector((math.sin(angle)*size*3,-math.cos(angle)*size*3,size*.6))
        cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=os.path.join(out,'frame_%03d.png'%(j*5+k))
        print('RENDER_FRAME', j*5+k, 'CHARACTER', os.path.basename(file), flush=True)\n        bpy.ops.render.render(write_still=True)
expected=min(len(files),6)*5\nactual=len(glob.glob(os.path.join(out,'frame_*.png')))\nif actual != expected:\n    raise RuntimeError('Expected %d preview frames, found %d' % (expected, actual))\nprint('PREVIEW_COMPLETE', actual)
