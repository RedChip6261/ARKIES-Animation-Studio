import bpy,json,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;s=bpy.context.scene;cloth=bpy.data.objects['Lakshmi continuous woven saree ribbon']
center=np.array([-.026,-.161,.918])
def count(v,f):
 f=f[np.linalg.norm(v[f].mean(1)-center,axis=1)<.085];ids,iv=np.unique(f,return_inverse=True);b=BVHTree.FromPolygons(v[ids].tolist(),iv.reshape(-1,3).tolist(),all_triangles=True);pairs=np.array(b.overlap(b),dtype=np.int32).reshape(-1,2);pairs=pairs[pairs[:,0]<pairs[:,1]]
 return int(np.sum(~np.any(f[pairs[:,0]][:,:,None]==f[pairs[:,1]][:,None,:],axis=(1,2))))
rows=[]
for frame in range(10,106):
 s.frame_set(frame);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();ev=cloth.evaluated_get(dg);m=ev.to_mesh();m.calc_loop_triangles();v=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',v.ravel());mat=np.array(ev.matrix_world,dtype=float);v=v@mat[:3,:3].T+mat[:3,3];f=np.empty((len(m.loop_triangles),3),np.int32);m.loop_triangles.foreach_get('vertices',f.ravel());ev.to_mesh_clear()
 rows.append({'frame':frame,'new_roi_self_baseline':count(v,f)})
 if frame%8==0:print('BASE_ROI',frame,rows[-1],flush=True)
(P/'body_roi_baseline.json').write_text(json.dumps(rows,indent=2))
