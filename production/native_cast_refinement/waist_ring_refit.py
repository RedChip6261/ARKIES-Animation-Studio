"""Fit actual existing short tunic + belt rings to actor torso/legs.
Conserve native topology, color, trim, and skin weights. No pasted floating ring."""
import bpy,sys,pathlib,numpy as np,math,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(args[0]);role=args[1];src=pathlib.Path(bpy.data.filepath);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();oldsha=sha(src)
o=[o for o in bpy.context.scene.objects if o.type=='MESH' and not o.hide_render]
find=lambda s:next(x for x in o if s in x.name.lower())
body=find('connected cc0 body') if any('connected cc0 body' in x.name.lower()for x in o)else next(x for x in o if 'body' in x.name.lower() and 'anatomy' in x.name.lower())
upper=find('smoothly tailored collar and sleeves');legs=find('physically separated leg fabric');tunic=find('flared continuous woven tunic');belt=find('fitted cloth belt')
hem=find('hem woven border');edging=find('belt woven edging');knots=[x for x in o if 'tied waist sash' in x.name.lower()]
def p(o):return np.array([v.co[:]for v in o.data.vertices],dtype=float)
P={x.name:p(x)for x in [body,upper,legs,tunic,belt,hem,edging]+knots}
def tree(x,a):return BVHTree.FromPolygons(a.tolist(),[tuple(f.vertices)for f in x.data.polygons],all_triangles=False,epsilon=0)
T={x.name:tree(x,P[x.name])for x in [body,upper,legs,tunic,belt,hem,edging]+knots}
def smooth(a,b,x):
 u=np.clip((x-a)/(b-a),0,1);return u*u*(3-2*u)
def ring_target(x,v,obs,clear,fit):
 z=v[2];cy=-.04;rho=math.hypot(v[0],v[1]-cy)
 if rho<.01:return v.copy(),None
 dx,dy=v[0]/rho,(v[1]-cy)/rho;hits=[]
 for ob in obs:
  h,_,_,_=ob.ray_cast(Vector((dx*.29,cy+dy*.29,z)),Vector((-dx,-dy,0)),.58)
  if h is not None:
   r=h.x*dx+(h.y-cy)*dy
   if 0<r<.29:hits.append(r)
 if not hits:return v.copy(),None
 target=max(hits)+clear
 pull=np.clip(target-rho,-.065,.018)*fit
 a=v.copy();a[:2]+=np.array([dx,dy])*pull
 return a,(rho-max(hits),rho+pull-max(hits))
q=P[tunic.name];assert len(q)==2592;q=q.reshape(27,96,3);new=q.copy();gaps={}
for i in range(27):
 t=i/26; m=[]
 for j in range(96):
  # pull surplus waist and lower tunic to an actual torso/leg envelope;
  # adequate loose cloth margin at hem, comfortably narrower above.
  clear=.012-.006*smooth(0,1,t);v,measure=ring_target(tunic,q[i,j],[T[body.name],T[upper.name],T[legs.name]],clear,.88)
  new[i,j]=v
  if measure:m.append(measure)
 gaps[str(i)]=m
# Smooth radial changes along angle and height to avoid silhouette kink.
d=new-q
for _ in range(5):
 d=.64*d+.18*np.roll(d,1,axis=1)+.18*np.roll(d,-1,axis=1)
 d[1:-1]=.76*d[1:-1]+.12*d[:-2]+.12*d[2:]
new=q+d;Q={tunic.name:new.reshape(-1,3)}
# Fitted belt uses the rebuilt tunic top and real underlying torso, not original inflated radius.
Tnew=tree(tunic,Q[tunic.name]);q=P[belt.name];assert len(q)==864;q=q.reshape(9,96,3);new=q.copy();bg=[]
for i in range(9):
 t=i/8
 for j in range(96):
  v,m=ring_target(belt,q[i,j],[T[body.name],T[upper.name],Tnew],.005,.95)
  # actual two broad fabric ridges, sculpted softly, within native band thickness
  theta=2*math.pi*j/96.;rho=math.hypot(v[0],v[1]+.04);r=np.array([v[0],v[1]+.04,0])/max(rho,.001)
  fold=.0017*(math.exp(-((t-.31-.055*math.sin(theta))/.15)**2)+math.exp(-((t-.73+.045*math.sin(theta))/.13)**2))*math.sin(math.pi*t)
  new[i,j]=v+r*fold
  if m:bg.append(m)
d=new-q
for _ in range(5):
 d=.66*d+.17*np.roll(d,1,axis=1)+.17*np.roll(d,-1,axis=1)
 d[1:-1]=.75*d[1:-1]+.125*d[:-2]+.125*d[2:]
Q[belt.name]=(q+d).reshape(-1,3)
# Transport trim onto its own real support with exact triangle interpolation.
def transfer(part,main):
 out=P[part.name].copy();base=P[main.name];delta=Q[main.name]-base
 for i,v in enumerate(out):
  h,_,j,dist=T[main.name].find_nearest(Vector(v),.065)
  if h is not None:
   ids=np.array(main.data.polygons[j].vertices);w=1/(np.linalg.norm(base[ids]-np.array(h),axis=1)+.0001);w/=w.sum();out[i]+=(delta[ids]*w[:,None]).sum(0)
 return out
Q[hem.name]=transfer(hem,tunic);Q[edging.name]=transfer(edging,belt)
for o0 in knots:
 # Knot and free tails move together, preserving their authored shape.
 q=P[o0.name];anchor=q[np.argmax(q[:,2])];h,_,j,dist=T[belt.name].find_nearest(Vector(anchor))
 ids=np.array(belt.data.polygons[j].vertices);w=1/(np.linalg.norm(P[belt.name][ids]-np.array(h),axis=1)+.0001);w/=w.sum()
 d0=((Q[belt.name][ids]-P[belt.name][ids])*w[:,None]).sum(0)
 Q[o0.name]=q+d0
# Exact neutral intersection gate for the outer principal cloth pieces and actual body/legs/upper.
pairs=[(tunic.name,x.name)for x in [body,upper,legs]]+[(belt.name,x.name)for x in [body,upper,legs,tunic]]
faces={x.name:[set(f.vertices)for f in x.data.polygons]for x in [tunic,belt]}
def audit(t):
 out={(a,b):set(t[a].overlap(t[b]))for a,b in pairs}
 for n in faces:
  out[n,n]={(i,j)for i,j in t[n].overlap(t[n])if i<j and not faces[n][i]&faces[n][j]}
 return out
old=audit(T);orig={x:P[x].copy()for x in Q};result=None
# Global reversible line search; all layer support moves coherently.
for amp in [1,.8,.65,.5,.35,.2,.1]:
 W={x:orig[x]+amp*(Q[x]-orig[x])for x in Q}
 tt={**T,**{x.name:tree(x,W[x.name])for x in [tunic,belt,hem,edging]+knots}}
 a=audit(tt); extras={k:len(a[k]-old[k])for k in a}
 if all(v==0 for v in extras.values()):
  result=(amp,W,a);break
if result is None:
 # Keep most of the real fitted ring; clamp only local incompatible faces.
 main=[tunic,belt];factor={x.name:np.ones(len(P[x.name]))for x in main}
 d0={x.name:Q[x.name]-P[x.name]for x in main}
 adj={}
 for x in main:
  ls=[set()for _ in P[x.name]]
  for e in x.data.edges:
   i,j=e.vertices;ls[i].add(j);ls[j].add(i)
  adj[x.name]=ls
 for it in range(25):
  W={n:P[n]+d0[n]*factor[n][:,None]for n in factor}
  tt={**T,**{x.name:tree(x,W[x.name])for x in main}};a=audit(tt);bad={}
  for (n,m),ref in old.items():
   for i,j in a[n,m]-ref:
    if n in factor:bad.setdefault(n,set()).update(faces[n][i])
    if m in factor:bad.setdefault(m,set()).update(faces[m][j])
  if not bad:break
  for n,ids in bad.items():
   near=set().union(*(adj[n][i]for i in ids))
   factor[n][list(ids)]*=.35
   if it>10:factor[n][list(ids)]=0
   if near-ids:factor[n][list(near-ids)]*=.8
 else:raise RuntimeError('no locally collision-safe waist fitting')
 Q.update(W);Q[hem.name]=transfer(hem,tunic);Q[edging.name]=transfer(edging,belt)
 for x in knots:
  q=P[x.name];h,_,j,dist=T[belt.name].find_nearest(Vector(q[np.argmax(q[:,2])]))
  ids=np.array(belt.data.polygons[j].vertices);w=1/(np.linalg.norm(P[belt.name][ids]-np.array(h),axis=1)+.0001);w/=w.sum()
  Q[x.name]=q+((Q[belt.name][ids]-P[belt.name][ids])*w[:,None]).sum(0)
 result=(1.,Q,a)
amp,W,a=result
# Measure actual committed fit using actual updated tunic and original torso.
Tfinal=tree(tunic,W[tunic.name]);actual_gaps=[]
for oldv,v in zip(P[belt.name],W[belt.name]):
 _,b0=ring_target(belt,oldv,[T[body.name],T[upper.name],T[tunic.name]],.005,0)
 _,b1=ring_target(belt,v,[T[body.name],T[upper.name],Tfinal],.005,0)
 if b0 and b1:actual_gaps.append((b0[0],b1[0]))
for x in [tunic,belt,hem,edging]+knots:x.data.vertices.foreach_set('co',W[x.name].astype('f').ravel());x.data.update()
bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);assert sha(src)==oldsha
r={'role':role,'source_sha256':oldsha,'derived_sha256':sha(dest),'fit_fraction':amp,'new_intersection_pairs':sum(len(a[k]-old[k])for k in a),'core_before':{' | '.join(k):len(v)for k,v in old.items()},'core_after':{' | '.join(k):len(v)for k,v in a.items()},'max_movement_mm':{n:float(np.linalg.norm(W[n]-P[n],axis=1).max()*1000)for n in W},'actual_belt_median_gap_before_after_mm':(np.median(np.array(actual_gaps),axis=0)*1000).tolist() if actual_gaps else []}
dest.with_suffix('.json').write_text(json.dumps(r,indent=2));print(r,flush=True)
