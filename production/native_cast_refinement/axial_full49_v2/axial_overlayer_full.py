"""Actual robe support and outer sash/drape fitting; separate residual diagnostics."""
import bpy,numpy as np,sys,pathlib,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from contact_helpers import geom,tree,selfpairs,proj,lapfun
a=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(a[0]);s=bpy.context.scene;objs=[o for o in s.objects if o.type=='MESH'and not o.hide_render]
body=next(o for o in objs if 'connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower()))
lower=next(o for o in objs if 'single lower robe circumference'in o.name.lower()or'continuous axial quad skirt'in o.name.lower())
outer=[o for o in objs if o!=lower and any(x in o.name.lower()for x in ('woven continuous sash','single continuous shoulder-to-back drape','continuous shoulder and rear fabric','fitted cloth belt'))]
print('outer',[o.name for o in outer],flush=True);rows=[]
for f in ([int(x) for x in a[1].split(',')] if len(a)>1 else range(1,50)):
 s.frame_set(f);bpy.context.view_layer.update();B,BF,_=geom(body);S,SF,SE=geom(lower);Q=np.load(out.parent/('hull_qa_f%03d.npz'%f))['lower'].astype(float);bt=tree(B,BF);st=tree(Q,SF)
 row={'frame':f,'lower_body':len(st.overlap(bt)),'lower_self':len(selfpairs(st,[set(x)for x in SF])),'outer':{}}
 cache={'lower':Q.astype('f')}
 for o in outer:
  V,F,E=geom(o);FS=[set(x)for x in F];lap=lapfun(E,len(V));h=(V[:,2]-V[:,2].min())/max(np.ptp(V[:,2]),1e-6)
  mob=np.ones(len(V)) if 'sash' in o.name.lower()or'belt'in o.name.lower()else 1-.9*np.clip((h-.72)/.28,0,1)**2
  def count(X):
   t=tree(X,F);p=[set(t.overlap(bt)),set(t.overlap(st)),selfpairs(t,FS)];return [len(x)for x in p],p
  c,p=count(V);W=V.copy();best=(sum(c),W.copy(),c)
  for i in range(35):
   c0,p=count(W)
   if sum(c0)<best[0]:best=(sum(c0),W.copy(),c0)
   if not sum(c0):break
   for T,pp in zip((bt,st),p[:2]):
    if pp:W+=(proj(W,F,E,T,pp,clear=.003,spread=4)-W)*mob[:,None]
   if p[2]:
    m=np.zeros(len(W))
    for j,k in p[2]:m[list(F[j])+list(F[k])]=1
    for _ in range(3):m=np.maximum(m,.60*lap(np.repeat(m[:,None],3,axis=1))[:,0])
    W+=.16*(lap(W)-W)*m[:,None]*mob[:,None]
  sc,W,after=best
  row['outer'][o.name]={'before':c,'after':after,'order':['body','lower','self'],'max_shift_mm':float(np.linalg.norm(W-V,axis=1).max()*1000)}
  cache['outer_'+str(outer.index(o))]=W.astype('f')
 print(row,flush=True);rows.append(row);np.savez_compressed(out.parent/(out.stem+f'_f{f:03}.npz'),**cache)
out.write_text(json.dumps({'frames':rows,'outer_names':[o.name for o in outer],'scope':'scoped 9 native poses; no final appearance approval'},indent=2))
