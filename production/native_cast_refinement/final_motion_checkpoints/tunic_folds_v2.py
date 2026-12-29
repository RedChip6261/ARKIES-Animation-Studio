import bpy,numpy as np,sys,pathlib,json,hashlib,math
from mathutils import Vector
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'))
from contact_helpers import geom,tree,selfpairs,lapfun,proj
a=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(a[0]);s=bpy.context.scene
body=next(o for o in s.objects if 'integrated cc0 body'in o.name.lower() and o.type=='MESH');pants=next(o for o in s.objects if o.get('coherent_role')=='layer_0');tunic=next(o for o in s.objects if o.get('coherent_role')=='layer_1');hem=next(o for o in s.objects if o.get('coherent_role')=='hem')
s.frame_set(1);bpy.context.view_layer.update();V,F,E=geom(tunic);H,HF,HE=geom(hem);assert len(V)==2592 and len(H)==1344
R=V.reshape(27,96,3);spec=[]
for off in (0,672):
 pp=H[off:off+672].reshape(96,7,3);c=pp.mean(1);choices=[]
 for j in (0,1,2,3):
  for inds in (np.arange(96),np.arange(95,-1,-1)):
   for k in range(96):
    idx=np.roll(inds,k);score=np.linalg.norm(c-R[j,idx],axis=1).mean();choices.append((score,j,idx))
 score,j,idx=min(choices,key=lambda z:z[0]);spec.append((off,j,idx));print('hem binding',j,score*1000,flush=True)
rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(tunic);H,HF,HE=geom(hem);R=V.reshape(27,96,3);C=R[:,:,:2].mean(1);D=R[:,:,:2]-C[:,None,:];r=np.linalg.norm(D,axis=2);U=D/np.maximum(r,1e-9)[:,:,None];Z=R[:,:,2].copy()
 # Smooth actual radius only, preserving all original angular stations and silhouette.
 # Low-frequency long woven folds are phase-stable across the motion cycle.
 S=r.copy()
 for _ in range(10):
  S=.60*S+.20*np.roll(S,1,1)+.20*np.roll(S,-1,1)
  S[1:-1]=.58*S[1:-1]+.21*S[:-2]+.21*S[2:]
 t=np.linspace(0,1,27);ang=np.arange(96)*2*math.pi/96
 # Asymmetric, tapering long pleats; crest locations fixed to the fabric's native azimuth.
 ridge=(.5+.5*np.cos(7*ang+.43*np.sin(3*ang)))**5
 ridge2=(.5+.5*np.cos(5*ang-.6))**7
 fold=(.0110*ridge+.0040*ridge2)[None,:]*((1-t)**.7)[:,None]
 # Keep the waist seam, maintain lower outline and avoid pinching.
 fade=np.clip((1-t)*5,0,1)[:,None];rad=r+(np.maximum(S,r-.006)-r)*fade*.95+fold*fade
 target=np.concatenate((C[:,None,:]+rad[:,:,None]*U,Z[:,:,None]),axis=2).reshape(-1,3)
 B,BF,_=geom(body);P,PF,_=geom(pants);obs=[tree(B,BF),tree(P,PF)];FS=[set(x)for x in F];HFS=[set(x)for x in HF];lap=lapfun(E,len(V))
 def count(W,HH):
  T=tree(W,F);T2=tree(HH,HF);p=[set(T.overlap(t))for t in obs]+[selfpairs(T,FS)];c=[len(x)for x in p]+[len(T2.overlap(t))for t in obs]+[len(selfpairs(T2,HFS))];return c,p
 def attached(W):
  D=(W-V).reshape(27,96,3);HH=H.copy()
  for off,j,idx in spec:HH[off:off+672]+=np.repeat(D[j,idx],7,axis=0)
  return HH
 best=(0,V.copy(),H.copy(),[0]*6,0.)
 for strength in (1.,.75,.5,.3):
  W=V+(target-V)*strength
  for it in range(12):
   HH=attached(W);c,p=count(W,HH)
   if not sum(c):
    best=(1,W,HH,c,strength);break
   for T,pp in zip(obs,p[:2]):
    if pp:W=proj(W,F,E,T,pp,clear=.002,spread=3)
   if p[-1]:
    m=np.zeros(len(W))
    for i,j in p[-1]:m[list(F[i])+list(F[j])]=1
    for _ in range(2):m=np.maximum(m,.6*lap(np.repeat(m[:,None],3,axis=1))[:,0])
    W+=.25*(lap(W)-W)*m[:,None]
  if best[0]:break
 _,W,HH,c,strength=best
 for o,Q in ((tunic,W),(hem,HH)):
  k=o.data.shape_keys.key_blocks['Basis'if f==1 else f'Native cloth pose {f:03}'];k.data.foreach_set('co',Q.astype('f').ravel());o.data.update()
 rows.append({'frame':f,'strength':strength,'after':c,'max_move_mm':float(np.linalg.norm(W-V,axis=1).max()*1000),'mean_move_mm':float(np.linalg.norm(W-V,axis=1).mean()*1000)});print(rows[-1],flush=True)
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
bpy.ops.wm.open_mainfile(filepath=str(dest));s=bpy.context.scene;body=next(o for o in s.objects if 'integrated cc0 body'in o.name.lower() and o.type=='MESH');pants=next(o for o in s.objects if o.get('coherent_role')=='layer_0');tunic=next(o for o in s.objects if o.get('coherent_role')=='layer_1');hem=next(o for o in s.objects if o.get('coherent_role')=='hem');qa=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();B,BF,_=geom(body);P,PF,_=geom(pants);bt=tree(B,BF);pt=tree(P,PF);c={}
 for n,o in [('tunic',tunic),('hem',hem)]:
  V,F,E=geom(o);T=tree(V,F);c[n]=[len(T.overlap(bt)),len(T.overlap(pt)),len(selfpairs(T,[set(x)for x in F]))]
 qa.append({'frame':f,'contacts':c});print('REOPEN',f,c,flush=True)
dest.with_suffix('.json').write_text(json.dumps({'native_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'frames':rows,'reopened':qa,'scope':'actual longitudinal pleats on tunic, original gold hem attached; body/pants/self, sewn interface excluded'},indent=2))
