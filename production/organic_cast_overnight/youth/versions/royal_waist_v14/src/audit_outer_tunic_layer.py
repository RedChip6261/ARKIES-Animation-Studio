"""Exact separate outer coat and underlying leg garment intersection QA.
Pixel raycast identified a visible traveller dark slit as true leg fabric
piercing the outer coat. Measure actual neutral and corrected endpoint
surface triangles, without treating an intended inner waist tuck as proof
of universal cloth clearance."""
import bpy,numpy as np,json,sys,os
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parents[1];source=Path(os.environ.get('CAST_NATIVE_ROOT',str(root/'output')))
for role in sys.argv[sys.argv.index('--')+1:]:
 o=source/role;p=o/(role+'_studio_review.blend')
 if not p.exists() and os.environ.get('CAST_ALLOW_CANDIDATE')=='1':p=o/(role+'_candidate.blend')
 bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
 arm=next(x for x in bpy.data.objects if x.type=='ARMATURE')
 def mesh(ob):
  m=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;m.calc_loop_triangles();q=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',q.ravel());f=np.array([x.vertices[:]for x in m.loop_triangles],np.int32)
  return q,f,BVHTree.FromPolygons([Vector(v)for v in q],f.tolist(),all_triangles=True,epsilon=0)
 tunic=next(x for x in bpy.data.objects if x.type=='MESH' and x.name.startswith('Wardrobe • flared continuous woven tunic'))
 leg=next(x for x in bpy.data.objects if x.type=='MESH' and x.name.startswith('Wardrobe • physically separated leg fabric'))
 def check(label):
  bpy.context.view_layer.update();q,f,T=mesh(tunic);_,_,L=mesh(leg);pairs=T.overlap(L)
  c=q[f[np.array(pairs)[:,0]]].mean(1) if pairs else None
  r={'pose':label,'actual_tunic_leg_triangle_pairs':len(pairs),'min_center_m':c.min(0).tolist()if pairs else None,'max_center_m':c.max(0).tolist()if pairs else None};print(role,r,flush=True);return r
 if arm.animation_data:arm.animation_data.action=None
 for pb in arm.pose.bones:pb.rotation_mode='XYZ';pb.rotation_euler=(0,0,0)
 for ob in bpy.data.objects:
  if ob.type=='MESH' and ob.data.shape_keys:
   for k in ob.data.shape_keys.key_blocks:
    if k.name!='Basis':k.value=0
 results=[check('neutral')]
 if p.name.endswith('_studio_review.blend'):
  for x in json.load(open(o/'contact_action_readback.json')):
   arm.animation_data.action=bpy.data.actions[x['action']];bpy.context.scene.frame_set(1);results.append(check(x['action']))
 (o/'outer_tunic_leg_audit.json').write_text(json.dumps({'role':role,'source_file':p.name,'results':results,'pass':all(x['actual_tunic_leg_triangle_pairs']==0 for x in results),'scope':'actual outer coat vs lower fabric, scoped states; not full cloth simulation.'},indent=2))
