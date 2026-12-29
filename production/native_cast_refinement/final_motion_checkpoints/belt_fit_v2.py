import bpy,numpy as np,sys,pathlib,json,hashlib,math
from mathutils import Vector,Matrix
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'))
from contact_helpers import geom,tree,selfpairs,lapfun
a=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(a[0]);s=bpy.context.scene
body=next(o for o in s.objects if o.type=='MESH'and'integrated cc0 body'in o.name.lower());top=next(o for o in s.objects if o.type=='MESH'and'smoothly tailored collar and sleeves'in o.name.lower());tunic=next(o for o in s.objects if o.get('coherent_role')=='layer_1');lower=next(o for o in s.objects if o.get('coherent_role')=='layer_0')
panel=next((o for o in s.objects if o.get('coherent_role')=='supported_rear_panel'),None)
belt=next(o for o in s.objects if 'fitted cloth belt'in o.name and not o.hide_render);edge=next(o for o in s.objects if 'belt woven edging'in o.name and not o.hide_render)
s.frame_set(1);bpy.context.view_layer.update()
meshes=[bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()),preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get())for o in (belt,edge)]
BV,BF,BE=geom(belt);V,F,E=geom(edge);assert len(BV)==864 and len(V)==1344
R=BV.reshape(9,96,3);spec=[]
for off in (0,672):
 old=V[off:off+672].reshape(96,7,3);C=old.mean(1);choices=[]
 for j in (0,8):
  for inv in (False,True):
   ids=np.arange(96)[::-1] if inv else np.arange(96)
   for k in range(96):
    idx=np.roll(ids,k);dist=np.linalg.norm(C-R[j,idx],axis=1).mean();choices.append((dist,j,idx))
 score,j,idx=min(choices,key=lambda z:z[0]);spec.append((off,j,idx,float(np.median(np.linalg.norm(old-C[:,None,:],axis=2)))));print('binding',off,j,score*1000,flush=True)
rows=[];frames=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();BV,BF,BE=geom(belt);V,F,E=geom(edge);R=BV.reshape(9,96,3);C=np.median(R[:,:,:2].reshape(-1,2),axis=0);D=R[:,:,:2]-C;theta=np.arctan2(D[:,:,1],D[:,:,0]);sign=np.sign(np.median(np.angle(np.exp(1j*(np.roll(theta,-1,1)-theta)))));k=np.arange(96)*sign*2*np.pi/96;phase=np.angle(np.mean(np.exp(1j*(theta-k[None,:]))));angle=k+phase;U=np.stack((np.cos(angle),np.sin(angle)),1)
 z=R[:,:,2].mean(1);zz=np.linspace(z[0],z[-1],9)[:,None]+.3*(R[:,:,2]-z[:,None])
 for j in range(1,9):
  zz[j]=np.maximum(zz[j],zz[j-1]+.0004) if z[-1]>z[0] else np.minimum(zz[j],zz[j-1]-.0004)
 obs=[body,top,tunic,lower]+([panel]if panel else []);ts=[tree(q,fs)for o in obs for q,fs,e in [geom(o)]]
 # Filter arms from ray support surfaces; still test contact against full original skin/garment.
 support_ts=[]
 for o in obs:
  q,fs,e=geom(o)
  if o in (body,top):
   group={g.index:g.name.lower()for g in o.vertex_groups}
   isarm=np.array([sum(w.weight for w in v.groups if any(x in group.get(w.group,'')for x in ('arm','hand','finger','wrist','clavicle','shoulder')))>0.35 for v in o.data.vertices])
   ff=[face for face in fs if not any(isarm[i]for i in face)]
   support_ts.append(tree(q,ff))
  else:support_ts.append(tree(q,fs))
 raw=(D*U[None,:,:]).sum(2)
 for _ in range(3):raw=.60*raw+.20*np.roll(raw,1,1)+.20*np.roll(raw,-1,1)
 support=np.zeros((9,96))
 for j in range(9):
  for i,u in enumerate(U):
   localrad=max(.025,float(np.linalg.norm(D[j,i])));reach=localrad+.052;org=Vector((C[0]+u[0]*reach,C[1]+u[1]*reach,zz[j,i]));direction=Vector((-u[0],-u[1],0));hit=[T.ray_cast(org,direction,reach)[0]for T in support_ts];support[j,i]=max([np.dot(np.array(h)[:2]-C,u)for h in hit if h is not None]or[0])
 old=tree(BV,BF);before=[len(old.overlap(t))for t in ts]+[len(selfpairs(old,[set(x)for x in BF]))]
 best=(10**9,None,None,None)
 for clear in (.0045,.006,.009,.012):
  rr=np.where(support>.04,np.maximum(np.minimum(raw,support+.009),support+clear),raw)
  for _ in range(4):
   sr=.60*rr+.20*np.roll(rr,1,1)+.20*np.roll(rr,-1,1);sr[1:-1]=.7*sr[1:-1]+.15*sr[:-2]+.15*sr[2:];rr=np.maximum(sr,support+clear)
  W=np.concatenate((C+rr[:,:,None]*U[None,:,:],zz[:,:,None]),2).reshape(-1,3);T=tree(W,BF);cnt=[len(T.overlap(t))for t in ts]+[len(selfpairs(T,[set(x)for x in BF]))]
  if sum(cnt)<best[0]:best=(sum(cnt),W,cnt,clear)
  if not sum(cnt):break
 _,W,cnt,clear=best
 Q=W.reshape(9,96,3);TR=V.copy();trqa=[]
 for off,j,idx,r0 in spec:
  c=Q[j,idx];tan=np.roll(c,-1,axis=0)-np.roll(c,1,axis=0);tan/=np.maximum(np.linalg.norm(tan,axis=1),1e-8)[:,None];n=np.c_[c[:,:2]-C,np.zeros(96)];n-=np.sum(n*tan,axis=1)[:,None]*tan;n/=np.maximum(np.linalg.norm(n,axis=1),1e-8)[:,None];sec=np.cross(tan,n);span=np.linalg.norm(np.roll(c,-1,axis=0)-c,axis=1);rad=np.minimum(r0,.3*span);ang=np.arange(7)*2*math.pi/7
  # Center of thread is sewn to outer belt edge, slightly outward of backing.
  cc=c+n*(rad*.40)[:,None];tr=cc[:,None,:]+rad[:,None,None]*(np.cos(ang)[None,:,None]*n[:,None,:]+np.sin(ang)[None,:,None]*sec[:,None,:]);TR[off:off+672]=tr.reshape(-1,3)
  ff=[x for x in F if min(x)>=off and max(x)<off+672];TT=tree(TR,ff);trqa.append([len(TT.overlap(t))for t in ts]+[len(selfpairs(TT,[set(x)for x in ff]))])
 frames.append((W,TR));rows.append({'frame':f,'belt_before':before,'belt_after':cnt,'trim_after':trqa,'max_belt_move_mm':float(np.linalg.norm(W-BV,axis=1).max()*1000),'median_belt_move_mm':float(np.median(np.linalg.norm(W-BV,axis=1))*1000)});print(rows[-1],flush=True)
for idx,(orig,m,role)in enumerate(zip((belt,edge),meshes,('supported_cloth_belt','supported_belt_edging'))):
 s.frame_set(1);m.vertices.foreach_set('co',frames[0][idx].astype('f').ravel());m.update();new=bpy.data.objects.new('Native '+role,m);s.collection.objects.link(new);new.matrix_world=Matrix.Identity(4);new['coherent_role']=role;new['source_object']=orig.name;orig.hide_render=True;orig.hide_viewport=True;new.shape_key_add(name='Basis')
 for f,ww in enumerate(frames[1:],2):
  k=new.shape_key_add(name=f'Native cloth pose {f:03}');k.data.foreach_set('co',ww[idx].astype('f').ravel())
  for t,v in ((f-1,0.),(f,1.),(f+1,0.)):k.value=v;k.keyframe_insert(data_path='value',frame=t)
  k.value=0
 for fc in new.data.shape_keys.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
bpy.ops.wm.open_mainfile(filepath=str(dest));s=bpy.context.scene;body=next(o for o in s.objects if o.type=='MESH'and'integrated cc0 body'in o.name.lower());top=next(o for o in s.objects if o.type=='MESH'and'smoothly tailored collar and sleeves'in o.name.lower());tunic=next(o for o in s.objects if o.get('coherent_role')=='layer_1');lower=next(o for o in s.objects if o.get('coherent_role')=='layer_0');panel=next((o for o in s.objects if o.get('coherent_role')=='supported_rear_panel'),None);belt=next(o for o in s.objects if o.get('coherent_role')=='supported_cloth_belt');edge=next(o for o in s.objects if o.get('coherent_role')=='supported_belt_edging');obs=[body,top,tunic,lower]+([panel]if panel else []);qa=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();ts=[tree(q,fs)for o in obs for q,fs,e in [geom(o)]];c={}
 for name,o in [('belt',belt),('edging',edge)]:
  V,F,E=geom(o);T=tree(V,F);c[name]=[len(T.overlap(t))for t in ts]+[len(selfpairs(T,[set(x)for x in F]))]
 qa.append({'frame':f,'contacts':c});print('REOPEN',f,c,flush=True)
dest.with_suffix('.json').write_text(json.dumps({'native_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'frames':rows,'reopened':qa,'scope':'belt and edging body/top/tunic/lower/rear panel and self; intentional sewn belt-edge overlap excluded'},indent=2))
