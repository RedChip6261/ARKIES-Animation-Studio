"""Local yarn diameter cleanup; native tension centerlines and clip unchanged."""
import bpy,math,json,numpy as np
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;hero=next(o for o in s.objects if o.name.endswith('animated geometry'));keys=hero.data.shape_keys.key_blocks;assert len(hero.data.vertices)==46469
# Original material/loops preserved. Refine only existing knot and free yarn
# end radii about each exact centerline. Every shape key center stays exact.
profiles=[('knot',list(range(26935,27117)),14,[1,.87,.77,.73,.73,.77,.8,.8,.78,.76,.8,.93,1]),('rest tail',list(range(27117,27173)),8,[.72,.65,.65,.67,.7,.82,1]),('pinched tail',list(range(27173,27229)),8,[.78,.73,.72,.74,.84,1,1])];receipt=[]
for name,ids,n,factors in profiles:
 rings=np.array(ids).reshape(-1,n);r0=[];r1=[];max_delta=0.;center_delta=0.
 for key in keys:
  for j,ii in enumerate(rings):
   p=np.array([key.data[int(i)].co[:]for i in ii]);mid=p.mean(0);out=mid+(p-mid)*factors[j];
   for i,q in zip(ii,out):key.data[int(i)].co=Vector(q)
   max_delta=max(max_delta,float(np.linalg.norm(p-out,axis=1).max()));center_delta=max(center_delta,float(np.linalg.norm(out.mean(0)-mid)))
   if key.name=='Basis':r0.append(float(np.linalg.norm(p-mid,axis=1).max()*1000));r1.append(float(np.linalg.norm(out-mid,axis=1).max()*1000))
 receipt.append({'component':name,'factors':factors,'before_radius_mm':r0,'after_radius_mm':r1,'max_change_m':max_delta,'max_centerline_delta_m':center_delta})
hero.data.update();s.frame_set(82);bpy.context.view_layer.update();Path.cwd().joinpath('wrist_recovery/yarn_refinement_receipt.json').write_text(json.dumps(receipt,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'wrist_recovery/E002_V11_Krishna_Wrist_Yarn_Candidate.blend'));print('YARN_REFINEMENT',receipt,flush=True)
