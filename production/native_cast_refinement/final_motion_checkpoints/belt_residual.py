import bpy,numpy as np,sys,pathlib,json,hashlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'));from contact_helpers import geom,tree,selfpairs
a=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(a[0]);s=bpy.context.scene
def objects():
 s=bpy.context.scene;body=next(o for o in s.objects if o.type=='MESH'and'integrated cc0 body'in o.name.lower());top=next(o for o in s.objects if o.type=='MESH'and'smoothly tailored collar and sleeves'in o.name.lower());tunic=next(o for o in s.objects if o.get('coherent_role')=='layer_1');lower=next(o for o in s.objects if o.get('coherent_role')=='layer_0');panel=next((o for o in s.objects if o.get('coherent_role')=='supported_rear_panel'),None);belt=next(o for o in s.objects if o.get('coherent_role')=='supported_cloth_belt');edge=next(o for o in s.objects if o.get('coherent_role')=='supported_belt_edging');return s,[body,top,tunic,lower]+([panel]if panel else []),belt,edge
s,obs,belt,edge=objects();s.frame_set(1);bpy.context.view_layer.update();V,F,E=geom(belt);H,HF,HE=geom(edge);R=V.reshape(9,96,3);maps=[]
for off in (0,672):
 c=H[off:off+672].reshape(96,7,3).mean(1);choices=[]
 for j in (0,8):
  for ids in (np.arange(96),np.arange(95,-1,-1)):
   for k in range(96):
    idx=np.roll(ids,k);choices.append((np.linalg.norm(c-R[j,idx],axis=1).mean(),j,idx))
 score,j,idx=min(choices,key=lambda q:q[0]);maps.append((off,j,idx))
rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(belt);H,HF,HE=geom(edge);R=V.reshape(9,96,3);C=R[:,:,:2].mean((0,1));rad=R[:,:,:2]-C;rad/=np.maximum(np.linalg.norm(rad,axis=2),1e-8)[:,:,None];ts=[tree(q,fs)for o in obs for q,fs,e in [geom(o)]]
 def count(W,HH):
  cc=[];pp=[]
  for q,fs in [(W,F),(HH,HF)]:
   T=tree(q,fs);p=[set(T.overlap(t))for t in ts]+[selfpairs(T,[set(x)for x in fs])];pp.append(p);cc.append(list(map(len,p)))
  return sum(sum(c)for c in cc),cc,pp
 W=V.copy();HH=H.copy();n,c,p=count(W,HH);before=c;best=(n,W.copy(),HH.copy(),c)
 for it in range(24):
  n,c,p=count(W,HH)
  if n<best[0]:best=(n,W.copy(),HH.copy(),c)
  if not n:break
  mask=np.zeros((9,96))
  for pp in p[0][:-1]:
   for x,y in pp:
    for i in F[x]:mask[i//96,i%96]=1
  for pp in p[1][:-1]:
   for x,y in pp:
    for i in HF[x]:
     k=0 if i<672 else 1;off,j,idx=maps[k];mask[j,idx[(i-off)//7]]=1
  for _ in range(3):
   mask=np.maximum(mask,.68*np.maximum(np.roll(mask,1,1),np.roll(mask,-1,1)));mask[1:-1]=np.maximum(mask[1:-1],.70*np.maximum(mask[:-2],mask[2:]))
  delta=np.zeros_like(R);delta[:,:,:2]=rad*mask[:,:,None]*.0014;W+=delta.reshape(-1,3)
  for off,j,idx in maps:HH[off:off+672]+=np.repeat(delta[j,idx],7,axis=0)
 _,W,HH,cnt=best
 for o,Q in [(belt,W),(edge,HH)]:
  k=o.data.shape_keys.key_blocks['Basis'if f==1 else f'Native cloth pose {f:03}'];k.data.foreach_set('co',Q.astype('f').ravel());o.data.update()
 rows.append({'frame':f,'before':before,'after':cnt,'max_move_mm':float(np.linalg.norm(W-V,axis=1).max()*1000)});print(rows[-1],flush=True)
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);bpy.ops.wm.open_mainfile(filepath=str(dest));s,obs,belt,edge=objects();qa=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();ts=[tree(q,fs)for o in obs for q,fs,e in [geom(o)]];c={}
 for name,o in [('belt',belt),('edging',edge)]:
  V,F,E=geom(o);T=tree(V,F);c[name]=[len(T.overlap(t))for t in ts]+[len(selfpairs(T,[set(x)for x in F]))]
 qa.append({'frame':f,'contacts':c});print('REOPEN',f,c,flush=True)
dest.with_suffix('.json').write_text(json.dumps({'native_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'frames':rows,'reopened':qa},indent=2))
