"""Gravity-supported rear drape: retain exact V4 front and shoulder; actual rear body clearance."""
import bpy,numpy as np,sys,pathlib,json
from mathutils import Vector
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from contact_helpers import geom,tree,selfpairs,proj,lapfun
a=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(a[0]);s=bpy.context.scene;objs=[o for o in s.objects if o.type=='MESH'and not o.hide_render]
get=lambda p:next(o for o in objs if o.name.startswith(p))
body,upper,pallu=get('01 •'),get('02 •'),get('031 •');lower=next(o for o in objs if o.get('coherent_role')=='lower')
rows=[]
for f in map(int,a[1].split(',')):
 s.frame_set(f);bpy.context.view_layer.update()
 B,BF,_=geom(body);U,UF,_=geom(upper);S,SF,_=geom(lower);P,PF,PE=geom(pallu);ts=[tree(v,fs)for v,fs in [(B,BF),(U,UF),(S,SF)]];FS=[set(x)for x in PF];lap=lapfun(PE,len(P))
 def counts(Q):
  t=tree(Q,PF);p=[set(t.overlap(x))for x in ts]+[selfpairs(t,FS)];return [len(x)for x in p],p
 before,_=counts(P);R=P.reshape(301,101,3);d=np.zeros((301,101));g=np.zeros_like(d);valid=np.zeros_like(d,dtype=bool)
 for i in range(201,301):
  for j in range(0,101):
   x,y,z=R[i,j];hits=[]
   for T in ts:
    p,n,idx,dist=T.ray_cast(Vector((x,1.,z)),Vector((0,-1,0)),2.)
    if p is not None:hits.append(p.y)
   if not hits:continue
   # Keep free woven edge and controlled space off shoulder/waist, avoid shrinkwrap.
   clear=.014+.006*((i-201)/99);support=max(hits)
   g[i,j]=y-support
   d[i,j]=np.clip(y-(support+clear),-.012,.075);valid[i,j]=True
  # Fill unsupported edge from nearby measured central drape.
  ids=np.where(valid[i])[0]
  if len(ids)>=3:d[i]=np.interp(np.arange(101),ids,d[i,ids])
  if len(ids)<3 and i>201:d[i]=d[i-1]
 for _ in range(8):
  d[1:-1]=.60*d[1:-1]+.20*d[:-2]+.20*d[2:];d[:,1:-1]=.56*d[:,1:-1]+.22*d[:,:-2]+.22*d[:,2:]
 def sm(x):x=np.clip(x,0,1);return x*x*(3-2*x)
 d*=sm((np.arange(301)-203)/32)[:,None]
 # Smoothing must not move any supported vertex farther inward than its actual clearance.
 allowed=g-(.017+.006*((np.arange(301)-201)/99))[:,None];d[valid]=np.minimum(d[valid],allowed[valid])
 Q=P.copy();Q[:,1]-=d.ravel();pre,_=counts(Q);best=(sum(pre),Q.copy(),pre)
 # If support fit crosses an underlying surface use precise outward
 # normal correction only at actual contacting patch; never hide geometry.
 for i in range(18):
  c,p=counts(Q)
  if sum(c)<best[0]:best=(sum(c),Q.copy(),c)
  if sum(c)==0:break
  for T,pp in zip(ts,p[:3]):
   if pp:
    if T==ts[2]:
     m=np.zeros(len(Q))
     for j,k in pp:m[list(PF[j])]=1
     for _ in range(4):m=np.maximum(m,.60*lap(np.repeat(m[:,None],3,axis=1))[:,0])
     Q[:,1]+=.0035*m
    else:Q=proj(Q,PF,PE,T,pp,clear=.003,spread=3)
  if p[3]:
   m=np.zeros(len(Q))
   for j,k in p[3]:m[list(PF[j])+list(PF[k])]=1
   for _ in range(3):m=np.maximum(m,.65*lap(np.repeat(m[:,None],3,axis=1))[:,0])
   Q+=.14*(lap(Q)-Q)*m[:,None]
 sc,Q,after=best
 row={'frame':f,'before':before,'support_fit':pre,'after':after,'order':['pallu/body','pallu/choli','pallu/lower','pallu/self'],'max_movement_mm':float(np.linalg.norm(Q-P,axis=1).max()*1000),'measured_back_gap_before_mm':float(np.median(g[valid])*1000),'mean_rear_pull_mm':float(np.mean(d[240:])*1000)}
 rows.append(row);print(row,flush=True);np.savez_compressed(out.parent/(out.stem+f'_f{f:03}.npz'),pallu=Q.astype('f'))
out.write_text(json.dumps({'frames':rows,'scope':'separate motion candidate, front/shoulder support visual and all cross-contact gates required'},indent=2))
