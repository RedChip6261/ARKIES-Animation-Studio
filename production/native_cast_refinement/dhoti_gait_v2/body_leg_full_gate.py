import bpy,numpy as np,sys,json,pathlib
from mathutils.bvhtree import BVHTree
s=bpy.context.scene;arm=next(o for o in s.objects if o.type=='ARMATURE');body=next(o for o in s.objects if o.type=='MESH'and('connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower())))
g={x.index:x.name.lower()for x in body.vertex_groups};M={h:np.array([sum(w.weight for w in v.groups if g.get(w.group,'').startswith(h+'-')and any(k in g.get(w.group,'')for k in ('thigh','shin','foot','toe')))>0.55 for v in body.data.vertices])for h in ('l','r')}
rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();e=body.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();V=np.array([e.matrix_world@v.co for v in m.vertices]);F=[tuple(x.vertices)for x in m.polygons];l=BVHTree.FromPolygons(V.tolist(),[x for x in F if all(M['l'][j]for j in x)]);r=BVHTree.FromPolygons(V.tolist(),[x for x in F if all(M['r'][j]for j in x)]);count=len(l.overlap(r));rows.append({'frame':f,'left_right_leg_skin_intersections':count});print(f,count,flush=True);e.to_mesh_clear()

pathlib.Path(sys.argv[sys.argv.index('--')+1]).write_text(json.dumps({'frames':rows,'scope':'actual evaluated left/right leg skin surfaces only'},indent=2))
