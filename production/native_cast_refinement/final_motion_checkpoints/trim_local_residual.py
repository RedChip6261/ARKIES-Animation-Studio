import bpy,sys,pathlib,json,numpy as np,hashlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'));from contact_helpers import geom,tree,selfpairs
a=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(a[0]);s=bpy.context.scene;tr=next(o for o in s.objects if o.get('coherent_role')=='collar_cuff_trim');body=next(o for o in s.objects if 'integrated cc0 body'in o.name.lower() and o.type=='MESH');rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(tr);B,BF,_=geom(body);bt=tree(B,BF);FS=[set(x)for x in F];P=V.reshape(-1,8,3);C=P.mean(1);W=V.copy()
 for scale in (.8,.60,.40,.25,.12):
  M=np.ones(len(P))
  for i in range(12,20):M[i]=1-(1-scale)*max(0.,1-abs(i-15.5)/4.5)
  q=(C[:,None,:]+(P-C[:,None,:])*M[:,None,None]).reshape(-1,3);T=tree(q,F);c=[len(T.overlap(bt)),len(selfpairs(T,FS))]
  if not sum(c):W=q;break
 T=tree(W,F);cnt=[len(T.overlap(bt)),len(selfpairs(T,FS))];rows.append({'frame':f,'contacts':cnt,'max_move_mm':float(np.linalg.norm(W-V,axis=1).max()*1000)});print(rows[-1],flush=True)
 k=tr.data.shape_keys.key_blocks['Basis' if f==1 else f'Native cloth pose {f:03}'];k.data.foreach_set('co',W.astype('f').ravel())
tr.data.update();s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
bpy.ops.wm.open_mainfile(filepath=str(dest));s=bpy.context.scene;tr=next(o for o in s.objects if o.get('coherent_role')=='collar_cuff_trim');body=next(o for o in s.objects if 'integrated cc0 body'in o.name.lower() and o.type=='MESH');qa=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(tr);B,BF,_=geom(body);T=tree(V,F);cnt=[len(T.overlap(tree(B,BF))),len(selfpairs(T,[set(x)for x in F]))];qa.append({'frame':f,'contacts':cnt});print('REOPEN',f,cnt,flush=True)
dest.with_suffix('.json').write_text(json.dumps({'native_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'frames':rows,'reopened':qa},indent=2))
