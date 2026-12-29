import bpy,numpy as np,sys,pathlib,json,hashlib,math
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'));from contact_helpers import geom,tree,selfpairs
a=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(a[0]);s=bpy.context.scene
def objects():
 s=bpy.context.scene;return s,next(o for o in s.objects if 'integrated cc0 body' in o.name.lower()),next(o for o in s.objects if o.get('coherent_role')=='layer_0'),next(o for o in s.objects if o.get('coherent_role')=='layer_1'),next(o for o in s.objects if o.get('coherent_role')=='hem')
s,b,p,t,h=objects();s.frame_set(1);bpy.context.view_layer.update();V,F,E=geom(h);T,TF,TE=geom(t);assert len(V)==1344 and len(T)==2592
R=T.reshape(27,96,3);spec=[]
for off in (0,672):
 q=V[off:off+672].reshape(96,7,3);c=q.mean(1);choices=[]
 for j in range(4):
  for ids in (np.arange(96),np.arange(95,-1,-1)):
   for k in range(96):
    ix=np.roll(ids,k);choices.append((np.linalg.norm(c-R[j,ix],axis=1).mean(),j,ix))
 score,j,ids=min(choices,key=lambda q:q[0]);spec.append((off,j,ids,float(np.median(np.linalg.norm(q-c[:,None,:],axis=2)))));print('binding',j,score*1000,flush=True)
rows=[];FS=[set(x)for x in F];A=np.arange(7)*2*np.pi/7
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(h);T,TF,TE=geom(t);R=T.reshape(27,96,3)
 obs=[tree(q,fs)for o in (b,p) for q,fs,e in [geom(o)]];old=tree(V,F);before=[len(old.overlap(x))for x in obs]+[len(selfpairs(old,FS))]
 best=None
 for fac in (1.,.75,.5,.35,.22,.12):
  W=V.copy()
  for off,j,ids,rad0 in spec:
   raw=V[off:off+672].reshape(96,7,3);c=raw.mean(1);center=c.mean(0);n=c-center;n[:,2]=0;tan=np.roll(c,-1,axis=0)-np.roll(c,1,axis=0);tan/=np.maximum(np.linalg.norm(tan,axis=1),1e-9)[:,None];n-=np.sum(n*tan,axis=1)[:,None]*tan;n/=np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None];sec=np.cross(tan,n)
   span=np.minimum(np.linalg.norm(np.roll(c,-1,axis=0)-c,axis=1),np.linalg.norm(np.roll(c,1,axis=0)-c,axis=1));rr=np.minimum(rad0,.20*span)*fac;rr=np.maximum(rr,.00013);cc=c
   W[off:off+672]=(cc[:,None,:]+rr[:,None,None]*(np.cos(A)[None,:,None]*n[:,None,:]+np.sin(A)[None,:,None]*sec[:,None,:])).reshape(-1,3)
  tr=tree(W,F);counts=[len(tr.overlap(x))for x in obs]+[len(selfpairs(tr,FS))]
  if best is None or sum(counts)<sum(best[0]):best=(counts,W,fac)
  if sum(counts)==0:break
 cnt,W,fac=best;k=h.data.shape_keys.key_blocks[0 if f==1 else f-1];k.data.foreach_set('co',W.astype('f').ravel());h.data.update()
 rows.append({'frame':f,'before':before,'after':cnt,'radius_scale':fac,'max_move_mm':float(np.linalg.norm(W-V,axis=1).max()*1000)});print(rows[-1],flush=True)
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);bpy.ops.wm.open_mainfile(filepath=str(dest));s,b,p,t,h=objects();qa=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(h);tr=tree(V,F);obs=[tree(q,fs)for o in (b,p) for q,fs,e in [geom(o)]];counts=[len(tr.overlap(x))for x in obs]+[len(selfpairs(tr,[set(x)for x in F]))];qa.append({'frame':f,'contacts':counts});print('REOPEN',f,counts,flush=True)
dest.with_suffix('.json').write_text(json.dumps({'native_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'frames':rows,'reopened':qa,'scope':'actual native hem centers retained and cross-sections reconstructed, body/pants/full self; sewn tunic interface excluded'},indent=2))
