import bpy, glob, os, math
from mathutils import Vector

files = sorted(glob.glob("OXYGEN_Forge/rigged/**/*.glb", recursive=True))
if len(files) < 6:
    raise RuntimeError("Expected at least six finished GLB characters")
out = os.path.abspath("character_preview")
os.makedirs(out, exist_ok=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 32
scene.cycles.use_denoising = False
for layer in scene.view_layers:
    layer.cycles.use_denoising = False
scene.render.resolution_x = 960
scene.render.resolution_y = 540
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.film_transparent = False
scene.world.use_nodes = True
world_bg = scene.world.node_tree.nodes.get("Background")
if world_bg:
    world_bg.inputs["Color"].default_value = (0.035, 0.05, 0.075, 1.0)
    world_bg.inputs["Strength"].default_value = 0.35

selected_files = files[:6]
for j, file in enumerate(selected_files):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    scene.camera = None
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(file))
    meshes = [o for o in scene.objects if o.type == "MESH"]
    if not meshes:
        raise RuntimeError("No meshes imported: " + file)
    bpy.context.view_layer.update()
    points = [o.matrix_world @ Vector(corner) for o in meshes for corner in o.bound_box]
    lo = Vector(tuple(min(p[k] for p in points) for k in range(3)))
    hi = Vector(tuple(max(p[k] for p in points) for k in range(3)))
    center = (lo + hi) * 0.5
    dimensions = hi - lo
    height = max(dimensions.z, 0.1)
    size = max(dimensions.length, 0.1)
    bpy.ops.mesh.primitive_plane_add(size=size * 12, location=(center.x, center.y, lo.z - 0.025))
    floor = bpy.context.object
    floor.name = "Preview_Studio_Floor"
    floor_mat = bpy.data.materials.new("Preview_Studio_Matte")
    floor_mat.diffuse_color = (0.045, 0.06, 0.085, 1.0)
    floor_mat.use_nodes = True
    floor_bsdf = next(n for n in floor_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    floor_bsdf.inputs["Base Color"].default_value = floor_mat.diffuse_color
    floor_bsdf.inputs["Roughness"].default_value = 0.88
    floor.data.materials.append(floor_mat)
    bpy.ops.object.camera_add()
    cam = bpy.context.object
    cam.name = "Preview_Studio_Camera"
    cam.data.type = "ORTHO"
    cam.data.clip_start = 0.01
    cam.data.clip_end = size * 20
    cam.data.ortho_scale = max(height * (16.0 / 9.0) * 1.16, dimensions.x * 1.8, dimensions.y * 1.8)
    scene.camera = cam
    def add_area(name, offset, energy_factor, light_size_factor):
        location = center + Vector(offset) * size
        bpy.ops.object.light_add(type="AREA", location=location)
        light = bpy.context.object
        light.name = name
        light.data.energy = energy_factor * size * size
        light.data.shape = "DISK"
        light.data.size = light_size_factor * size
        light.rotation_euler = (center - light.location).to_track_quat("-Z", "Y").to_euler()
    add_area("Studio_Key", (1.4, -1.8, 2.2), 1150, 1.6)
    add_area("Studio_Fill", (-1.8, -0.7, 0.9), 520, 2.0)
    add_area("Studio_Rim", (0.2, 1.8, 1.8), 900, 1.3)
    for k in range(5):
        angle = (k - 2) * 0.22
        cam.location = center + Vector((math.sin(angle) * size * 2.9, -math.cos(angle) * size * 2.9, height * 0.12))
        cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(out, "frame_%03d.png" % (j * 5 + k))
        print("RENDER_FRAME", j * 5 + k, "CHARACTER", os.path.basename(file), flush=True)
        bpy.ops.render.render(write_still=True)
expected = len(selected_files) * 5
actual = len(glob.glob(os.path.join(out, "frame_*.png")))
if actual != expected:
    raise RuntimeError("Expected %d preview frames, found %d" % (expected, actual))
print("PREVIEW_COMPLETE", actual)
