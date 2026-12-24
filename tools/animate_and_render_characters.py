import bpy, json, math, os, pathlib
from mathutils import Vector

ROOT = pathlib.Path("OXYGEN_Forge/rigged")
OUT = pathlib.Path("motion_preview")
OUT.mkdir(exist_ok=True)
ROLES = ["actor", "athlete", "doctor", "builder", "scientist", "filmmaker"]
FPS = 12
FRAMES_PER_ROLE = 60
WIDTH, HEIGHT = 640, 360
REPORT = {"roles": [], "fps": FPS, "frames_per_role": FRAMES_PER_ROLE,
          "scope": "Rendered cyclic gait, arm swing, elbow/wrist and finger articulation; evaluated-mesh deformation displacement check."}

def set_pose(arm, frame, phase):
    bpy.context.scene.frame_set(frame)
    for side, sign in (("L", 1.0), ("R", -1.0)):
        def key(name, x=0.0, y=0.0, z=0.0):
            bone = arm.pose.bones.get(name)
            if bone is None:
                return
            bone.rotation_mode = "XYZ"
            bone.rotation_euler = (x, y, z)
            bone.keyframe_insert(data_path="rotation_euler", frame=frame, group=name)
        gait = math.sin(phase) * sign
        key(side + "_thigh", x=0.42 * gait)
        key(side + "_shin", x=max(0.0, -0.48 * gait))
        key(side + "_upper_arm", x=-0.34 * gait, z=0.05 * sign)
        key(side + "_forearm", x=0.18 + 0.22 * max(0.0, gait))
        key(side + "_hand", z=0.10 * math.sin(phase + sign * 0.35))
        for finger in ("index", "middle", "ring", "little"):
            key(side + "_" + finger + "_proximal", x=0.22 + 0.10 * math.sin(phase))
            key(side + "_" + finger + "_middle", x=0.16)
            key(side + "_" + finger + "_distal", x=0.10)
        key(side + "_thumb_1", x=0.10, z=0.18 * sign)
        key(side + "_thumb_2", x=0.12)

def mesh_snapshot(meshes):
    bpy.context.view_layer.update()
    result = []
    deps = bpy.context.evaluated_depsgraph_get()
    for obj in meshes:
        ev = obj.evaluated_get(deps)
        me = ev.to_mesh()
        result.append((obj.name, [ev.matrix_world @ v.co for v in me.vertices]))
        ev.to_mesh_clear()
    return result

def displacement(a, b):
    lookup = {name: verts for name, verts in b}
    maximum = 0.0
    changed = 0
    for name, verts in a:
        other = lookup.get(name, [])
        if len(verts) != len(other):
            continue
        for p, q in zip(verts, other):
            d = (p - q).length
            maximum = max(maximum, d)
            if d > 1e-5:
                changed += 1
    return maximum, changed

for role_index, role in enumerate(ROLES):
    blend = ROOT / (role + ".blend")
    if not blend.exists():
        raise RuntimeError("Missing character blend: " + str(blend))
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    scene = bpy.context.scene
    armatures = [o for o in scene.objects if o.type == "ARMATURE"]
    meshes = [o for o in scene.objects if o.type == "MESH"]
    if len(armatures) != 1 or not meshes:
        raise RuntimeError("%s: expected one armature and mesh objects" % role)
    arm = armatures[0]
    bound = [o for o in meshes if any(m.type == "ARMATURE" and m.object == arm for m in o.modifiers)]
    if not bound:
        raise RuntimeError("%s: no mesh bound to armature" % role)

    # Remove pre-existing actions so the generated motion is deterministic.
    if arm.animation_data:
        arm.animation_data_clear()
    scene.frame_start, scene.frame_end = 1, FRAMES_PER_ROLE
    for f in range(1, FRAMES_PER_ROLE + 1, 6):
        phase = 2.0 * math.pi * (f - 1) / FRAMES_PER_ROLE
        set_pose(arm, f, phase)
    scene.frame_set(1)
    rest = mesh_snapshot(bound)
    scene.frame_set(16)
    moved = mesh_snapshot(bound)
    max_delta, changed_vertices = displacement(rest, moved)
    if max_delta < 1e-4 or changed_vertices < 10:
        raise RuntimeError("%s: deformation check failed (max_delta=%.8f, changed=%d)" % (role, max_delta, changed_vertices))
    if arm.animation_data and arm.animation_data.action:
        arm.animation_data.action.name = role + "_Walk_ArmHand_FullBody"
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 8
    # Ubuntu Blender package is built without OpenImageDenoiser (OIDN).
    # Disable denoising explicitly so Cycles renders work on the CI runner.
    scene.cycles.use_denoising = False
    for layer in scene.view_layers:
        layer.cycles.use_denoising = False
    scene.render.resolution_x, scene.render.resolution_y = WIDTH, HEIGHT
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = False
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.025, 0.04, 0.065, 1)
        bg.inputs["Strength"].default_value = 0.45

    bpy.context.view_layer.update()
    points = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    lo = Vector(tuple(min(p[i] for p in points) for i in range(3)))
    hi = Vector(tuple(max(p[i] for p in points) for i in range(3)))
    center = (lo + hi) * 0.5
    dims = hi - lo
    size = max(dims.length, 0.5)
    bpy.ops.mesh.primitive_plane_add(size=size * 10, location=(center.x, center.y, lo.z - 0.03))
    floor = bpy.context.object
    floor.name = "Motion_Test_Floor"
    mat = bpy.data.materials.new("Motion_Test_Floor_Material")
    mat.diffuse_color = (0.035, 0.055, 0.085, 1)
    mat.use_nodes = True
    mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = mat.diffuse_color
    mat.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.9
    floor.data.materials.append(mat)

    bpy.ops.object.camera_add(location=center + Vector((size * 2.8, -size * 3.5, dims.z * 0.18)))
    cam = bpy.context.object
    cam.name = "Motion_Test_Camera"
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = max(dims.z * 1.55, dims.x * 2.1, dims.y * 2.1, 2.0)
    cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 50
    scene.camera = cam

    for name, offset, power, radius in (
        ("Key", (1.4, -2.0, 2.3), 1000, 1.5),
        ("Fill", (-1.8, -0.8, 1.0), 450, 2.0),
        ("Rim", (0.2, 1.8, 1.8), 750, 1.3)):
        bpy.ops.object.light_add(type="AREA", location=center + Vector(offset) * size)
        light = bpy.context.object
        light.name = "Motion_" + name
        light.data.energy = power * size * size
        light.data.shape = "DISK"
        light.data.size = radius * size
        light.rotation_euler = (center - light.location).to_track_quat("-Z", "Y").to_euler()

    scene.render.fps = FPS
    scene.render.filepath = str((OUT / ("frame_%04d.png" % (role_index * FRAMES_PER_ROLE + 1))).resolve())
    for frame in range(1, FRAMES_PER_ROLE + 1):
        scene.frame_set(frame)
        scene.render.filepath = str((OUT / ("frame_%04d.png" % (role_index * FRAMES_PER_ROLE + frame))).resolve())
        bpy.ops.render.render(write_still=True)
        if frame % 12 == 0:
            print("MOTION_RENDER", role, frame, "/", FRAMES_PER_ROLE, flush=True)
    REPORT["roles"].append({"role": role, "max_vertex_displacement": max_delta,
                           "changed_vertices": changed_vertices, "animation": arm.animation_data.action.name})
    print("MOTION_DEFORMATION_PASS", role, "max_delta", max_delta, "changed", changed_vertices, flush=True)

expected = len(ROLES) * FRAMES_PER_ROLE
actual = len(list(OUT.glob("frame_*.png")))
if actual != expected:
    raise RuntimeError("Expected %d rendered frames, found %d" % (expected, actual))
REPORT["rendered_frames"] = actual
REPORT["passed_roles"] = len(REPORT["roles"])
pathlib.Path("OXYGEN_Forge/motion_deformation_qc.json").write_text(json.dumps(REPORT, indent=2))
print("MOTION_TEST_PASS", REPORT["passed_roles"], "ROLES", actual, "FRAMES", flush=True)
