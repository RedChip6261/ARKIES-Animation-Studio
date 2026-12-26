import bpy,numpy as np,json
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
P=Path(__file__).resolve().parent;s=bpy.context.scene;objs=[bpy.data.objects['Lakshmi continuous woven saree ribbon'],bpy.data.objects['Lakshmi connected fitted blouse']];mods=[objs[0].modifiers['Native local pallu bend regularization before thickness'],objs[1].modifiers['Native local blouse bend regularization before thickness']];r=[]
def coords(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);m=ev.to_mesh();v=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',v.ravel());mw=np.array(ev.matrix_world,dtype=float);v=v@mw[:3,:3].T+mw[:3,3];ev.to_mesh_clear();return v
for f in range(88,106):
 s.frame_set(f);bpy.context.view_layer.update();row={'frame':f};cam=s.camera
 for o,m in zip(objs,mods):
  m.show_viewport=False;bpy.context.view_layer.update();before=coords(o);m.show_viewport=True;bpy.context.view_layer.update();after=coords(o);diff=np.linalg.norm(before-after,axis=1);ids=np.flatnonzero(diff>1e-6);proj=np.array([list(world_to_camera_view(s,cam,Vector(x)))for x in np.vstack((before[ids],after[ids]))]);visible=((proj[:,0]>=0)&(proj[:,0]<=1)&(proj[:,1]>=0)&(proj[:,1]<=1)&(proj[:,2]>0));row[o.name]={'changed':len(ids),'projected_visible_endpoints':int(visible.sum()),'min_xy':proj[:,:2].min(0).tolist(),'max_xy':proj[:,:2].max(0).tolist(),'min_frame_margin':float(max(0.,-proj[:,1].max()))}
 print('TAIL',row,flush=True);r.append(row)
(P/'tail_reuse_projection.json').write_text(json.dumps(r,indent=2));
