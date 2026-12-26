"""Independent reopen, evaluate actual keyed source mesh and neck/cloth intersections on sampled source frames."""
import bpy,numpy as np,json,hashlib
from pathlib import Path
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;s=bpy.context.scene;e=bpy.data.objects['Lakshmi unique elderly female body'];r=bpy.data.objects['Lakshmi armature'];h=bpy.data.objects['E002 / 008 • animated geometry']
B=np.array([v.co[:]for v in e.data.shape_keys.key_blocks['Basis'].data]);b0=np.array(r.data.bones['neck'].head_local);b1=np.array(r.data.bones['neck'].tail_local);ax=(b1-b0)/np.linalg.norm(b1-b0);d=B-b0;a=d@ax;rad=np.linalg.norm(d-a[:,None]*ax,axis=1)
mask=(a>=-.015)&(a<=.081)&(rad<.060);edges=np.array([x.vertices[:]for x in e.data.edges]);ee=edges[mask[edges].all(1)];be=np.linalg.norm(B[ee[:,0]]-B[ee[:,1]],axis=1)
def mesh(o):
 ob=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ob.to_mesh();m.calc_loop_triangles();v=np.array([(ob.matrix_world@q.co)[:]for q in m.vertices]);t=np.array([q.vertices[:]for q in m.loop_triangles]);ob.to_mesh_clear();return v,t
def tree(v,t):return BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True,epsilon=0.)
clothes=[o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render and any(x in o.name.lower()for x in ('blouse','sari','saree','pallu','drape'))]
rows=[]
for f in [1,15,20,35,49,50,51,65,80,95,96,110,128,129,146,161,178,182,191,192,198,216]:
 s.frame_set(f);bpy.context.view_layer.update();v,t=mesh(e);gap=(r.pose.bones['head'].head-r.pose.bones['neck'].tail).length*1000
 region=np.where(mask[t].any(1))[0];ix=set(region.tolist());tr=tree(v,t)
 selfpairs=sum(1 for i,j in tr.overlap(tr) if i<j and (i in ix or j in ix) and not set(t[i])&set(t[j]))
 cloth={}
 for o in clothes:
  ov,ot=mesh(o);cloth[o.name]=len(tree(v,t[region]).overlap(tree(ov,ot)))
 st=np.linalg.norm(v[ee[:,0]]-v[ee[:,1]],axis=1)/np.maximum(be,1e-7)
 pair=(float(np.linalg.norm(v[513]-v[468]))*1000)
 # Mouth-pair distance is a geometry proxy, not verified phoneme accuracy.
 row={'frame':f,'joint_gap_mm':gap,'neck_edges':len(ee),'p95_strain':float(np.percentile(st,95)),'max_strain':float(st.max()),'neck_self_nonadjacent_triangle_crossings':selfpairs,'neck_cloth_triangle_crossings':cloth,'central_mouth_vertex_pair_distance_mm':pair,'elder_jaw':e.data.shape_keys.key_blocks['Measured jaw opening'].value,'new_differential':e.data.shape_keys.key_blocks['D01 anchored differential mouth opening'].value}
 rows.append(row);print(row,flush=True)
(P/'motion_sample_geometric_audit.json').write_text(json.dumps(rows,indent=2))
