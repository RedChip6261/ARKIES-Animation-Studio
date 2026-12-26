import bpy as b, math,json,shutil
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parent;s=b.context.scene; O=b.data.objects;a=O['Lakshmi armature'];p=a.pose.bones['l-forearm']
keys=[(1,0,(.03,-.18,.03)),(5,.08,(.03,-.18,.03)),(9,.16,(.03,-.18,.03)),(13,.35,(.03,-.18,.03)),(17,.62,(.03,-.18,.03)),(21,.88,(.03,-.18,.03)),(25,1,(.03,-.18,.03)),(33,1,(.03,-.18,.03)),(43,1,(.03,-.18,.03)),(57,1,(-.02,-.18,.04)),(73,1,(-.075,-.18,.063)),(89,0,(-.1,-.18,.07))]
states={}
for f,w,v in keys:
 s.frame_set(f);b.context.view_layer.update();old=p.matrix.copy()
 if w:
  q=(p.tail-p.head).rotation_difference(Vector(v));rot=old.to_quaternion();m=rot.slerp(q@rot,w).to_matrix().to_4x4();m.translation=old.translation;p.matrix=m;b.context.view_layer.update()
 states[f]=p.matrix_basis.copy().decompose();print('bridge sample',f,flush=True)
curves={(c.data_path,c.array_index):c for c in a.animation_data.action.fcurves};base='pose.bones["l-forearm"].'
prev=None
for f,st in states.items():
 if prev and st[1].dot(prev)<0:st[1].negate()
 prev=st[1].copy()
for prop,n,j in [('location',3,0),('rotation_quaternion',4,1),('scale',3,2)]:
 for i in range(n):
  c=curves[(base+prop,i)]
  for key in list(c.keyframe_points):
   if 1<key.co.x<89:c.keyframe_points.remove(key,fast=True)
  for f,st in states.items():
   hits=[k for k in c.keyframe_points if abs(k.co.x-f)<1e-5]
   if hits:hits[0].co.y=st[j][i]
   else:c.keyframe_points.insert(f,st[j][i],options={'FAST'})
  c.update()
s.frame_set(1);b.context.view_layer.update();b.ops.wm.save_as_mainfile(filepath=str(ROOT/'E002_S3_Opening_Bridge_V3_Candidate.blend'))
def tree(o):
 d=b.context.evaluated_depsgraph_get();ob=o.evaluated_get(d);me=ob.to_mesh();me.calc_loop_triangles();g=BVHTree.FromPolygons([ob.matrix_world@v.co for v in me.vertices],[tuple(t.vertices) for t in me.loop_triangles],all_triangles=True);ob.to_mesh_clear();return g
names=['Lakshmi connected fitted blouse','Lakshmi continuous woven saree ribbon','E002 / 008 • animated geometry','Buttermilk cup','S3 brass milk vessel','S3 fitted trembling brass lid','S3 lid turned lifting knob']
report={'source':'E002_S3_Opening_Bridge_V3_Candidate.blend','samples':[],'approved':False,'scope':'bridge only, sampled geometry not motion certification'}
for f in [1,5,9,13,17,21,25,29,33,37,41,43,45,53,61,69,77,89,105,153,205]:
 s.frame_set(f);b.context.view_layer.update();st=tree(O['Lakshmi master collision reference • full unmasked skin'])
 counts=[len(st.overlap(tree(O[n]))) for n in names]
 d={'frame':f,'overlaps':dict(zip(names,counts))};report['samples'].append(d);print(d,flush=True)
 (ROOT/'opening_bridge_QA.json').write_text(json.dumps(report,indent=2))
