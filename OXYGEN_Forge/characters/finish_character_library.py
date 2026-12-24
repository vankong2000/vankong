import bpy, colorsys, json, pathlib, sys

SKIN_COLORS = {
    "skin": (0.055, 0.76, 0.85, 1.0),
    "skin_light": (0.34, 0.90, 0.96, 1.0),
    "skin_shadow": (0.018, 0.39, 0.47, 1.0),
}
CLOTHING_MATERIALS = ("cloth", "cloth_dark", "accent")

def set_material_color(mat, rgba):
    mat.diffuse_color = rgba
    mat.use_nodes = True
    principled = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if principled:
        principled.inputs["Base Color"].default_value = rgba
        principled.inputs["Roughness"].default_value = 0.72

def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    root = pathlib.Path(args[args.index("--rigged") + 1]).resolve()
    blend_files = sorted(root.glob("*.blend"))
    if len(blend_files) != 70:
        raise RuntimeError("Expected 70 character source scenes; found %d" % len(blend_files))

    report = {"expected_characters": 70, "processed": 0, "failed": [], "characters": []}
    for index, blend_path in enumerate(blend_files):
        bpy.ops.wm.open_mainfile(filepath=str(blend_path))
        materials = {m.name: m for m in bpy.data.materials}
        missing = [name for name in (*SKIN_COLORS.keys(), *CLOTHING_MATERIALS) if name not in materials]
        if missing:
            raise RuntimeError("%s missing required materials: %s" % (blend_path.stem, ", ".join(missing)))

        for name, rgba in SKIN_COLORS.items():
            set_material_color(materials[name], rgba)

        # Every role receives its own coordinated outfit palette while retaining
        # the existing garment geometry, seams, accessories and material regions.
        hue = (index * 0.618033988749895) % 1.0
        outfit = {
            "cloth": (*colorsys.hsv_to_rgb(hue, 0.58, 0.78), 1.0),
            "cloth_dark": (*colorsys.hsv_to_rgb(hue, 0.66, 0.40), 1.0),
            "accent": (*colorsys.hsv_to_rgb((hue + 0.13) % 1.0, 0.48, 0.94), 1.0),
        }
        for name, rgba in outfit.items():
            set_material_color(materials[name], rgba)

        bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
        glb_path = blend_path.with_suffix(".glb")
        result = bpy.ops.export_scene.gltf(
            filepath=str(glb_path),
            export_format="GLB",
            export_skins=True,
            export_animations=True,
            export_cameras=False,
            export_lights=False,
            export_yup=True,
        )
        if "FINISHED" not in result or not glb_path.exists() or glb_path.stat().st_size < 10000:
            raise RuntimeError("GLB export failed for " + blend_path.stem)

        report["characters"].append({
            "role": blend_path.stem,
            "skin_materials": sorted(SKIN_COLORS),
            "outfit_materials": sorted(outfit),
            "glb_bytes": glb_path.stat().st_size,
        })
        report["processed"] += 1
        print("FINISHED_CHARACTER", blend_path.stem, "GLB_BYTES", glb_path.stat().st_size, flush=True)

    if report["processed"] != 70:
        raise RuntimeError("Not all 70 characters were processed")
    report_path = root.parent / "character_finish_qc.json"
    report_path.write_text(json.dumps(report, indent=2))
    print("CHARACTER_FINISH_QC_PASS", report["processed"], flush=True)

if __name__ == "__main__":
    main()
