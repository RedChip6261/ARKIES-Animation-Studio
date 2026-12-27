import bpy,numpy as np,json
from mathutils.bvhtree import BVHTree
from pathlib import Path
sc=bpy.context.scene;names=['01 • Body and hands','02 • Choli','031 • Pallu','032 • Wrapped pleats']
o=bpy.data.objects[names[0]];w=np.load('hand_refinement_native.npz')['weights'];rnames=[g.name for g in o.vertex_groups]
def geom(name,g):
 e=bpy.data.objects[name].evaluated_get(g);m=e.data;p=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',p.ravel());m.calc_loop_triangles();t=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',t.ravel());return p,t
def tree(p,t):return BVHTree.FromPolygons(p.tolist(),t.tolist(),all_triangles=True)
def selfc(p,t):
 A=tree(p,t);return sum(x<y and not(t[x,None,:]==t[y,:,None]).any()for x,y in A.overlap(A))
pairs=[(2,3),(2,0),(2,1),(3,0),(3,1)];rows=[]
for f in [2,51,85,136,166,228,275,282,292,297,301,307,309,348]:
 sc.frame_set(f);g=bpy.context.evaluated_depsgraph_get();data=[geom(n,g)for n in names];ts=[tree(*x)for x in data];v=[len(ts[a].overlap(ts[b]))for a,b in pairs];p,t=data[0];hands={}
 for side in 'lr':
  cols=[i for i,n in enumerate(rnames)if n.startswith((side+'-hand',side+'-finger')) and i<w.shape[1]];sel=w[:,cols].sum(1)>.32;tt=t[sel[t].all(1)];hands[side]=selfc(p,tt)
 row={'frame':f,'cross':v,'hands_self':hands};rows.append(row);print(row,flush=True)
Path('native_refined_qa.json').write_text(json.dumps({'rows':rows,'pairs':pairs},indent=2))
