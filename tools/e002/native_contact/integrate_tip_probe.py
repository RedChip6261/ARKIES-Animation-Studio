import bpy,numpy as np,json,sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
s=bpy.context.scene;s.frame_set(64);bpy.context.view_layer.update();body=next(o for o in s.objects if o.name.startswith('Lakshmi unique'));hero=next(o for o in s.objects if o.name.endswith('animated geometry'))
def mesh(o):
 dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles();vv=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',vv);mat=np.array(e.matrix_world,dtype=np.float64);v=vv.reshape(-1,3)@mat[:3,:3].T+mat[:3,3];fs=np.empty(len(m.loop_triangles)*3,dtype=np.int32);m.loop_triangles.foreach_get('vertices',fs);f=fs.reshape(-1,3);e.to_mesh_clear();return v,f
v,f=mesh(body);kv,kf=mesh(hero);p=json.load(open('cache/props.json'))[0]['knot'];k=np.array([p[0]*.003,-p[2]*.003,p[1]*.003]);rgb=np.fromfile('cache/tint.f32','<f4').reshape(-1,3)[:len(kv)];dark=(np.max(rgb,axis=1)<.017)&(np.linalg.norm(kv-k,axis=1)<.046);tf=kf[np.all(dark[kf],axis=1)];ind,inv=np.unique(tf,return_inverse=True);tb=BVHTree.FromPolygons(kv[ind].tolist(),inv.reshape(-1,3).tolist(),all_triangles=True);names={g.index:g.name for g in body.vertex_groups}
res={}
for sd in 'lr':
 for i in range(1,6):
  n=f'{sd}-finger-{i}-3';ids=[q.index for q in body.data.vertices if any(names[g.group].startswith(n) and g.weight>.60 for g in q.groups)];res[n]={'ids':ids,'vertices':v[ids].tolist(),'nearest_yarn_m':min(tb.find_nearest(q.tolist())[3]for q in v[ids])}
out=sys.argv[sys.argv.index('--')+1];Path(out).write_text(json.dumps(res));print('TIP',[(x,r['nearest_yarn_m']) for x,r in res.items()],flush=True)
