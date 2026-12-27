"""Supplemental actual inter-garment triangle overlap audit.
Unlike body/skin QA, surface pairs at seams or fitted layered trims may be
intentional. All counts and locations are retained; no automatic exemption
or universal collision-safe claim based on this report."""
import bpy,sys,json,itertools,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
roles=sys.argv[sys.argv.index('--')+1:]
root=Path(__file__).resolve().parents[1]
allrows=[]
for role in roles:
 o=root/'output'/role
 bpy.ops.wm.open_mainfile(filepath=str(o/(role+'_studio_review.blend')),load_ui=False,use_scripts=False)
 arm=next(x for x in bpy.data.objects if x.type=='ARMATURE')
 if arm.animation_data:arm.animation_data.action=None
 for pb in arm.pose.bones:pb.rotation_mode='XYZ';pb.rotation_euler=(0,0,0)
 for ob in bpy.data.objects:
  if ob.type=='MESH' and ob.data.shape_keys:
   for k in ob.data.shape_keys.key_blocks:
    if k.name!='Basis':k.value=0
 bpy.context.view_layer.update()
 def get(o):
  m=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;m.calc_loop_triangles()
  p=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',p.reshape(-1))
  f=np.array([t.vertices[:] for t in m.loop_triangles],np.int32)
  return p,f,BVHTree.FromPolygons([Vector(v)for v in p],f.tolist(),all_triangles=True,epsilon=0)
 prefixes=('Wardrobe • physically separated leg fabric','Wardrobe • smoothly tailored collar and sleeves','Wardrobe • flared continuous woven tunic','Wardrobe • continuous shoulder and rear fabric')
 meshes=[(ob.name,*get(ob))for ob in bpy.data.objects if ob.type=='MESH' and ob.name.startswith(prefixes)]
 contacts=[]
 for (an,ap,af,A),(bn,bp,bf,B) in itertools.combinations(meshes,2):
  pairs=A.overlap(B)
  if pairs:
   ai=np.array(pairs)[:,0]
   centers=ap[af[ai]].mean(axis=1)
   low=centers.min(0).tolist();high=centers.max(0).tolist()
  else: low=high=None
  contacts.append(dict(garment_a=an,garment_b=bn,pairs=len(pairs),a_face_center_bbox_min_m=low,a_face_center_bbox_max_m=high))
 result={'role':role,'scope':'neutral Blender actual loop-triangle intersections between separate principal garment layers, unclassified intentional seams vs unwanted penetration','pairs':contacts,'overlap_pair_total':sum(r['pairs']for r in contacts)}
 (o/'layer_interface_audit.json').write_text(json.dumps(result,indent=2))
 allrows.append(result);print(role,result['overlap_pair_total'],[(x['garment_a'].split('• ')[-1],x['garment_b'].split('• ')[-1],x['pairs'])for x in contacts if x['pairs']],flush=True)
(root/'work'/'layer_interface_audit.json').write_text(json.dumps(allrows,indent=2))
