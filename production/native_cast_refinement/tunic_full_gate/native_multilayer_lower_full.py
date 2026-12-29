"""Native lower garment contact correction across distinct dhoti, tunic and trousers.
No primitive substitution, no hidden skin. Explicit own-role evidence."""
import bpy,numpy as np,sys,pathlib,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from contact_helpers import geom,tree,selfpairs,proj,lapfun
a=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(a[0]);s=bpy.context.scene;objs=[o for o in s.objects if o.type=='MESH'and not o.hide_render]
body=next(o for o in objs if 'connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower()))
L=[o for o in objs if any(x in o.name.lower()for x in ('bifurcating tailored dhoti','physically separated leg fabric','flared continuous woven tunic','gathered lower dhoti fabric cuff','open single outer robe wrap'))]
assert L
# Inner leg fabric must be fitted before outer tunic/robe.
L.sort(key=lambda o: int(any(x in o.name.lower()for x in ('flared continuous woven tunic','open single outer robe wrap'))))
arm=next(o for o in s.objects if o.type=='ARMATURE');pelvis=next(b for b in arm.pose.bones if b.name.lower().replace('-','')=='pelvis')
s.frame_set(1);bpy.context.view_layer.update();P0=(arm.matrix_world@pelvis.matrix).copy()
refs=[geom(o)for o in L];rows=[];print('actual lower layers',[(o.name,len(o.data.vertices))for o in L],flush=True)
def smooth(t):t=np.clip(t,0,1);return t*t*(3-2*t)
def solve_membrane(Q,R,E,mob):
 i,j=E.T;rest=np.linalg.norm(R[j]-R[i],axis=1);degree=np.maximum(np.bincount(np.r_[i,j],minlength=len(Q)),1)
 for _ in range(2):
  d=Q[j]-Q[i];ll=np.linalg.norm(d,axis=1);delta=ll-np.clip(ll,rest*.75,rest*1.25);delta[rest<.0005]=0
  v=d*(np.clip(delta,-.006,.006)/np.maximum(ll,1e-9))[:,None]*.5
  shift=np.column_stack([np.bincount(i,weights=v[:,k],minlength=len(Q))-np.bincount(j,weights=v[:,k],minlength=len(Q))for k in range(3)])
  Q+=.6*shift/degree[:,None]*mob[:,None]
 return Q
for f in map(int,a[1].split(',')) if len(a)>1 else (1,7,13,19,25,31,37,43,49):
 s.frame_set(f);bpy.context.view_layer.update();B,BF,_=geom(body);bt=tree(B,BF);M=np.array((arm.matrix_world@pelvis.matrix)@P0.inverted());solved=[];cache={};row={'frame':f,'layers':{}}
 for ix,o in enumerate(L):
  R,F,E=refs[ix];V,_,_=geom(o);FS=[set(x)for x in F];lap=lapfun(E,len(V));mob=np.ones(len(V));h=(R[:,2]-R[:,2].min())/max(np.ptp(R[:,2]),1e-8)
  outer=any(x in o.name.lower()for x in ('flared continuous woven tunic','open single outer robe wrap'))
  Q=V.copy()
  if outer:
   stable=R@M[:3,:3].T+M[:3,3];blend=smooth((h-.55)/.4);Q=stable*(1-blend[:,None])+V*blend[:,None];mob=1-.8*smooth((h-.84)/.16)
  def count(W):
   t=tree(W,F);p=[set(t.overlap(bt))]+[set(t.overlap(x))for _,x in solved]+[selfpairs(t,FS)];return [len(y)for y in p],p
  before,_=count(V);c,p=count(Q);best=(sum(c),Q.copy(),c)
  for i in range(36):
   c,p=count(Q)
   if sum(c)<best[0]:best=(sum(c),Q.copy(),c)
   if not sum(c):break
   Q=solve_membrane(Q,R,E,mob)
   for T,pp in zip([bt]+[x for _,x in solved],p[:-1]):
    if pp:Q+=(proj(Q,F,E,T,pp,clear=.0035,spread=4)-Q)*mob[:,None]
   if p[-1]:
    m=np.zeros(len(Q))
    for j,k in p[-1]:m[list(F[j])+list(F[k])]=1
    for _ in range(3):m=np.maximum(m,.60*lap(np.repeat(m[:,None],3,axis=1))[:,0])
    Q+=.20*(lap(Q)-Q)*m[:,None]*mob[:,None]
  score,Q,after=best;row['layers'][o.name]={'before':before,'after':after,'order':['body']+[n for n,_ in solved]+['self'],'max_shift_mm':float(np.linalg.norm(Q-V,axis=1).max()*1000)}
  solved.append((o.name,tree(Q,F)));cache['layer_'+str(ix)]=Q.astype('f')
 print(row,flush=True);rows.append(row);np.savez_compressed(out.parent/(out.stem+f'_f{f:03}.npz'),**cache)
out.write_text(json.dumps({'frames':rows,'layer_names':[o.name for o in L],'scope':'separate native 9 pose tests, dependent hems and sash need their own validation'},indent=2))
