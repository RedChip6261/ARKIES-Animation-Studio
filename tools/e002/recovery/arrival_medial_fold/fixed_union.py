import bpy,numpy as np,json
from mathutils.bvhtree import BVHTree
s=bpy.context.scene;h=bpy.data.objects['E002 / 008 • animated geometry']
starts=(31302,36261); legs=[np.arange(a,a+3360)for a in starts]
skin=[np.arange(a,b) for a,b in [(29703,30255),(30750,31302),(34662,35214),(35709,36261)]]
def actual(f):
 s.frame_set(f);e=h.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();m.calc_loop_triangles();v=np.array([e.matrix_world@x.co for x in m.vertices]);p=np.array([x.vertices[:]for x in m.loop_triangles],dtype=np.int32);e.to_mesh_clear();return v,p
def prep(v,p,c):
 t=p[np.all((p>=c[0])&(p<=c[-1]),axis=1)]-c[0]
 return BVHTree.FromPolygons(v[c].tolist(),t.tolist(),all_triangles=True),t
def selfpairs(x,t):
 return [(i,j) for i,j in x.overlap(x) if i<j and not(set(t[i])&set(t[j]))]
def stats(v,p):
 (a,at),(b,bt)=[prep(v,p,c) for c in legs]
 sb=[prep(v,p,c)[0]for c in skin]
 other=p[np.all(~np.isin(p,np.concatenate(legs)),axis=1)]
 other_tree=BVHTree.FromPolygons(v.tolist(),other.tolist(),all_triangles=True)
 step={}
 for name in ('Below veranda lower step','Continuous veranda masonry base','Door threshold stone'):
  o=bpy.data.objects.get(name)
  if o:
   e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();m.calc_loop_triangles();q=[e.matrix_world@t.co for t in m.vertices];tr=[t.vertices[:]for t in m.loop_triangles];e.to_mesh_clear()
   step[name]=sum(len(x.overlap(BVHTree.FromPolygons(q,tr,all_triangles=True)))for x in (a,b))
 from collections import Counter
 groups=Counter()
 for x in (a,b):
  for i,j in x.overlap(other_tree):
   idx=int(other[j][0])
   groups[str(max([i for i in [0,29703,30255,30354,30453,30552,30651,30750,31302,34662,35214,35313,35412,35511,35610,35709,36261,39621,41693,42141,42421,42869,43157,43445,44549,44693,45005,45269,45869]if i<=idx]))]+=1
 return dict(other_breakdown=dict(groups),other_actor=sum(len(x.overlap(other_tree))for x in (a,b)),step=step,selfA=len(selfpairs(a,at)),selfB=len(selfpairs(b,bt)),cross=len(a.overlap(b)),skin=sum(len(x.overlap(y))for x in (a,b)for y in sb))
def smoothstep(x):
 x=np.clip(x,0,1);return x*x*(3-2*x)

def halo(seed,n,decay):
 w=seed.astype(float)
 for j in range(n):
  inf=np.maximum.reduce([np.roll(w,1,1),np.roll(w,-1,1),np.vstack([w[:1],w[:-1]]),np.vstack([w[1:],w[-1:]])])
  w=np.maximum(w,inf*decay)
 return w
def coords(v):
 q=np.stack([v[c].reshape(70,48,3)for c in legs]);centers=q.mean(2)
 d=(centers[0,65:]-centers[1,65:]).mean(0);d[2]=0;d/=np.linalg.norm(d)
 mid=centers.mean(0);return q,d,mid
def inner_field(v,p,mask):
 qs,d,mid=coords(v);initial=qs.copy()
 for k in (0,1):
  axis=d*(1 if k==0 else -1);q=qs[k];w=mask[k][...,None];origq=initial[k]
  for i in range(35):
   sm=(np.roll(q,1,1)+np.roll(q,-1,1)+np.vstack([q[:1],q[:-1]])+np.vstack([q[1:],q[-1:]]))*.25
   q+=.5*w*(sm-q)
   signed=np.einsum('rsi,i->rs',q-mid[:,None],axis)
   q+=np.maximum(.0015-signed,0)[...,None]*axis*w
   delta=q-origq;length=np.linalg.norm(delta,axis=-1,keepdims=True)
   q[:]=origq+delta*np.minimum(1,.045/np.maximum(length,1e-12))
  v[legs[k]]=q.reshape(-1,3)
 return v
cache=[];fixed=np.zeros((2,70,48),bool)
for f in range(1,37):
 v,p=actual(f);cache.append((v,p));(a,at),(b,bt)=[prep(v,p,c)for c in legs];x=a.overlap(b)
 for k,(tree,t)in enumerate(((a,at),(b,bt))):
  pairs=selfpairs(tree,t)
  ids=np.unique(t[np.array(pairs).reshape(-1)]) if pairs else np.array([],int)
  cross_ids=np.unique(t[np.array(x)[:,k]]) if x else np.array([],int)
  # upper medial fold only; knee backbend separately. Keep original exact interleg contacts all rings.
  ids=ids[ids//48>=45]
  fixed[k].flat[np.r_[ids,cross_ids]]=True
print('union inner seeds',fixed.sum(axis=(1,2)),flush=True)
inner=np.stack([halo(x,6,.8)for x in fixed])
# Derive fixed knee mask from actual residual after fixed medial solve.
kseed=np.zeros_like(fixed);pre=[]
for f,(base,p) in enumerate(cache,1):
 v=inner_field(base.copy(),p,inner);pre.append(v)
 for k,c in enumerate(legs):
  tree,t=prep(v,p,c);pairs=selfpairs(tree,t)
  if not pairs:continue
  inds=np.unique(t[np.array(pairs).reshape(-1)])
  kseed[k].flat[inds[inds//48<45]]=True
print('union knee seeds',kseed.sum(axis=(1,2)),flush=True)
knee=np.stack([halo(x,8,.82) for x in kseed])
knee*=((np.arange(70)[None,:,None]>=23)&(np.arange(70)[None,:,None]<=49))
rows=[];last=None
for f,((base,p),v) in enumerate(zip(cache,pre),1):
 orig=stats(base,p)
 # Smooth anticipatory field engagement before source knee contact begins; fixed phase function.
 # Full strength f20–36, gradually activated f9–20. Uniform temporal weights, no frame-discrete seeds.
 act=smoothstep((f-9)/11)
 for k,c in enumerate(legs):
  w=knee[k]*act
  q=v[c].reshape(70,48,3).copy();origq=base[c].reshape(70,48,3)
  for i in range(110):
   sm=(np.roll(q,1,1)+np.roll(q,-1,1)+2*np.vstack([q[:1],q[:-1]])+2*np.vstack([q[1:],q[-1:]]))/6
   q+=.65*w[...,None]*(sm-q)
   delta=q-origq;length=np.linalg.norm(delta,axis=-1,keepdims=True)
   q[:]=origq+delta*np.minimum(1,.045/np.maximum(length,1e-12))
  v[c]=q.reshape(-1,3)
 corrected=stats(v,p);disp=v-base;delta=disp[np.concatenate(legs)]
 mag=np.linalg.norm(delta,axis=1)
 row=dict(frame=f,original=orig,candidate=corrected,knee_activation=float(act),max_move_mm=float(mag.max()*1000),changed_vertices=int((mag>1e-6).sum()))
 if last is not None:
  jump=np.linalg.norm(delta-last,axis=1)*1000
  row['correction_delta_per_frame_mm']=dict(max=float(jump.max()),p99=float(np.percentile(jump,99)))
 last=delta.copy();rows.append(row)
 print(row,flush=True)
 with open('arrival_inner_fold/all36_fixed_union.json','w')as q:json.dump(rows,q,indent=2)
