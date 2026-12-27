"""Actual native belt-to-inner-garment surface QA: independently evaluate
the physical wrap belt versus shirt, lower cloth and outer tunic; no count
is silently exempted because of clothing-layer intent. The visible belt
surface must not clip other principal fabric. Intentional ties and attached
trim are separately not included as underlying garment layers."""
import bpy,numpy as np,json,sys,os
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parents[1]
for role in sys.argv[sys.argv.index('--')+1:]:
 o=root/'output'/role
 p=o/(role+'_studio_review.blend')
 if not p.exists() and os.environ.get('CAST_ALLOW_CANDIDATE')=='1':p=o/(role+'_candidate.blend')
 bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
 arm=next(x for x in bpy.data.objects if x.type=='ARMATURE')
 def mesh(ob):
  m=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;m.calc_loop_triangles();q=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',q.ravel());f=np.array([x.vertices[:]for x in m.loop_triangles],np.int32)
  return q,f,BVHTree.FromPolygons([Vector(v)for v in q],f.tolist(),all_triangles=True,epsilon=0)
 belt=next(x for x in bpy.data.objects if x.type=='MESH' and x.name.startswith('Wardrobe • fitted cloth belt'))
 principal=[x for x in bpy.data.objects if x.type=='MESH' and x.name.startswith(('Wardrobe • physically separated leg fabric','Wardrobe • smoothly tailored collar and sleeves','Wardrobe • flared continuous woven tunic'))]
 for ob in bpy.data.objects:
  if ob.type=='MESH' and ob.data.shape_keys:
   for k in ob.data.shape_keys.key_blocks:
    if k.name!='Basis':k.value=0
 def check(label):
  bpy.context.view_layer.update();q,f,B=mesh(belt);by={};bounds={}
  for ob in principal:
   _,_,T=mesh(ob);pairs=B.overlap(T);by[ob.name]=len(pairs)
   if pairs:
    c=q[f[np.array(pairs)[:,0]]].mean(1);bounds[ob.name]={'min_center_m':c.min(0).tolist(),'max_center_m':c.max(0).tolist()}
  report={'pose':label,'actual_belt_principal_triangle_pairs':sum(by.values()),'by_part':by,'contact_bounds':bounds}
  print(role,label,report['actual_belt_principal_triangle_pairs'],flush=True);return report
 if arm.animation_data:arm.animation_data.action=None
 for pb in arm.pose.bones:pb.rotation_mode='XYZ';pb.rotation_euler=(0,0,0)
 records=[check('neutral')]
 if p.name.endswith('_studio_review.blend'):
  for x in json.load(open(o/'contact_action_readback.json')):
   arm.animation_data.action=bpy.data.actions[x['action']];bpy.context.scene.frame_set(1);records.append(check(x['action']))
 (o/'belt_layer_audit.json').write_text(json.dumps({'role':role,'source_file':p.name,'results':records,'pass':all(x['actual_belt_principal_triangle_pairs']==0 for x in records),'scope':'actual outer belt versus three principal underlying clothing surfaces. Tied knots, decorative seams and all arbitrary motion not asserted.'},indent=2))
