import bpy, numpy as np, sys, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,'/workspace/scratch/06e52428a14f/anatomy2/motion')
from native_krishna import get_components
s=bpy.context.scene;h=bpy.data.objects['E002 / 008 • animated geometry'];co=get_components(h,'01 krishna / costume')
for f in (1,19,24,36):
 s.frame_set(f);ev=h.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();m.calc_loop_triangles();v=np.array([ev.matrix_world@x.co for x in m.vertices]);p=np.array([x.vertices[:]for x in m.loop_triangles],dtype=np.int32);ev.to_mesh_clear()
 def prep(c):
  t=p[np.all(np.isin(p,c),axis=1)];return BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True),t
 n,nt=prep(co[7]);a,at=prep(co[15])
 def summary(pairs,ta,tb,ca,cb):
  if not pairs:return {}
  ia=np.array([i for i,j in pairs]);ib=np.array([j for i,j in pairs]); pa=ta[ia];pb=tb[ib]
  ra=((pa-ca[0])//48).reshape(-1);rb=((pb-cb[0])//48).reshape(-1)
  centers=(v[pa].mean(1)+v[pb].mean(1))/2
  return {'count':len(pairs),'row_hist_a':np.histogram(ra,bins=[0,10,20,30,40,50,60,70])[0].tolist(),'row_hist_b':np.histogram(rb,bins=[0,10,20,30,40,50,60,70])[0].tolist(),'contact_bounds':[centers.min(0).round(3).tolist(),centers.max(0).round(3).tolist()]}
 nn=[(i,j)for i,j in n.overlap(n)if i<j and not(set(nt[i])&set(nt[j]))];aa=[(i,j)for i,j in a.overlap(a)if i<j and not(set(at[i])&set(at[j]))]
 print(f,'self near',json.dumps(summary(nn,nt,nt,co[7],co[7])),'self far',json.dumps(summary(aa,at,at,co[15],co[15])),'cross',json.dumps(summary(n.overlap(a),nt,at,co[7],co[15])),flush=True)
