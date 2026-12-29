"""Patch exact residual hem/foot and seam contacts on native sari caches.
Preserve authored topology, rig and the 49-frame foot-contact timing."""
import bpy,numpy as np,sys,pathlib,json,math,hashlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from contact_helpers import geom,tree,selfpairs,lapfun,proj
a=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(a[0]);dest=pathlib.Path(a[1]);s=bpy.context.scene
body=next(o for o in s.objects if o.type=='MESH'and('connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower())))
sari,choli=[next(o for o in s.objects if o.get('coherent_role')==k)for k in ('sari','choli')]
rows=[]
bad={r['frame'] for r in json.loads(pathlib.Path(a[2]).read_text())['frames'] if r['sari_body'] or r['sari_choli'] or r['sari_self']}
for f in sorted(bad):
 s.frame_set(f);bpy.context.view_layer.update();B,BF,_=geom(body);S,SF,SE=geom(sari);U,UF,_=geom(choli);bt,ut=tree(B,BF),tree(U,UF);FS=[set(x)for x in SF];lap=lapfun(SE,len(S))
 def count(Q):
  t=tree(Q,SF);p=[set(t.overlap(bt)),set(t.overlap(ut)),selfpairs(t,FS)];return [len(x)for x in p],p
 old,p=count(S);best=(sum(old),0.,S.copy(),old,None)
 if sum(old):
  if p[0] or p[1]:
   m=np.zeros(len(S));ids=sorted({v for pp in p[:2]for i,j in pp for v in SF[i]});m[ids]=1
   for _ in range(6):m=np.maximum(m,.72*lap(np.repeat(m[:,None],3,axis=1))[:,0])
   dirs=[(1,0,0),(.85,-.5,0),(.85,.5,0),(0,-1,0),(0,1,0),(0,0,1),(.8,0,.6),(.6,-.6,.5),(.6,.6,.5),(-1,0,0),(0,0,-1)]
   for di in dirs:
    u=np.array(di,float);u/=np.linalg.norm(u)
    for mm in (1,2,3,4,6,8,10,12,15,18,22):
     Q=S+m[:,None]*u[None,:]*(mm/1000);c,_=count(Q);score=sum(c)
     if (score,mm)<best[:2]:best=(score,mm,Q.copy(),c,[di,mm])
     if not score:break
    if not best[0] and best[1]<=4:break
  if best[0] and (p[0] or p[1]):
   # Larger geodesic support for toe/shin intersections, so the patch has
   # room to drape rather than fold around the contact triangle.
   for _ in range(10):m=np.maximum(m,.9*lap(np.repeat(m[:,None],3,axis=1))[:,0])
   pts=B[sorted({v for i,j in p[0] for v in BF[j]})] if p[0] else U[sorted({v for i,j in p[1] for v in UF[j]})]
   center=pts.mean(0);rad=S[ids].mean(0)-center
   rad[2]=0
   rad/=max(np.linalg.norm(rad),1e-8)
   more=[tuple(rad),tuple(-rad)]+[(math.cos(th),math.sin(th),z) for z in (0,.7,1.6,-.7) for th in np.arange(0,2*math.pi,math.pi/4)]
   for di in more:
    u=np.array(di,float);u/=max(np.linalg.norm(u),1e-8)
    for mm in (10,20,30,40,50,60):
     Q=S+m[:,None]*u[None,:]*(mm/1000);c,_=count(Q);score=sum(c)
     if (score,mm)<best[:2]:best=(score,mm,Q.copy(),c,[di,mm,'wide'])
     if not score:break
    if not best[0]:break
  # Actual seam self-intersection correction on residual native pairs.
  Q=best[2].copy()
  for i in range(45):
   c,p=count(Q);score=sum(c)
   if score<best[0]:best=(score,float(np.linalg.norm(Q-S,axis=1).max()*1000),Q.copy(),c,['local_relax',i])
   if not score:break
   for T,pp in zip((bt,ut),p[:2]):
    if pp:Q=proj(Q,SF,SE,T,pp,clear=.0035,spread=3)
   if p[2]:
    m=np.zeros(len(S))
    for j,k in p[2]:m[list(SF[j])+list(SF[k])]=1
    for _ in range(4):m=np.maximum(m,.65*lap(np.repeat(m[:,None],3,axis=1))[:,0])
    Q+=.27*(lap(Q)-Q)*m[:,None]
  if best[0]<sum(old):
   name='Basis'if f==1 else f'Native cloth pose {f:03}';sari.data.shape_keys.key_blocks[name].data.foreach_set('co',best[2].astype('f').ravel());sari.data.update()
  print('RESIDUAL',f,old,'->',best[3],best[4],flush=True)
 rows.append({'frame':f,'before':old,'after':best[3],'shift_mm':float(np.linalg.norm(best[2]-S,axis=1).max()*1000),'method':best[4]})
s.frame_set(1);bpy.context.view_layer.update();src=pathlib.Path(bpy.data.filepath);sha=hashlib.sha256(src.read_bytes()).hexdigest();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);assert hashlib.sha256(src.read_bytes()).hexdigest()==sha
out.write_text(json.dumps({'frames':rows,'scope':'native sari patch; exact foot timing preserved; actual reopened contact check follows'},indent=2))
