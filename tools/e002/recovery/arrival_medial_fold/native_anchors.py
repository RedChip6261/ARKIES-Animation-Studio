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
rows=[]
# Invert actual evaluated dual-quaternion deformation via three finite difference evaluations.
# These are exact linearized positional derivatives with fixed pose, not pose/rig replacements.
basis=h.data.shape_keys.key_blocks[0]
orig_key=np.empty(len(h.data.vertices)*3,dtype=np.float32);basis.data.foreach_get('co',orig_key);orig_key=orig_key.reshape(-1,3)
temp=h.shape_key_add(name='Temporary unit derivative',from_mix=False)
vid=np.concatenate(legs); targets={}
def to_native(f,base,v,p):
 s.frame_set(f)
 matrices=[]
 for axis in range(3):
  arr=orig_key.copy();arr[vid,axis]+=.01
  temp.data.foreach_set('co',arr.reshape(-1));temp.value=1.;h.data.update();bpy.context.view_layer.update()
  z,_=actual(f)
  matrices.append((z[vid]-base[vid])/.01)
 temp.value=0.;h.data.update();bpy.context.view_layer.update()
 M=np.stack(matrices,axis=-1)
 delta=np.linalg.solve(M,(v[vid]-base[vid])[...,None])[...,0]
 arr=orig_key.copy();arr[vid]+=delta.astype(np.float32)
 key=h.shape_key_add(name='Native medial fold correction • f%02d'%f,from_mix=False)
 key.data.foreach_set('co',arr.reshape(-1));key.value=0.
 return key.name

for f in (1,18,36):
 v,p=actual(f); base=v.copy(); orig=stats(v,p)
 qs=np.stack([v[c].reshape(70,48,3)for c in legs]); centers=qs.mean(2)
 # Symmetric separating surface medial to thighs. Constant horizontal direction from paired top rings;
 # center follows native paired ring centers. Only medial overlapping vertices may displace.
 d=(centers[0,65:]-centers[1,65:]).mean(0);d[2]=0;d/=np.linalg.norm(d)
 # plane per ring, with gap 1.5mm. Angular mask based on measured collision seeds plus five-vertex halo.
 mid=centers.mean(0)
 pair_signed=np.stack([np.einsum('rsi,i->rs',qs[k]-mid[:,None],d)*(1 if k==0 else -1)for k in (0,1)])
 # Determine affected vertices from BOTH native self/inter-sleeve triangle pairs, dilated 4 grid neighbors.
 (a,at),(b,bt)=[prep(v,p,c) for c in legs]; x=a.overlap(b)
 masks=[]
 for k,(tree,t)in enumerate(((a,at),(b,bt))):
  seed=np.zeros((70,48),bool)
  pairs=selfpairs(tree,t)
  ids=np.unique(t[np.array(pairs).reshape(-1)]) if pairs else np.array([],int)
  cross_ids=np.unique(t[np.array(x)[:,k]]) if x else np.array([],int)
  seed.flat[np.r_[ids,cross_ids]]=True
  # Distinguish inner fold from exposed silhouette: sectors predominantly opposite outer directions.
  keep=(pair_signed[k]<.022) | seed
  w=seed.astype(float)
  for n in range(6):
   inf=np.maximum.reduce([np.roll(w,1,1),np.roll(w,-1,1),np.vstack([w[:1],w[:-1]]),np.vstack([w[1:],w[-1:]])])
   w=np.maximum(w,inf*.80)
  w*=keep
  masks.append(w)
 masks=np.array(masks)
 # Project exact offending medial positions then relax continuous grid near collisions; preserve all outer
 # non-mask vertices. Cap displacement at 45mm; larger than this is not a local correction.
 initial=qs.copy()
 for k in (0,1):
  axis=d*(1 if k==0 else -1)
  q=qs[k];w=masks[k][...,None];origq=initial[k]
  for i in range(35):
   sm=(np.roll(q,1,1)+np.roll(q,-1,1)+np.vstack([q[:1],q[:-1]])+np.vstack([q[1:],q[-1:]]))*.25
   q+=.5*w*(sm-q)
   signed=np.einsum('rsi,i->rs',q-mid[:,None],axis)
   q+= np.maximum(.0015-signed,0)[...,None]*axis*w
   delta=q-origq;length=np.linalg.norm(delta,axis=-1,keepdims=True)
   q[:]=origq+delta*np.minimum(1,.045/np.maximum(length,1e-12))
  v[legs[k]]=q.reshape(-1,3)
 # Separate back-of-knee collision: seated bent tube longitudinal reversal (rings30–43, sectors18–30).
 # No radial rescaling. Pin all unaffected exterior, hem and waist; distribute natural inward bend via
 # longitudinal fairing across the exact overlap seeds, using a compact geometric halo.
 if f==36:
  for k,c in enumerate(legs):
   tree,t=prep(v,p,c); pairs=selfpairs(tree,t)
   inds=np.unique(t[np.array(pairs).reshape(-1)])
   seed=np.zeros((70,48),bool);seed.flat[inds]=True
   w=seed.astype(float)
   for n in range(8):
    inf=np.maximum.reduce([np.roll(w,1,1),np.roll(w,-1,1),np.vstack([w[:1],w[:-1]]),np.vstack([w[1:],w[-1:]])])
    w=np.maximum(w,inf*.82)
   w*=((np.arange(70)[:,None]>=23)&(np.arange(70)[:,None]<=49))
   q=v[c].reshape(70,48,3).copy();origq=initial[k]
   for i in range(110):
    sm=(np.roll(q,1,1)+np.roll(q,-1,1)+2*np.vstack([q[:1],q[:-1]])+2*np.vstack([q[1:],q[-1:]]))/6
    q+=.65*w[...,None]*(sm-q)
    delta=q-origq;length=np.linalg.norm(delta,axis=-1,keepdims=True)
    q[:]=origq+delta*np.minimum(1,.045/np.maximum(length,1e-12))
   v[c]=q.reshape(-1,3);qs[k]=q
 corrected=stats(v,p)
 disp=np.linalg.norm(v-base,axis=1)
 row=dict(frame=f,original=orig,candidate=corrected,changed_vertices=int(np.sum(disp>1e-6)),max_move_mm=float(disp.max()*1000),median_move_mm=float(np.median(disp[disp>1e-6])*1000),max_mask_outer_move_mm=float(max(np.linalg.norm(qs[k]-initial[k],axis=-1)[pair_signed[k]>.04].max(initial=0)for k in (0,1))*1000))
 rows.append(row);print(row,flush=True)
 targets[f]=to_native(f,base,v,p)

h.shape_key_remove(temp)
# Anchor-only action with zero on nonanchor frames, deliberately not approved for full animation.
for f,name in targets.items():
 k=h.data.shape_keys.key_blocks[name]
 for at in (max(0,f-1),f,f+1):
  k.value=float(at==f);k.keyframe_insert('value',frame=at)
for f in (1,18,36):
 v,p=actual(f);r=stats(v,p);print('NATIVE REOPEN SOURCE AUDIT',f,r,flush=True)
 rows[[1,18,36].index(f)]['native']=r
s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath('//../arrival_inner_fold/E002_Arrival_Native_Anchors_REVIEW.blend'),compress=True)
# actual source still render to exact same 240x426 scene framing; no camera change.
s.render.resolution_x=240;s.render.resolution_y=426;s.render.resolution_percentage=100
for f in (1,18,36):
 s.frame_set(f);s.render.filepath=bpy.path.abspath('//after_%02d.png'%f);bpy.ops.render.render(write_still=True)
np.set_printoptions(precision=4)
with open('arrival_inner_fold/anchor_native.json','w')as q:json.dump(rows,q,indent=2)
