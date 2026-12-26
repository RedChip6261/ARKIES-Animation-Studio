import bpy,json,numpy as np,time
from pathlib import Path
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;s=bpy.context.scene;cloth=bpy.data.objects['Lakshmi continuous woven saree ribbon'];proxy=bpy.data.objects['Lakshmi master collision reference • full unmasked skin']
def mesh(o,dg):
 ev=o.evaluated_get(dg);m=ev.to_mesh();m.calc_loop_triangles();v=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',v.ravel());mm=np.array(ev.matrix_world,dtype=float);v=v@mm[:3,:3].T+mm[:3,3];f=np.empty((len(m.loop_triangles),3),np.int32);m.loop_triangles.foreach_get('vertices',f.ravel());ev.to_mesh_clear();return v,f
def bvh(v,f):
 ids,iv=np.unique(f,return_inverse=True);return BVHTree.FromPolygons(v[ids].tolist(),iv.reshape(-1,3).tolist(),all_triangles=True)
def selfroi(v,f):
 f=f[np.linalg.norm(v[f].mean(1)-np.array([-.026,-.161,.918]),axis=1)<.085];b=bvh(v,f);a=np.array(b.overlap(b),dtype=np.int32).reshape(-1,2);a=a[a[:,0]<a[:,1]];return int(np.sum(~np.any(f[a[:,0]][:,:,None]==f[a[:,1]][:,None,:],axis=(1,2))))
rows=[]
for f in range(10,106):
 s.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();v,ff=mesh(cloth,dg);p,pf=mesh(proxy,dg);n=len(bvh(v,ff).overlap(bvh(p,pf)));q={'frame':f,'pallu_skin':n,'new_roi_self':selfroi(v,ff)};rows.append(q)
 if f%8==0 or n:print('PREFLIGHT',q,flush=True)
 if f%8==0 or n:(P/'body_coupled_preflight_partial.json').write_text(json.dumps(rows,indent=2))
(P/'body_coupled_preflight.json').write_text(json.dumps(rows,indent=2));print('TOTAL',len(rows),'skin red',sum(q['pallu_skin']>0 for q in rows),flush=True)
