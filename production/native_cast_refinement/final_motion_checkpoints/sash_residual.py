import bpy,sys,pathlib,json,numpy as np,hashlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'))
from contact_helpers import geom,tree,selfpairs,lapfun
a=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(a[0]);s=bpy.context.scene
body=next(o for o in s.objects if o.type=='MESH'and'connected cc0 body'in o.name.lower());lower=next(o for o in s.objects if o.get('coherent_role')=='layer_0');torso=next(o for o in s.objects if 'continuous fitted torso' in o.name.lower() and not o.hide_render);sash=next(o for o in s.objects if o.get('coherent_role')=='waist_sash')
rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(sash);FS=[set(x)for x in F];lap=lapfun(E,len(V));ts=[tree(v,fs)for o in (body,lower,torso)for v,fs,e in [geom(o)]];C=V[:,:2].mean(0);rad=V[:,:2]-C;rad/=np.maximum(np.linalg.norm(rad,axis=1),1e-8)[:,None]
 def count(W):
  T=tree(W,F);p=[set(T.overlap(t))for t in ts]+[selfpairs(T,FS)];return [len(x)for x in p],p
 c,p=count(V);best=(sum(c),V.copy(),c);W=V.copy()
 for it in range(35):
  c,p=count(W)
  if sum(c)<best[0]:best=(sum(c),W.copy(),c)
  if not sum(c):break
  m=np.zeros(len(V))
  for pp in p[:3]:
   for i,j in pp:m[list(F[i])]=1
  for _ in range(4):m=np.maximum(m,.70*lap(np.repeat(m[:,None],3,axis=1))[:,0])
  W[:,:2]+=.0015*rad*m[:,None]
  if p[-1]:
   mm=np.zeros(len(V))
   for i,j in p[-1]:mm[list(F[i])+list(F[j])]=1.
   W+=.25*(lap(W)-W)*mm[:,None]
 _,W,cnt=best;rows.append({'frame':f,'after':cnt,'max_mm':float(np.linalg.norm(W-V,axis=1).max()*1000)});print(rows[-1],flush=True)
 name='Basis'if f==1 else f'Native cloth pose {f:03}';sash.data.shape_keys.key_blocks[name].data.foreach_set('co',W.astype('f').ravel())
sash.data.update();s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
bpy.ops.wm.open_mainfile(filepath=str(dest));s=bpy.context.scene;body=next(o for o in s.objects if o.type=='MESH'and'connected cc0 body'in o.name.lower());lower=next(o for o in s.objects if o.get('coherent_role')=='layer_0');torso=next(o for o in s.objects if 'continuous fitted torso' in o.name.lower() and not o.hide_render);sash=next(o for o in s.objects if o.get('coherent_role')=='waist_sash')
qa=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(sash);T=tree(V,F);ts=[tree(v,fs)for o in (body,lower,torso)for v,fs,e in [geom(o)]];cnt=[len(T.overlap(t))for t in ts]+[len(selfpairs(T,[set(x)for x in F]))];qa.append({'frame':f,'contacts':cnt});print('REOPEN',f,cnt,flush=True)
dest.with_suffix('.json').write_text(json.dumps({'result_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'frames':rows,'reopened':qa},indent=2))
