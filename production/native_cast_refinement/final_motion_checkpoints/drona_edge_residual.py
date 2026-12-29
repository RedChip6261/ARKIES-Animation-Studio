import bpy,numpy as np,sys,pathlib,json,hashlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from contact_helpers import geom,tree,selfpairs,proj,lapfun
a=sys.argv[sys.argv.index('--')+1:];prior=pathlib.Path(a[0]);out=pathlib.Path(a[1]);dest=pathlib.Path(a[2]);s=bpy.context.scene
body=next(o for o in s.objects if o.type=='MESH'and('connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower())))
objs={o.get('coherent_role'):o for o in s.objects if o.get('coherent_role')and not o.hide_render};rows=[]
for old in json.load(open(prior))['reopened']:
 f=old['frame']
 if not sum(old['contacts'].values()):continue
 s.frame_set(f);bpy.context.view_layer.update();B,BF,_=geom(body);bt=tree(B,BF);D={k:geom(o)for k,o in objs.items()};T={k:tree(v,F)for k,(v,F,e)in D.items()};R=D['layer_2'][0].reshape(88,190,3)
 for k in ('edge_0','edge_1'):
  V,F,E=D[k];other='edge_1'if k=='edge_0'else 'edge_0';obs=[bt,T['layer_0'],T['layer_1'],T[other]];FS=[set(x)for x in F];lap=lapfun(E,len(V))
  def cnt(Q):
   t=tree(Q,F);p=[set(t.overlap(o))for o in obs]+[selfpairs(t,FS)];return [len(x)for x in p],p
  c,p=cnt(V)
  if not sum(c) or k=='edge_0'and c[3] and sum(c[:3])+c[4]==0:continue
  best=(sum(c),V.copy(),c)
  for direction in (1,-1):
   for mm in (1,2,3,4,5):
    W=V.copy();mask=np.zeros(len(V))
    for pp in p[:-1]:
     for i,j in pp:mask[list(F[i])]=1
    for _ in range(4):mask=np.maximum(mask,.7*lap(np.repeat(mask[:,None],3,axis=1))[:,0])
    r=V.reshape(88,7,3).mean(1)-R.mean(1);r[:,2]=0;r/=np.maximum(np.linalg.norm(r,axis=1)[:,None],1e-9);r=np.repeat(r,7,axis=0)
    W+=direction*mm*.001*r*mask[:,None]
    for it in range(15):
     c1,pp=cnt(W)
     if sum(c1)<best[0]:best=(sum(c1),W.copy(),c1)
     if not sum(c1):break
     for tt,ps in zip(obs,pp[:-1]):
      if ps:W=proj(W,F,E,tt,ps,clear=.0012,spread=2)
    if not best[0]:break
   if not best[0]:break
  n,W,c1=best
  if n<sum(c):
   name='Basis'if f==1 else f'Native cloth pose {f:03}';objs[k].data.shape_keys.key_blocks[name].data.foreach_set('co',W.astype('f').ravel());objs[k].data.update();D[k]=(W,F,E);T[k]=tree(W,F)
  rec={'frame':f,'edge':k,'before':c,'after':c1,'max_shift_mm':float(np.linalg.norm(W-V,axis=1).max()*1000)};rows.append(rec);print(rec,flush=True)
s.frame_set(1);bpy.context.view_layer.update();src=pathlib.Path(bpy.data.filepath);sha=hashlib.sha256(src.read_bytes()).hexdigest();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);assert hashlib.sha256(src.read_bytes()).hexdigest()==sha
bpy.ops.wm.open_mainfile(filepath=str(dest));s=bpy.context.scene;body=next(o for o in s.objects if o.type=='MESH'and('connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower())))
objs={o.get('coherent_role'):o for o in s.objects if o.get('coherent_role')and not o.hide_render};reopened=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();B,BF,_=geom(body);bt=tree(B,BF);D={n:geom(o)for n,o in objs.items()};T={n:tree(v,F)for n,(v,F,e)in D.items()};p={}
 for n,(v,F,e) in D.items():
  p[n+'/body']=len(T[n].overlap(bt));p[n+'/self']=len(selfpairs(T[n],[set(x)for x in F]))
  for m in D:
   if m>=n:continue
   if 'edge_'in n and m=='layer_2' or 'edge_'in m and n=='layer_2':continue
   p[n+'/'+m]=len(T[n].overlap(T[m]))
 Q=D['layer_2'][0].reshape(88,190,3);gaps={f'edge_{i}':float(np.max(np.linalg.norm(D[f'edge_{i}'][0].reshape(88,7,3).mean(1)-Q[:,j],axis=1))*1000)for i,j in enumerate((0,189))};r={'frame':f,'contacts':p,'seam_max_gap_mm':gaps};reopened.append(r);print('REOPEN',f,sum(p.values()),gaps,flush=True)
out.write_text(json.dumps({'patch':rows,'reopened':reopened,'scope':'actual native reopened gown and sewn edge contacts, excluding intentional edge-parent contact'},indent=2))
