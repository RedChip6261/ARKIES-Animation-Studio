"""Open each blend and measure pose variation in metres. Run in Blender."""
import bpy,sys,json,hashlib,math
from pathlib import Path
root=Path(__file__).resolve().parents[1]
design=json.load(open(root/'src/designs.json'))['roles']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out={}
for path in sorted((root/'models').glob('*.blend')):
 r=path.stem;info=json.load(open(root/'qa'/(r+'.json')))
 ref=root/'reference/sheets'/Path(design[r]['reference_path']).name
 assert sha(path)==info['native_sha256'] and sha(ref)==info['reference_sha256'],r
 assert abs(info['height']*100-design[r]['target_height_cm'])<.001
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
 sc=bpy.context.scene
 a=next(o for o in sc.objects if o.type=='ARMATURE')
 assert len(a.pose.bones)==info['bones']
 assert sc.render.fps==24 and sc.render.fps_base==1
 samples=[12,22,32,42,52,62,71];curves=[]
 for k in samples:
  sc.frame_set(k)
  curves.append([a.matrix_world@b.tail for b in a.pose.bones])
 distances=[max((t-s).length for s,t in zip(curves[0],v)) for v in curves]
 assert all(math.isfinite(z) for z in distances)
 record=dict(bones=len(a.pose.bones),frames=[sc.frame_start,sc.frame_end],fps=sc.render.fps,sampled_native_frames=samples,largest_bone_tip_displacement_from_review_start_mm=[round(z*1000,2) for z in distances],neutral_height_cm=round(info['height']*100,4),mesh_objects=len(info['objects']),shape_keys=sorted(set(k.name for o in sc.objects if o.type=='MESH' and o.data.shape_keys for k in o.data.shape_keys.key_blocks if k.name!='Basis')))
 out[r]=record
 print('MOTION',r,round(max(distances)*1000,1),len(record['shape_keys']),flush=True)
(root/'qa/rig_audit.json').write_text(json.dumps(out,indent=2))
