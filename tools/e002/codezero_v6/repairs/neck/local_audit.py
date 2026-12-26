import os
exec(open(os.path.join(os.path.dirname(__file__),'start.py')).read())
from mathutils.bvhtree import BVHTree
def bvh(o,mask=None):
 y=ev(o);p=vs(y);polys=[p.vertices[:] for p in y.data.polygons]
 if mask is not None:polys=[f for f in polys if any(mask[i] for i in f)]
 return BVHTree.FromPolygons(p.tolist(),polys),polys
p=vs(a);mask=(p[:,2]>=1.247)&(p[:,2]<=1.357)&(abs(p[:,0])<.097)
e=np.array([t.vertices[:] for t in a.data.edges]);e=e[mask[e].all(1)&(p[e,2].max(1)<1.35)]
def lens(P):return np.linalg.norm(P[e[:,0]]-P[e[:,1]],axis=1)
out={}
for f in [94,1,128,199,50]:
 pos(f);q=vs(ev(a));ratio=lens(q)/lens(p)
 t,polys=bvh(a,mask)
 bad=sum(1 for i,j in t.overlap(t) if i<j and not set(polys[i])&set(polys[j]))
 vals={'nonadjacent_neck_self':bad,'neck_ratio_p01_p50_p99':np.percentile(ratio,[1,50,99]).round(4).tolist(),'neck_log_strain_rms':round(float(np.linalg.norm(np.log(ratio))/np.sqrt(len(e))),6)}
 for o in bpy.data.objects:
  if o.type=='MESH' and (o.name.startswith('Lakshmi connected fitted blouse') or o.name.startswith('Lakshmi continuous woven saree')) and not o.hide_render:
   vals[o.name]=len(t.overlap(bvh(o)[0]))
 for x,n,m in [(r,'neck','head'),(k,'Neck','Head')]:
  vals[n+'_bone_gap_mm']=round(1000*(x.pose.bones[n].tail-x.pose.bones[m].head).length,5)
 print('CHECK',f,vals,flush=True);out[f]=vals
 Path(sys.argv[-2] if sys.argv[-1]=='B' else sys.argv[-1]).write_text(json.dumps(out,indent=2))
