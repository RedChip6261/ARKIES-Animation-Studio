import bpy,numpy as np,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
P=Path(__file__).resolve().parent;s=bpy.context.scene;pa=bpy.data.objects['Lakshmi continuous woven saree ribbon'];sh=bpy.data.objects['Lakshmi connected fitted blouse'];pm=pa.modifiers['Native local pallu bend regularization before thickness'];sm=sh.modifiers['Native local blouse bend regularization before thickness'];r=[]
def mesh(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);m=ev.to_mesh();m.calc_loop_triangles();v=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',v.ravel());f=np.empty((len(m.loop_triangles),3),np.int32);m.loop_triangles.foreach_get('vertices',f.ravel());mw=np.array(ev.matrix_world,dtype=float);v=v@mw[:3,:3].T+mw[:3,3];ev.to_mesh_clear();return v,f
def test(v,idx,pv,pf):
 B=BVHTree.FromPolygons(pv.tolist(),pf.tolist(),all_triangles=True);cam=s.camera;pos=cam.matrix_world.translation;clear=[];bad=0
 for i in idx:
  x=Vector(v[i]);p=world_to_camera_view(s,cam,x)
  if not(0<=p.x<=1 and 0<=p.y<=1 and p.z>0):continue
  d=x-pos;L=d.length;loc,n,j,t=B.ray_cast(pos,d.normalized(),L-.0001)
  if loc is None:bad+=1
  else:clear.append(L-t)
 return {'not_occluded':bad,'occluded':len(clear),'min_depth_margin_mm':1000*min(clear) if clear else 0.}
for f in range(88,106):
 s.frame_set(f);pm.show_viewport=False;sm.show_viewport=False;bpy.context.view_layer.update();sv0,sf0=mesh(sh);pv0,pf0=mesh(pa);pm.show_viewport=True;sm.show_viewport=True;bpy.context.view_layer.update();sv1,sf1=mesh(sh);pv1,pf1=mesh(pa);ids=np.flatnonzero(np.linalg.norm(sv0-sv1,axis=1)>1e-6);a=test(sv0,ids,pv0,pf0);b=test(sv1,ids,pv1,pf1);q={'frame':f,'before':a,'after':b};print('OCCLUSION',q,flush=True);r.append(q)
(P/'tail_occlusion_proof.json').write_text(json.dumps(r,indent=2))
