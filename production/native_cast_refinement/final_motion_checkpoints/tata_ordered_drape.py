import bpy,numpy as np,sys,pathlib,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'));from contact_helpers import geom,tree,selfpairs,proj,lapfun
a=sys.argv[sys.argv.index('--')+1:];folder=pathlib.Path(a[0]);s=bpy.context.scene;body=next(o for o in s.objects if o.type=='MESH'and'integrated cc0 body'in o.name.lower());lower=next(o for o in s.objects if 'continuous axial quad skirt'in o.name.lower()and not o.hide_render);drape=next(o for o in s.objects if 'single continuous shoulder-to-back drape'in o.name.lower()and not o.hide_render)
rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();B,BF,_=geom(body);V,F,E=geom(drape);L,LF,_=geom(lower);p=folder/f'overlay_qa_f{f:03}.npz';cache=np.load(p);Q=cache['outer_0'].astype(float);low=cache['lower'];bt=tree(B,BF);lt=tree(low,LF);FS=[set(x)for x in F];lap=lapfun(E,len(V))
 def count(W):
  T=tree(W,F);p=[set(T.overlap(bt)),set(T.overlap(lt)),selfpairs(T,FS)];return list(map(len,p)),p
 old,pp=count(Q);best=(sum(old),Q.copy(),old);W=Q.copy()
 if sum(old):
  R=Q.reshape(258,73,3);C=R.mean(1);U=R[:,-1]-R[:,0];U/=np.maximum(np.linalg.norm(U,axis=1),1e-9)[:,None];raw=R-C[:,None,:];x=(raw*U[:,None,:]).sum(2);res=raw-x[:,:,None]*U[:,None,:]
  # Monotonic weft cross-sections; retain actual row center and endpoint widths,
  # remove only local folded width inversions and high-frequency surface folds.
  t=np.linspace(0,1,73);linear=x[:,:1]*(1-t)+x[:,-1:]*t;target=C[:,None,:]+linear[:,:,None]*U[:,None,:]+res*.28
  mask=np.zeros(len(Q))
  for i,j in pp[-1]:mask[list(F[i])+list(F[j])]=1
  M=mask.reshape(258,73)
  for k in range(6):M[1:-1]=np.maximum(M[1:-1],.76*np.maximum(M[:-2],M[2:]));M[:,1:-1]=np.maximum(M[:,1:-1],.76*np.maximum(M[:,:-2],M[:,2:]))
  for strength in (.4,.65,.9,1.):
   W=Q+(target.reshape(-1,3)-Q)*M.reshape(-1,1)*strength
   for it in range(30):
    c,pp=count(W)
    if sum(c)<best[0]:best=(sum(c),W.copy(),c)
    if not sum(c):break
    for T,pairs in zip((bt,lt),pp):
     if pairs:W=proj(W,F,E,T,pairs,clear=.003,spread=3)
    if pp[-1]:
     m=np.zeros(len(W))
     for i,j in pp[-1]:m[list(F[i])+list(F[j])]=1
     for _ in range(3):m=np.maximum(m,.65*lap(np.repeat(m[:,None],3,axis=1))[:,0])
     W+=.35*(lap(W)-W)*m[:,None]
   if not best[0]:break
 _,W,after=best;rows.append({'frame':f,'before':old,'after':after,'max_move_mm':float(np.linalg.norm(W-Q,axis=1).max()*1000)});print(rows[-1],flush=True)
 np.savez_compressed(p,lower=low,outer_0=W.astype('f'))
(folder/'ordered_drape_qa.json').write_text(json.dumps({'frames':rows},indent=2))
