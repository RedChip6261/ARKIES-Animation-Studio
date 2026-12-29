"""Refit the existing woven sari grid, retaining exact mesh, rig and authored pigment.
Uses actual choli/body support and parameterized length/width; not added random folds.
"""
import bpy, numpy as np, pathlib, sys, math, json, hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:]
dest=pathlib.Path(args[0]);dest.parent.mkdir(parents=True,exist_ok=True)
source=pathlib.Path(bpy.data.filepath);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();oldhash=sha(source)
objs=[o for o in bpy.context.scene.objects if o.type=='MESH' and not o.hide_render]
body=next(o for o in objs if 'integrated cc0 body' in o.name.lower())
upper=next(o for o in objs if 'fitted choli/tunic' in o.name.lower())
cloth=next(o for o in objs if 'connected native woven' in o.name.lower())
p=lambda o:np.array([v.co[:] for v in o.data.vertices],dtype=np.float64)
P=p(cloth);assert len(P)==102*144+257*73, len(P)
Q=P.copy();sk=P[:102*144].reshape(102,144,3);pal=P[102*144:].reshape(257,73,3)
def tree(o,a):return BVHTree.FromPolygons(a.tolist(),[tuple(f.vertices)for f in o.data.polygons],all_triangles=False,epsilon=0)
bodyT=tree(body,p(body));upperT=tree(upper,p(upper));baseT=tree(cloth,P)
faces=[set(f.vertices) for f in cloth.data.polygons]
def selfpairs(T):return {(a,b) for a,b in T.overlap(T) if a<b and not faces[a]&faces[b]}
def overlaps(T):return {'body':set(T.overlap(bodyT)),'choli':set(T.overlap(upperT)),'self':selfpairs(T)}
base=overlaps(baseT);print('BASE', {k:len(v) for k,v in base.items()},flush=True)
def sm(a,b,x):
 u=np.clip((x-a)/(b-a),0,1);return u*u*(3-2*u)
def blur(a,sigma,axis=0,periodic=False):
 n=max(1,int(3*sigma)); weights=np.exp(-.5*(np.arange(-n,n+1)/sigma)**2);weights/=sum(weights)
 b=np.moveaxis(a,axis,0);pad=[(n,n)]+[(0,0)]*(b.ndim-1); pp=np.pad(b,pad,mode='wrap' if periodic else 'edge')
 out=sum(w*pp[i:i+len(b)] for i,w in enumerate(weights))
 return np.moveaxis(out,0,axis)
# Skirt: preserve its hem/upper connection, suppress uneven bunching along the vertical weave.
# Keep actual broad circumferential pleats; remove high-frequency crest jitter.
s=blur(sk,3.2,axis=0)
s=blur(s,1.45,axis=1,periodic=True)
n=np.arange(102)/101.; mask=sm(0,.10,n)*sm(1,.86,n)
s=sk+(s-sk)*mask[:,None,None]*.86
# continuous, gently tapered waist: preserve attachment ring but smooth rings below it.
# (Do not shrink into the body.)
for i in range(83,102):
 for j in range(144):
  v=s[i,j]; z=v[2]; dx,dy=v[0],v[1]+.045; rr=math.hypot(dx,dy)
  if rr<1e-5:continue
  dx/=rr;dy/=rr
  hits=[]
  for T in (bodyT,upperT):
   hit,_,_,_=T.ray_cast(Vector((dx*.24,-.045+dy*.24,float(z))),Vector((-dx,-dy,0)),0.48)
   if hit is not None:
    rho=hit.x*dx+(hit.y+.045)*dy
    if rho<.24 and rho>0:hits.append(rho)
  if hits:
   desired=max(hits)+.006
   # remove only excess floating cloth, and smooth toward waist attachment.
   pull=min(.041,max(0,rr-desired)*.91)*sm(82,101,i)
   s[i,j,:2]-=np.array([dx,dy])*pull
Q[:102*144]=s.reshape(-1,3)
# Pallu: smooth actual arc along length, then rebuild coherent width on each row.
# Preserve sewn root and loose hem exactly; preserve shoulder rollover.
smooth=blur(blur(pal,5.0,0),3.1,1)
u=np.linspace(0,1,73)
new=smooth.copy()
center=smooth.mean(1);top=int(np.argmax(center[:,2]))
print('SHOULDER_ROW',top,flush=True)
# linearize the width in X/Z, with broad controlled curvature rather than sawtooth edges.
for i in range(257):
 t=i/256
 w=sm(0,.10,t)*sm(1,.94,t)
 shoulder=1-sm(0,17,abs(i-top))
 p0,p1=smooth[i,0],smooth[i,-1]
 linear=p0[None,:]*(1-u[:,None])+p1[None,:]*u[:,None]
 # retain gentle original cross-sectional fold variation, not a flattened sheet.
 new[i,:,0]=smooth[i,:,0]*(.25+.55*shoulder)+linear[:,0]*(.75-.55*shoulder)
 new[i,:,2]=smooth[i,:,2]*(.3+.5*shoulder)+linear[:,2]*(.7-.5*shoulder)
 new[i]=pal[i]+(new[i]-pal[i])*w*.95
 # Refit front/back to real body and choli surface, except rollover and loose end.
 # Coordinates follow the real panel's centerline, not another actor's topology.
 if abs(i-top)<15:continue
 isfront=i<top
 for j in range(73):
  x,y,z=new[i,j]; hits=[]
  for T in (upperT,bodyT):
   hit,_,_,_=T.ray_cast(Vector((float(x),-1 if isfront else 1,float(z))),Vector((0,1 if isfront else -1,0)),2.)
   if hit is not None: hits.append(float(hit.y))
  if not hits:continue
  surf=min(hits) if isfront else max(hits)
  # three wide ridges, 2-4 mm amplitude, intentionally not sinusoidal wrinkles down length.
  relief=.004+.003*(.5+.5*math.cos(6*math.pi*u[j]+.25*math.sin(4*t)))
  yy=surf+(-relief if isfront else relief)
  # leave rear free portion hanging below waist; smooth attach only upper back
  backfactor=1 if isfront else sm(.95,1.12,z)
  weight=w*sm(15,30,abs(i-top))*backfactor*.85
  new[i,j,1]=y+np.clip(yy-y,-.045,.045)*weight
Q[102*144:]=new.reshape(-1,3)
# Keep the physical skirt-to-pallu weld vertices and neighboring rows stable.
delta=Q-P
root_deltas={}
for e in cloth.data.edges:
 i,j=e.vertices
 if (i<102*144)!=(j<102*144):
  if i>j:i,j=j,i
  root_deltas.setdefault(j,[]).append(delta[i])
# Move the one actual woven junction together with the top ring.
for j,ds in root_deltas.items():
 transfer=np.mean(ds,axis=0); row=(j-102*144)//73; col=(j-102*144)%73
 for k in range(row,min(row+19,257)):
  idx=102*144+k*73+col
  delta[idx]+=transfer*(1-sm(0,18,k-row))
 delta[j]=transfer
# Contact-aware local correction: reject newly intersecting triangles, not an arbitrary global shrink.
fac=np.ones(len(P)); adj=[set() for _ in P]
for e in cloth.data.edges:
 i,j=e.vertices;adj[i].add(j);adj[j].add(i)
attempts=[]
for it in range(17):
 A=P+fac[:,None]*delta;T=tree(cloth,A);cur=overlaps(T)
 bad=set()
 for k in ('body','choli','self'):
  extra=cur[k]-base[k]
  for i,j in extra:
   bad.update(faces[i])
   if k=='self':bad.update(faces[j])
 # Count cannot get worse even for preexisting intersections
 attempts.append({'iteration':it,'counts':{k:len(v)for k,v in cur.items()},'new_pairs':sum(len(cur[k]-base[k]) for k in cur),'local_clamp_vertices':len(bad)})
 print('ITER',attempts[-1],flush=True)
 if not bad:break
 neigh=set().union(*(adj[i] for i in bad)) if bad else set()
 ids=np.array(sorted(bad));fac[ids]*=.35
 if it>=8:fac[ids]=0
 if neigh:fac[np.array(sorted(neigh-bad),dtype=int)]*=.78
else:raise RuntimeError('No collision-safe result')
A=P+fac[:,None]*delta
# actual changed geometry, preserve topology, vertex weights, color and shape keys
assert np.max(np.linalg.norm(A-P,axis=1))>1e-3
cloth.data.vertices.foreach_set('co',A.astype('f').ravel());cloth.data.update()
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
assert sha(source)==oldhash
d=np.linalg.norm(A-P,axis=1)
report={'source_sha256':oldhash,'derived_sha256':sha(dest),'mesh':cloth.name,'vertices':len(P),'moved_vertices':int((d>.0001).sum()),'max_movement_mm':float(d.max()*1000),'mean_movement_mm':float(d.mean()*1000),'before':{k:len(v)for k,v in base.items()},'after':{k:len(v)for k,v in cur.items()},'new_intersection_pairs':sum(len(cur[k]-base[k])for k in cur),'attempts':attempts,'geometry_edited':True,'artistic_approval':False}
dest.with_suffix('.json').write_text(json.dumps(report,indent=2));print(report,flush=True)
