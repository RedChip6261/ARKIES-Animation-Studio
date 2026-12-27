import os
import bpy,numpy as np,json,time
from pathlib import Path
from mathutils.bvhtree import BVHTree
P=Path(os.environ['ARKIES_AMMAMMA_STUDIO']).resolve()
m=json.load(open(P/'work/parts.json'))['sections'];T=np.load('quad_trial/render_packet.npz')['tri'];sc=bpy.context.scene
def tri(i):
 name,a,n,*_=m[i];return (T[((T[:,:3]>=a)&(T[:,:3]<a+n)).all(1),:3]-a).tolist()
ids=[0,1,2,4];ts={i:tri(i)for i in ids};pairs=[(2,4),(2,0),(2,1),(4,0),(4,1)]
def tree(i,g):
 o=bpy.data.objects[m[i][0]].evaluated_get(g);p=np.empty((len(o.data.vertices),3),'f');o.data.vertices.foreach_get('co',p.ravel());return BVHTree.FromPolygons(p.tolist(),ts[i],all_triangles=True)
out=[];tm=time.time()
for f in range(1,349):
 sc.frame_set(f);g=bpy.context.evaluated_depsgraph_get();trees={i:tree(i,g)for i in ids}
 v=[len(trees[a].overlap(trees[b]))for a,b in pairs];out.append([f,*v])
 if any(v) or f%50==0:print(f,v,'elapsed',round(time.time()-tm,1),flush=True)
Path('contact_recovery/full_cross_348.json').write_text(json.dumps({'pairs':[[m[a][0],m[b][0]]for a,b in pairs],'rows':out,'max_pairs':np.max(np.array(out)[:,1:],axis=0).tolist(),'frames_clear':int(np.sum(np.all(np.array(out)[:,1:]==0,axis=1)))},indent=2))
print('complete',time.time()-tm,flush=True)
