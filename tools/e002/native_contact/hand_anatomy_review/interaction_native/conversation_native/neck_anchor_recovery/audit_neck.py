import bpy,numpy as np,json,hashlib,sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent
source=P.parent/'E002_D01_D02_Native_Conversation_Review.blend'
candidate=P/'Connected_Head_Static_Benchmark.blend'
rows={}
def sha(b):return hashlib.sha256(np.asarray(b,dtype='<f4').tobytes()).hexdigest()
def mesh(o):
 ob=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ob.to_mesh();m.calc_loop_triangles();v=np.array([(ob.matrix_world@q.co)[:]for q in m.vertices]);t=np.array([q.vertices[:]for q in m.loop_triangles]);ob.to_mesh_clear();return v,t
def bvh(v,t):return BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True,epsilon=0.)
def report(label):
 s=bpy.context.scene;s.frame_set(50);bpy.context.view_layer.update()
 e=bpy.data.objects['Lakshmi unique elderly female body'];r=bpy.data.objects['Lakshmi armature'];h=bpy.data.objects['E002 / 008 • animated geometry']
 v,t=mesh(e);base=np.array([q.co[:]for q in e.data.shape_keys.key_blocks['Basis'].data])
 b0=np.array(r.data.bones['neck'].head_local);b1=np.array(r.data.bones['neck'].tail_local);ax=(b1-b0)/np.linalg.norm(b1-b0);d=base-b0;a=d@ax;rad=np.linalg.norm(d-a[:,None]*ax,axis=1)
 # Narrow neck band: rest neck-axis length, lateral distance, no facial/mouth triangles.
 n=(a>=-.015)&(a<=.081)&(rad<.060)
 region=np.where(n[t].any(1))[0];tree=bvh(v,t)
 ix=set(map(int,region));touch=[]
 for i,j in tree.overlap(tree):
  if i>=j or (i not in ix and j not in ix) or set(t[i])&set(t[j]):continue
  touch.append((i,j))
 overlays=[]
 for o in bpy.data.objects:
  if o.type!='MESH' or o.hide_render or o==e or not any(x in o.name.lower()for x in ('blouse','sari','saree','pallu','drape')):continue
  ov,ot=mesh(o);pairs=bvh(v,t[region]).overlap(bvh(ov,ot))
  overlays.append({'name':o.name,'triangle_intersections':len(pairs)})
 # Transform/joint fixed: exact original mesh/shape-key checks.
 rows[label]={'body_base_sha':sha(base),'elder_keys':{k.name:sha([q.co[:]for q in k.data])for k in e.data.shape_keys.key_blocks},'hero_keys':{k.name:sha([q.co[:]for q in k.data])for k in h.data.shape_keys.key_blocks},'joint_gap_mm':1000*(r.pose.bones['head'].head-r.pose.bones['neck'].tail).length,'neck_triangles':len(region),'self_nonadjacent_triangle_crossings':len(touch),'self_triangle_pairs':touch[:100],'cloth_triangle_overlaps':overlays,'head_location':list(r.pose.bones['head'].location)}
 print(label,rows[label]['joint_gap_mm'],len(touch),overlays,flush=True)
for label,p in [('source',source),('anchored',candidate)]:
 bpy.ops.wm.open_mainfile(filepath=str(p));report(label)
assert rows['source']['body_base_sha']==rows['anchored']['body_base_sha']
assert all(rows['anchored']['elder_keys'][k]==v for k,v in rows['source']['elder_keys'].items())
assert rows['source']['hero_keys']==rows['anchored']['hero_keys']
(P/'neck_anchor_independent_audit.json').write_text(json.dumps(rows,indent=2))
