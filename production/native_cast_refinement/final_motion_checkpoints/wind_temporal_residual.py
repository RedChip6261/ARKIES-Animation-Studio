import bpy,numpy as np,sys,pathlib,json,hashlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from contact_helpers import geom,tree,selfpairs,proj,lapfun
a=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(a[0]);dest=pathlib.Path(a[1]);s=bpy.context.scene;arm=next(o for o in s.objects if o.type=='ARMATURE');pelvis=arm.pose.bones['pelvis']
body=next(o for o in s.objects if o.type=='MESH'and('connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower())))
lower=next(o for o in s.objects if o.get('coherent_role')=='lower'and not o.hide_render);outer=[o for o in s.objects if o.get('coherent_role','').startswith('outer')and not o.hide_render]
frames={}
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();p=np.array(arm.matrix_world@pelvis.head);V,F,E=geom(lower);frames[f]=(V-p,p)
FS=[set(x)for x in F];lap=lapfun(E,len(V));rows=[]
for f in (7,31):
 s.frame_set(f);bpy.context.view_layer.update();orig=frames[f][0]+frames[f][1];p=frames[f][1];Q=(frames[f-1][0]+frames[f+1][0])*.5+p
 B,BF,_=geom(body);bt=tree(B,BF);obs=[bt]+[tree(v,ff)for o in outer for v,ff,e in [geom(o)]]
 def count(W):
  t=tree(W,F);pairs=[set(t.overlap(T))for T in obs]+[selfpairs(t,FS)];return [len(z)for z in pairs],pairs
 initial,pairs=count(Q);print('initial',f,initial,flush=True);best=(sum(initial),Q.copy(),initial)
 for it in range(150):
  c,pairs=count(Q)
  if sum(c)<best[0]:best=(sum(c),Q.copy(),c)
  if not sum(c):break
  for T,pp in zip(obs,pairs[:-1]):
   if pp:Q=proj(Q,F,E,T,pp,clear=.0018,spread=4)
  if pairs[-1]:
   m=np.zeros(len(Q))
   for i,j in pairs[-1]:m[list(F[i])+list(F[j])]=1
   for _ in range(4):m=np.maximum(m,.72*lap(np.repeat(m[:,None],3,axis=1))[:,0])
   Q+=.28*(lap(Q)-Q)*m[:,None]
  if it%15==0:print('iter',f,it,c,flush=True)
 score,Q,c=best
 if not score:
  key=lower.data.shape_keys.key_blocks[f'Native cloth pose {f:03}'];key.data.foreach_set('co',Q.astype('f').ravel());lower.data.update()
 print('RESULT',f,initial,c,flush=True);rows.append({'frame':f,'initial':initial,'after':c})
s.frame_set(1);bpy.context.view_layer.update();src=pathlib.Path(bpy.data.filepath);sha=hashlib.sha256(src.read_bytes()).hexdigest();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);assert hashlib.sha256(src.read_bytes()).hexdigest()==sha
bpy.ops.wm.open_mainfile(filepath=str(dest));s=bpy.context.scene;body=next(o for o in s.objects if o.type=='MESH'and('connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower())));lower=next(o for o in s.objects if o.get('coherent_role')=='lower'and not o.hide_render);outer=[o for o in s.objects if o.get('coherent_role','').startswith('outer')and not o.hide_render]
after=[];last=None
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();B,BF,_=geom(body);V,F,E=geom(lower);bt=tree(B,BF);t=tree(V,F);c={'lower/body':len(t.overlap(bt)),'lower/self':len(selfpairs(t,[set(x)for x in F]))}
 for i,o in enumerate(outer):
  q,ff,e=geom(o);T=tree(q,ff);c[f'outer_{i}/body']=len(T.overlap(bt));c[f'outer_{i}/lower']=len(T.overlap(t));c[f'outer_{i}/self']=len(selfpairs(T,[set(x)for x in ff]))
 x=V-frames[f][1];r={'frame':f,'contacts':c}
 if last is not None:r['p99_mm']=float(np.percentile(np.linalg.norm(x-last,axis=1),99)*1000)
 last=x;after.append(r)
out.write_text(json.dumps({'patched':rows,'reopened':after,'scope':'two temporal outliers actual contact solve, independent full49 native reopen'},indent=2))
