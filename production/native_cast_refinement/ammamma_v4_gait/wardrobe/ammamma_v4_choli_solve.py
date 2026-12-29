"""Native V4 gait choli fit, scoped body and pallu contacts; no source changes."""
import bpy,numpy as np,sys,pathlib,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from contact_helpers import geom,tree,selfpairs,proj,lapfun
a=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(a[0]);s=bpy.context.scene
objs=[o for o in s.objects if o.type=='MESH'and not o.hide_render]
get=lambda p:next(o for o in objs if o.name.startswith(p))
body,upper,pallu=get('01 •'),get('02 •'),get('031 •')
rows=[]
for fr in map(int,a[1].split(',')):
 s.frame_set(fr);bpy.context.view_layer.update()
 V,F,E=geom(upper);B,BF,_=geom(body);P,PF,_=geom(pallu)
 S=[set(f)for f in F];bt=tree(B,BF);pt=tree(P,PF);lap=lapfun(E,len(V))
 def contact(Q):
  t=tree(Q,F)
  return set(t.overlap(bt)),set(t.overlap(pt)),selfpairs(t,S)
 Q=V.copy();raw=contact(Q);best=(sum(map(len,raw)),Q.copy(),[len(x)for x in raw]);before=best[2]
 for i in range(25):
  b,p,ss=contact(Q);score=len(b)+len(p)+len(ss)
  if score<best[0]:best=(score,Q.copy(),[len(b),len(p),len(ss)])
  if not score:break
  # Body remains the fixed physical support. Choli is inside pallu:
  # don't push outward through the exterior fabric.
  if b:Q=proj(Q,F,E,bt,b,clear=.0018,spread=3)
  if p:
   m=np.zeros(len(Q))
   for j,k in p:m[list(F[j])]=1
   for _ in range(4):m=np.maximum(m,.7*lap(np.repeat(m[:,None],3,axis=1))[:,0])
   Q-=.15*(Q-V)*m[:,None]
  if ss:
   m=np.zeros(len(Q))
   for j,k in ss:m[list(F[j])+list(F[k])]=1
   for _ in range(2):m=np.maximum(m,.65*lap(np.repeat(m[:,None],3,axis=1))[:,0])
   Q+=.30*(lap(Q)-Q)*m[:,None]
 score,Q,after=best
 row={'frame':fr,'before':before,'after':after,'max_move_mm':float(np.linalg.norm(Q-V,axis=1).max()*1000),'pairs':['body','pallu','self']};rows.append(row);print(row,flush=True)
 np.savez_compressed(out.parent/(out.stem+f'_f{fr:03}.npz'),upper=Q.astype('f'))
out.write_text(json.dumps({'frames':rows,'scope':'native upper fit; rejects rather than hides residual intersections'},indent=2))
