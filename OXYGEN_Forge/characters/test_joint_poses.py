import bpy, json, pathlib, sys, math
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
root=pathlib.Path(args[args.index('--rigged')+1]).resolve()
files=sorted(root.glob('*.blend'))
if not files: raise RuntimeError('No blend files')
results=[]
for f in files:
    bpy.ops.wm.open_mainfile(filepath=str(f))
    arms=[o for o in bpy.data.objects if o.type=='ARMATURE']
    errors=[]; tests=[]
    if len(arms)!=1:
        errors.append('Expected one armature')
    else:
        arm=arms[0]
        for bone in arm.pose.bones:
            if not any(s in bone.name.lower() for s in ('wrist','thumb','index','middle','ring','little','elbow','forearm','shin','upper_arm','thigh','ankle','hand')):
                continue
            old=bone.rotation_quaternion.copy()
            bone.rotation_mode='QUATERNION'
            before=bone.matrix.copy()
            from mathutils import Quaternion
            bone.rotation_quaternion=Quaternion((1,0,0), math.radians(25))
            bpy.context.view_layer.update()
            delta=(bone.matrix.to_translation()-before.to_translation()).length
            rotation=before.to_quaternion().rotation_difference(bone.matrix.to_quaternion()).angle
            tests.append({'bone':bone.name,'rotation_radians':rotation})
            if not math.isfinite(rotation) or rotation<0.01: errors.append('No rotation: '+bone.name)
            bone.rotation_quaternion=old
            bpy.context.view_layer.update()
        if not tests: errors.append('No joint bones matched')
        bound=[o for o in bpy.data.objects if o.type=='MESH' and any(m.type=='ARMATURE' and m.object==arm for m in o.modifiers)]
        if not bound: errors.append('No bound meshes')
    glb=f.with_suffix('.glb')
    if not glb.exists() or glb.stat().st_size<20: errors.append('Missing or empty GLB')
    else:
        with glb.open('rb') as g:
            if g.read(4)!=b'glTF': errors.append('Invalid GLB header')
    results.append({'role':f.stem,'pass':not errors,'errors':errors,'joint_tests':tests})
report={'count':len(results),'passed':sum(r['pass'] for r in results),'results':results,'scope':'bone rotation and GLB header smoke test; not deformation or visual validation'}
(root.parent/'joint_qc.json').write_text(json.dumps(report,indent=2))
if report['passed']!=report['count']: raise RuntimeError('Joint smoke test failed')
