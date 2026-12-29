import bpy,numpy as np,sys,pathlib,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'));from contact_helpers import geom,tree,selfpairs,lapfun
a=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(a[0]);out=pathlib.Path(a[1]);s=bpy.context.scene;tie=next(o for o in s.objects if o.get('coherent_role')=='tie')
for f in (20,21,22,44,45,46):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(tie);FS=[set(x)for x in F];lap=lapfun(E,len(V));W=V.copy();old=selfpairs(tree(V,F),FS)
 for it in range(40):
  p=selfpairs(tree(W,F),FS)
  if not p:break
  m=np.zeros(len(W))
  for i,j in p:m[list(F[i])+list(F[j])]=1
  for _ in range(2):m=np.maximum(m,.7*lap(np.repeat(m[:,None],3,axis=1))[:,0])
  m[:11]=0;m[-11:]=0;W+=.4*(lap(W)-W)*m[:,None]
 name=f'Native cloth pose {f:03}';tie.data.shape_keys.key_blocks[name].data.foreach_set('co',W.astype('f').ravel());tie.data.update();print(f,len(old),len(selfpairs(tree(W,F),FS)),float(np.linalg.norm(W-V,axis=1).max()*1000),flush=True)
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
bpy.ops.wm.open_mainfile(filepath=str(dest));s=bpy.context.scene;tie=next(o for o in s.objects if o.get('coherent_role')=='tie');lower=next(o for o in s.objects if o.get('coherent_role')=='lower');drape=next(o for o in s.objects if o.get('coherent_role')=='outer_0');body=next(o for o in s.objects if o.type=='MESH'and'integrated cc0 body'in o.name.lower());rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();B,BF,_=geom(body);L,LF,_=geom(lower);D,DF,_=geom(drape);V,F,E=geom(tie);bt=tree(B,BF);lt=tree(L,LF);dt=tree(D,DF);tt=tree(V,F);p={'lower/body':len(lt.overlap(bt)),'lower/self':len(selfpairs(lt,[set(x)for x in LF])),'drape/body':len(dt.overlap(bt)),'drape/self':len(selfpairs(dt,[set(x)for x in DF])),'drape/lower':len(dt.overlap(lt)),'tie/body':len(tt.overlap(bt)),'tie/lower':len(tt.overlap(lt)),'tie/self':len(selfpairs(tt,[set(x)for x in F]))};rows.append({'frame':f,'contacts':p});print('REOPEN',rows[-1],flush=True)
out.write_text(json.dumps({'frames':rows,'scope':'actual lower+outer+tie; intended bag/drape seam excluded, anchor centers preserved'},indent=2))
