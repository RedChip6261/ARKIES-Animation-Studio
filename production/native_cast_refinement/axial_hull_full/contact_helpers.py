import bpy,numpy as np,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def geom(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh()
 v=np.array([ev.matrix_world@p.co for p in m.vertices]);f=[tuple(p.vertices)for p in m.polygons];e=np.array([e.vertices[:]for e in m.edges],dtype=np.int32)
 ev.to_mesh_clear();return v,f,e
def tree(v,f):return BVHTree.FromPolygons(v.tolist(),f,all_triangles=False,epsilon=0)
def lapfun(edges,n):
 i,j=edges.T;ii=np.r_[i,j];jj=np.r_[j,i];deg=np.maximum(np.bincount(ii,minlength=n),1)[:,None]
 def lap(p):return np.column_stack([np.bincount(ii,weights=p[jj,k],minlength=n)for k in range(3)])/deg
 return lap
def proj(v,f,edges,obstacle,face_pairs,clear=.004,spread=4):
 if not face_pairs:return v
 active=set()
 for i,j in face_pairs:active.update(f[i])
 ids=np.array(sorted(active));d=np.zeros_like(v)
 for i in ids:
  hit,n,j,d0=obstacle.find_nearest(Vector(v[i]))
  if hit is None:continue
  h=np.array(hit);normal=np.array(n);signed=np.dot(v[i]-h,normal)
  # Local outward projection of penetrating or too-close vertices.
  amount=max(clear-signed,clear*.5)
  d[i]=normal*min(amount,.025)
 lap=lapfun(edges,len(v))
 for _ in range(spread):
  ds=lap(d)
  d=np.where((np.linalg.norm(d,axis=1)>1e-10)[:,None],.82*d+.18*ds,.52*ds)
 return v+d
def selfpairs(T,F):return {(i,j)for i,j in T.overlap(T)if i<j and not F[i]&F[j]}
def fit_supported_pallu(v,bodytree,cholitree):
 # Smooth garment support correction over the actual woven length/width
 # rather than pinching one isolated intersecting triangle.
 q=v.copy();P=v[14688:].reshape(257,73,3);d=np.zeros_like(P)
 top=int(np.argmax(P.mean(1)[:,2]))
 for i in range(14,220):
  # Only the actual supported shoulder and upper torso; preserve free hem.
  for j in range(73):
   p0=P[i,j];r=np.array([p0[0],p0[1]+.045,0.])
   best=[]
   for T in (bodytree,cholitree):
    h,n,k,dist=T.find_nearest(Vector(p0),.075)
    if h is None:continue
    normal=np.array(n);delta=p0-np.array(h);signed=float(np.dot(delta,normal))
    if signed<.006:
     # Orient against actual torso silhouette on open cloth panels;
     # body normals remain physically outward.
     if T is cholitree and np.dot(normal,r)<0:normal=-normal;signed=float(np.dot(delta,normal))
     if signed<.006:best.append((.006-signed,normal))
   if best:
    gap,n=max(best,key=lambda x:x[0]);d[i,j]=n*min(.035,gap)*.88
 for _ in range(4):
  d[1:-1]=.64*d[1:-1]+.18*d[:-2]+.18*d[2:]
  d[:,1:-1]=.64*d[:,1:-1]+.18*d[:,:-2]+.18*d[:,2:]
 q[14688:]+=d.reshape(-1,3);return q
def fit_lower_pallu(v,f):
 # Use actual posed skirt as support for rear pallu under hip/leg movement.
 # Maintain physical woven root connection and taper displacement along length.
 q=v.copy(); under=[x for x in f if max(x)<14688]
 if not under:return q
 t=tree(v,under);cy=float(np.median(v[:14688,1]));cz=float(np.max(v[:14688,2]));new=np.zeros_like(v)
 for i in range(14688,len(v)):
  row=(i-14688)//73
  if row<4 or v[i,2]>cz+.012:continue
  x,y,z=v[i];r=math.hypot(x,y-cy)
  if r<.035:continue
  dx,dy=x/r,(y-cy)/r
  hit,n,j,dist=t.ray_cast(Vector((dx*.6,cy+dy*.6,z)),Vector((-dx,-dy,0)),1.2)
  if hit is None:continue
  rho=hit.x*dx+(hit.y-cy)*dy
  push=min(.035,max(0,rho+.004-r))
  factor=min(1.,max(0.,(row-4)/12.))
  new[i,:2]=np.array([dx,dy])*push*factor
 # Smooth correction within the physical pallu grid, not the connected skirt.
 a=new[14688:].reshape(257,73,3)
 for _ in range(3):
  a[1:-1]=.68*a[1:-1]+.16*a[:-2]+.16*a[2:];a[:,1:-1]=.68*a[:,1:-1]+.16*a[:,:-2]+.16*a[:,2:]
 return q+new
def selfrelax(v,f,edges,pairs,F):
 if not pairs:return v
 # Project intersecting surface patch in a consistent outward radial direction.
 # Ring skirt is a connected tube; preserve broad circumference rather than
 # separate triangles by arbitrary normal flips.
 d=np.zeros_like(v);p=np.zeros(len(v))
 # Actual skirt is the underlayer; pallu is the outer layer. For skirt/pallu
 # overlap, project onto the nearest skirt surface rather than arbitrary push.
 skirtfaces=[x for x in f if max(x)<14688]
 underneath=tree(v,skirtfaces) if skirtfaces else None
 for i,j in pairs:
  a=np.array(f[i]);b=np.array(f[j]);ia=a.mean();ib=b.mean()
  if ia<14688 and ib<14688:
   # Intersecting neighboring rows are locally regularized.
   ix=np.r_[a,b];p[ix]+=1;continue
  # Pallu over skirt, or front and back panel overlaps. Move exterior panel.
  pick=b if ib>ia else a; q=v[pick].mean(0);r=q-np.array([0,-.045,q[2]]);r/=max(np.linalg.norm(r),1e-8)
  if underneath is not None and min(ia,ib)<14688<max(ia,ib):
   for k in pick:
    hit,n,j0,dist=underneath.find_nearest(Vector(v[k]))
    if hit is None:continue
    normal=np.array(n)
    if np.dot(normal,r)<0:normal*=-1
    h=np.array(hit);signed=np.dot(v[k]-h,normal)
    d[k]+=normal*min(.025,max(.002,.004-signed));p[k]+=1
  else:d[pick]+=r*.003;p[pick]+=1
 v1=v+d/np.maximum(p[:,None],1)
 lap=lapfun(edges,len(v));s=(p>0).astype(float)
 for i in range(3):s=np.maximum(s,.6*lap(np.repeat(s[:,None],3,1))[:,0])
 for _ in range(3):v1+=.4*s[:,None]*(lap(v1)-v1)
 return v1


