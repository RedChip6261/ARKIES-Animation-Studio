"""S2 handoff: preserve exact integer playback through f89 and lock held cup/actors through f137. No sip."""
import bpy, numpy as np, json, hashlib, math
from pathlib import Path
P=Path(__file__).resolve().parent;s=bpy.context.scene
def snap(f):
 s.frame_set(f);deps=bpy.context.evaluated_depsgraph_get();deps.update()
 d={}
 for o in s.objects:
  e=o.evaluated_get(deps)
  if o.name.startswith(('Buttermilk cup','Buttermilk inside cup','Krishna actual','Lakshmi armature')):
   d[o.name]=np.array(e.matrix_world).tolist()
   if e.type=='ARMATURE':
    for b in e.pose.bones:
     d[o.name+':'+b.name]=np.array(e.matrix_world@b.matrix).tolist()
   elif e.type=='MESH':
    d[o.name+':mesh']=[list(e.matrix_world@v.co)for v in e.data.vertices]
 return d
def delta(a,b):return max(float(np.max(np.abs(np.asarray(a[k])-np.asarray(b[k]))))for k in a)
original={str(f):snap(f)for f in (18,35,52,70,89)}
owners=[];seen=set()
for o in list(s.objects):
 for dat in [o,getattr(o,'data',None),getattr(getattr(o,'data',None),'shape_keys',None)]:
  if dat is not None and hasattr(dat,'as_pointer') and dat.as_pointer()not in seen:
   seen.add(dat.as_pointer());owners.append(dat)
maxerr=0;channels=0
for o in owners:
 if not o.animation_data or not o.animation_data.action:continue
 orig=o.animation_data.action;orig.use_fake_user=True;a=orig.copy();o.animation_data.action=a;a.name='S2 locked no-sip hold | '+o.name
 for fc,old in zip(a.fcurves,orig.fcurves):
  # Dense native integer samples ensure exact frame values independent of old interpolation.
  vals=[float(old.evaluate(i))for i in range(18,90)]
  fc.keyframe_points.clear()
  for f,v in zip(range(18,90),vals):
   pt=fc.keyframe_points.insert(f,v,options={'FAST'});pt.interpolation='LINEAR'
  pt=fc.keyframe_points.insert(137,vals[-1],options={'FAST'});pt.interpolation='LINEAR'
  fc.extrapolation='CONSTANT';fc.update()
  maxerr=max(maxerr,max(abs(fc.evaluate(f)-v)for f,v in zip(range(18,90),vals)));channels+=1
assert maxerr<2e-6,maxerr
s.frame_start=18;s.frame_end=137;s.render.fps=24;s.render.fps_base=1
# Compare actual evaluated geometry/bone matrices in original loaded scene, not stale appended scene.
s.frame_set(18);bpy.context.view_layer.update()
new={str(f):snap(f)for f in (18,35,52,70,89,90,113,137)}
errs={f:delta(original[f],new[f])for f in original}
hold={f:delta(new['89'],new[f])for f in ('90','113','137')}
print('actual sample matrix/mesh deltas',errs,'hold',hold,flush=True)
assert max(errs.values())<3e-6 and max(hold.values())<3e-6,(errs,hold)
cup=new['89']['Buttermilk cup'];assert abs(cup[2][3]-.84)<1e-6
hero=next(k for k in new['89']if k.startswith('Krishna actual')and k.endswith(':FarHand'))
milk=new['89']['Buttermilk inside cup:mesh']
spread=max(v[2]for v in milk)-min(v[2]for v in milk)
print('milk spread',spread,'cup',cup,'far hand',new['89'][hero],flush=True)
assert spread<1e-6
s.frame_set(18);bpy.context.view_layer.update()
out=P/'E002_S2_NoSip_Exact_Hold_18_137.blend'
s['scope']='Exact 72 original handoff native frames preserved; f90–137 final source pose retained without sip. Not a cinematic approval. No dialogue added.'
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
report={'source':'E002_Cup_Handoff_NoSip_Directed_V2_Candidate.blend','source_sha256':hashlib.sha256((P/'E002_Cup_Handoff_NoSip_Directed_V2_Candidate.blend').read_bytes()).hexdigest(),'source_int_fcurve_channels':channels,'source_all72_max_int_fcurve_delta':maxerr,'sampled_actual_source_matrix_mesh_max_delta':errs,'actual_held_actor_cup_milk_mesh_matrix_max_delta':hold,'cup_final_world_matrix':cup,'hero_far_hand_final_world_matrix':new['89'][hero],'milk_world_z_spread_m':spread,'frame_range':[18,137],'render_scope':'Native low-res stills only; not approved'}
(P/'scene2_exact_hold_QA.json').write_text(json.dumps(report,indent=2))
print('SAVED_EXACT_HOLD',flush=True)
