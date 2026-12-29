import bpy,numpy as np,sys,pathlib,json,math
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from contact_helpers import geom,tree,selfpairs,lapfun,proj
a=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(a[0]);s=bpy.context.scene
body=next(o for o in s.objects if o.type=='MESH'and('connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower())))
sari,choli=[next(o for o in s.objects if o.get('coherent_role')==k)for k in ('sari','choli')]
from mathutils import Vector
def smooth(v):v=np.clip(v,0,1);return v*v*(3-2*v)
rows=[]
for f in [1,20,44]:
 s.frame_set(f);bpy.context.view_layer.update();B,BF,_=geom(body);S,SF,SE=geom(sari);U,UF,_=geom(choli);bt,ut=tree(B,BF),tree(U,UF);FS=[set(x)for x in SF];lap=lapfun(SE,len(S))
 def count(Q):
  t=tree(Q,SF);p=[set(t.overlap(bt)),set(t.overlap(ut)),selfpairs(t,FS)];return [len(x)for x in p],p
 P=S[14688:].reshape(257,73,3);Q=S.copy();Qp=Q[14688:].reshape(257,73,3);center=P.mean(1)
 # The sewn waist join remains undisturbed. Increase physical cloth width
 # across the chest and upper back, rather than adding a second pasted-on strip.
 i=np.arange(257);g=smooth((i-6)/28)*smooth((120-i)/35)
 h=smooth((i-145)/24)*smooth((257-i)/23)
 factor=1+.42*g+.18*h
 Qp[:]=center[:,None,:]+(P-center[:,None,:])*factor[:,None,None]
 # Shape the broad front drape into a continuous fabric band. Preserve
 # the local three-dimensional weave (depth) but smooth the x-z silhouette
 # over the longitudinal and cross-width axes. The shoulder and sewn join
 # remain anchored instead of spreading the actual neckline.
 band=P[:121][:,:,[0,2]].copy();mid=band.mean(1);span=band[:,-1]-band[:,0]
 width=np.linalg.norm(span,axis=1)*factor[:121]
 v=span/np.maximum(np.linalg.norm(span,axis=1)[:,None],1e-9)
 for _ in range(32):
  mid[1:-1]=.52*mid[1:-1]+.24*mid[:-2]+.24*mid[2:]
  width[1:-1]=.52*width[1:-1]+.24*width[:-2]+.24*width[2:]
  v[1:-1]=.52*v[1:-1]+.24*v[:-2]+.24*v[2:]
 v/=np.maximum(np.linalg.norm(v,axis=1)[:,None],1e-9)
 u=np.linspace(-.5,.5,73)
 regular=mid[:,None,:]+(u[None,:,None]*width[:,None,None])*v[:,None,:]
 strength=(.8*smooth((i[:121]-8)/22)*smooth((108-i[:121])/24))[:,None,None]
 regular=Qp[:121][:,:,[0,2]]*(1-strength)+regular*strength
 Qp[:121,:,0]=regular[:,:,0];Qp[:121,:,2]=regular[:,:,1]
 # Follow the actual torso silhouette continuously. The original front
 # faces -Y; ray projection locates outer garment/body support across chest.
 for row in range(10,120):
  for j in range(73):
   pos=Qp[row,j];hits=[]
   for T in (bt,ut):
    hit,no,k,d=T.ray_cast(Vector((pos[0],-.55,pos[2])),Vector((0,1,0)),1.1)
    if hit is not None:hits.append(hit.y)
   if hits:
    desired=min(hits)-.009
    Qp[row,j,1]=min(Qp[row,j,1],desired)
 # Smooth depth but never pull fabric inside the actual body. Only the
 # widened fabric, not skin or blouse, can move.
 best=(1e9,Q.copy(),None)
 for it in range(60):
  c,p=count(Q);score=sum(c)
  if score<best[0]:best=(score,Q.copy(),c)
  if not score:break
  for T,pp in zip((bt,ut),p[:2]):
   if pp:
    R=proj(Q,SF,SE,T,pp,clear=.004,spread=4)
    Q[14688:]=R[14688:]
  if p[2]:
   m=np.zeros(len(S))
   for j,k in p[2]:m[list(SF[j])+list(SF[k])]=1
   m[:14688]=0
   for _ in range(3):m=np.maximum(m,.65*lap(np.repeat(m[:,None],3,axis=1))[:,0])
   m[:14688+7*73]=0
   Q+=.22*(lap(Q)-Q)*m[:,None]
 print('TRIAL',f,best[2],float(np.max(np.linalg.norm(best[1]-S,axis=1))*1000),flush=True)
 np.savez_compressed(out.parent/f'wide_f{f:03}.npz',sari=best[1].astype('f'))
 rows.append({'frame':f,'after':best[2],'max_shift_mm':float(np.max(np.linalg.norm(best[1]-S,axis=1))*1000)})
out.write_text(json.dumps({'rows':rows,'scope':'art trial; preserve sewn junction, torso support, no source mutation'},indent=2))
