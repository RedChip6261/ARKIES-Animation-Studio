"""Audit the actual connected continuous drape patch separately from sewn
edge-cord meshes. The first 96×18 vertices are the authored cloth grid from
organic_cast.body_garments. Real loop triangles, non-adjacent pairs only.
Report all actual neutral and three authored motion endpoints; no arbitrary
cloth or inter-object simulation claim."""
import bpy,sys,json,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
root=Path(__file__).resolve().parents[1]
for role in sys.argv[sys.argv.index('--')+1:]:
 o=root/'output'/role
 bpy.ops.wm.open_mainfile(filepath=str(o/(role+'_studio_review.blend')),load_ui=False,use_scripts=False)
 arm=next(x for x in bpy.data.objects if x.type=='ARMATURE')
 drape=next(x for x in bpy.data.objects if x.name.startswith('Wardrobe • continuous shoulder and rear fabric') and x.type=='MESH')
 for ob in bpy.data.objects:
  if ob.type=='MESH' and ob.data.shape_keys:
   for k in ob.data.shape_keys.key_blocks:
    if k.name!='Basis':k.value=0
 def evaluate(label):
  bpy.context.view_layer.update();m=drape.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;m.calc_loop_triangles()
  q=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',q.ravel());q=q[:1728];f=[tuple(x.vertices)for x in m.loop_triangles if max(x.vertices)<1728]
  assert len(f)==3230 and len(q)==1728
  V=BVHTree.FromPolygons([Vector(v)for v in q],f,all_triangles=True,epsilon=0);sets=[set(x)for x in f]
  bad=[(i,j)for i,j in V.overlap(V)if i<j and not sets[i].intersection(sets[j])]
  centers=np.array([q[list(f[i])].mean(0)for i,j in bad])if bad else None
  r={'pose':label,'actual_surface_vertices':len(q),'actual_surface_triangles':len(f),'nonadjacent_self_triangle_pairs':len(bad),'bad_triangle_center_min':centers.min(0).tolist()if bad else None,'bad_triangle_center_max':centers.max(0).tolist()if bad else None};print(role,r,flush=True);return r
 if arm.animation_data:arm.animation_data.action=None
 for pb in arm.pose.bones:pb.rotation_mode='XYZ';pb.rotation_euler=(0,0,0)
 proof=[evaluate('neutral')]
 for x in json.load(open(o/'contact_action_readback.json')):
  arm.animation_data.action=bpy.data.actions[x['action']];bpy.context.scene.frame_set(1);proof.append(evaluate(x['action']))
 (o/'drape_surface_self_audit.json').write_text(json.dumps({'role':role,'results':proof,'scope':'actual core drape cloth surface self intersections, excludes separate attached edge cords and waist layers'},indent=2))
