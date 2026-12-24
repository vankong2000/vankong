import bpy, json, pathlib, sys, math, struct
from mathutils import Quaternion

SKIN_EXPECTED = {
    "skin": (0.055, 0.76, 0.85),
    "skin_light": (0.34, 0.90, 0.96),
    "skin_shadow": (0.018, 0.39, 0.47),
}
FINGERS = ("thumb", "index", "middle", "ring", "little")

def near(a, b, tol=0.015):
    return all(abs(float(x) - float(y)) <= tol for x, y in zip(a[:3], b[:3]))

def read_glb_json(path):
    data = path.read_bytes()
    if len(data) < 20 or data[:4] != b"glTF":
        raise RuntimeError("Invalid GLB header")
    length, chunk_type = struct.unpack_from("<I4s", data, 12)
    if chunk_type != b"JSON" or 20 + length > len(data):
        raise RuntimeError("Invalid GLB JSON chunk")
    return json.loads(data[20:20 + length].decode("utf-8"))

def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    root = pathlib.Path(args[args.index("--rigged") + 1]).resolve()
    files = sorted(root.glob("*.blend"))
    if len(files) != 70:
        raise RuntimeError("Expected 70 characters, found %d" % len(files))
    results, outfit_signatures = [], set()
    for f in files:
        bpy.ops.wm.open_mainfile(filepath=str(f))
        errors, tests = [], []
        arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
        required = {"L_hand", "R_hand", "L_forearm", "R_forearm", "L_upper_arm", "R_upper_arm", "L_thigh", "R_thigh", "L_shin", "R_shin"}
        for side in ("L", "R"):
            for finger in FINGERS:
                required.add(side + "_thumb_1" if finger == "thumb" else side + "_" + finger + "_proximal")
        if len(arms) != 1:
            errors.append("Expected exactly one armature")
        else:
            arm = arms[0]
            bone_names = {b.name for b in arm.pose.bones}
            missing = sorted(required - bone_names)
            if missing:
                errors.append("Missing hand/finger/limb bones: " + ", ".join(missing))
            meshes = [o for o in bpy.data.objects if o.type == "MESH"]
            bound = [o for o in meshes if any(m.type == "ARMATURE" and m.object == arm for m in o.modifiers)]
            if not bound:
                errors.append("No skinned mesh with an armature modifier")
            for name in required:
                if name in bone_names and not any(obj.vertex_groups.get(name) for obj in bound):
                    errors.append("No vertex group for " + name)
            for bone in arm.pose.bones:
                if not any(token in bone.name.lower() for token in ("wrist", "thumb", "index", "middle", "ring", "little", "elbow", "forearm", "shin", "upper_arm", "thigh", "ankle", "hand")):
                    continue
                bone.rotation_mode = "QUATERNION"
                old = bone.rotation_quaternion.copy()
                before = bone.matrix.copy()
                bone.rotation_quaternion = Quaternion((1, 0, 0), math.radians(25))
                bpy.context.view_layer.update()
                rotation = before.to_quaternion().rotation_difference(bone.matrix.to_quaternion()).angle
                tests.append({"bone": bone.name, "rotation_radians": rotation})
                if not math.isfinite(rotation) or rotation < 0.01:
                    errors.append("Joint did not rotate: " + bone.name)
                bone.rotation_quaternion = old
                bpy.context.view_layer.update()
            if not tests:
                errors.append("No joint pose tests executed")
        mats = {m.name: m for m in bpy.data.materials}
        for name, expected in SKIN_EXPECTED.items():
            if name not in mats:
                errors.append("Missing cyan body material: " + name)
            elif not near(mats[name].diffuse_color, expected):
                errors.append("Body material is not cyan: " + name)
        for name in ("cloth", "cloth_dark", "accent"):
            if name not in mats:
                errors.append("Missing clothing material: " + name)
        if all(name in mats for name in ("cloth", "cloth_dark", "accent")):
            outfit_signatures.add(tuple(tuple(round(float(v), 4) for v in mats[n].diffuse_color[:3]) for n in ("cloth", "cloth_dark", "accent")))
        glb = f.with_suffix(".glb")
        if not glb.exists() or glb.stat().st_size < 10000:
            errors.append("Missing or undersized GLB")
        else:
            try:
                doc = read_glb_json(glb)
                if not doc.get("meshes") or not doc.get("skins") or not doc.get("materials"):
                    errors.append("GLB missing meshes, skin or materials")
                nodes = {n.get("name") for n in doc.get("nodes", [])}
                if not required.issubset(nodes):
                    errors.append("GLB is missing required joint nodes")
                exported = {m.get("name"): m for m in doc.get("materials", [])}
                for name, expected in SKIN_EXPECTED.items():
                    mat = exported.get(name)
                    factor = mat.get("pbrMetallicRoughness", {}).get("baseColorFactor") if mat else None
                    if factor is None or not near(factor, expected):
                        errors.append("GLB cyan material mismatch: " + name)
            except Exception as exc:
                errors.append("GLB inspection failed: " + str(exc))
        results.append({"role": f.stem, "pass": not errors, "errors": errors, "joint_tests": tests})
        print("JOINT_QC", f.stem, "PASS" if not errors else "FAIL", flush=True)
    if len(outfit_signatures) != 70:
        for result in results:
            if result["pass"]:
                result["errors"].append("Outfit palette is not unique across all 70 characters")
                result["pass"] = False
    report = {"count": len(results), "passed": sum(r["pass"] for r in results),
        "unique_outfit_palettes": len(outfit_signatures), "results": results,
        "scope": "70-character structural, hand/finger vertex-group, joint rotation, cyan material, unique clothing palette and GLB skin/mesh checks; final visual review remains required"}
    (root.parent / "joint_qc.json").write_text(json.dumps(report, indent=2))
    if report["passed"] != report["count"]:
        raise RuntimeError("Character QC failed: %d/%d passed" % (report["passed"], report["count"]))
    print("JOINT_QC_PASS", report["passed"], "UNIQUE_OUTFITS", report["unique_outfit_palettes"], flush=True)

if __name__ == "__main__":
    main()
