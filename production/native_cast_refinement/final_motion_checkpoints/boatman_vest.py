import bpy,numpy as np,sys,pathlib,json,hashlib
from mathutils import Vector,Matrix
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'));from contact_helpers import geom,tree,selfpairs,lapfun
a=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(a[0]);s=bpy.context.scene
body=next(o for o in s.objects if 'connected cc0 body'in o.name.lower()and o.type=='MESH');torso=next(o for o in s.objects if 'continuous fitted torso'in o.name.lower());obs=[body,torso];pieces=[o for o in s.objects if 'boatman work vest edge'in o.name.lower()or 'boatman second vest seam'in o.name.lower()];assert len(pieces)==2
s.frame_set(1);bpy.context.view_layer.update();meshes=[bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()),preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get())for o in pieces];rows=[];frames=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();ts=[tree(v,fs)for o in obs for v,fs,e in [geom(o)]];frame=[];row={'frame':f,'pieces':[]}
 for o in pieces:
  V,F,E=geom(o);R=V.reshape(68,35,3);Q=R.copy();FS=[set(x)for x in F];lap=lapfun(E,len(V));old=tree(V,F);before=[len(old.overlap(t))for t in ts]+[len(selfpairs(old,FS))]
  # Native front-face fabric strip follows real torso surface, preserving X/Z design.
  for i in range(68):
   for j in range(35):
    p=Q[i,j];org=Vector((p[0],p[1]-.055,p[2]));hit=[t.ray_cast(org,Vector((0,1,0)),.11)[0]for t in ts];valid=[h for h in hit if h is not None]
    if valid:
     y=min(h.y for h in valid);ridge=.0012*np.sin(np.pi*j/34)**2;Q[i,j,1]=y-.002-ridge
  for _ in range(2):
   Q[1:-1,:,1]=.65*Q[1:-1,:,1]+.175*Q[:-2,:,1]+.175*Q[2:,:,1];Q[:,1:-1,1]=.65*Q[:,1:-1,1]+.175*Q[:,:-2,1]+.175*Q[:,2:,1]
  W=Q.reshape(-1,3);best=(10**9,None,None)
  for it in range(22):
   T=tree(W,F);p=[set(T.overlap(t))for t in ts]+[selfpairs(T,FS)];c=list(map(len,p))
   if sum(c)<best[0]:best=(sum(c),W.copy(),c)
   if not sum(c):break
   mask=np.zeros(len(V))
   for pp in p[:2]:
    for i,j in pp:mask[list(F[i])]=1
   for _ in range(2):mask=np.maximum(mask,.67*lap(np.repeat(mask[:,None],3,axis=1))[:,0])
   W[:,1]-=.0013*mask
   if p[-1]:
    mm=np.zeros(len(V))
    for i,j in p[-1]:mm[list(F[i])+list(F[j])]=1
    for _ in range(2):mm=np.maximum(mm,.7*lap(np.repeat(mm[:,None],3,axis=1))[:,0])
    W+=.25*(lap(W)-W)*mm[:,None]
  _,W,c=best;frame.append(W);row['pieces'].append({'name':o.name,'before':before,'after':c,'max_move_mm':float(np.linalg.norm(W-V,axis=1).max()*1000)})
 frames.append(frame);rows.append(row);print(row,flush=True)
for idx,(orig,m)in enumerate(zip(pieces,meshes)):
 s.frame_set(1);m.vertices.foreach_set('co',frames[0][idx].astype('f').ravel());m.update();new=bpy.data.objects.new('Native supported vest edge '+str(idx),m);s.collection.objects.link(new);new.matrix_world=Matrix.Identity(4);new['coherent_role']='supported_vest_'+str(idx);new['source_object']=orig.name;orig.hide_render=True;orig.hide_viewport=True;new.shape_key_add(name='Basis')
 for f,frame in enumerate(frames[1:],2):
  k=new.shape_key_add(name=f'Native cloth pose {f:03}');k.data.foreach_set('co',frame[idx].astype('f').ravel())
  for t,v in ((f-1,0.),(f,1.),(f+1,0.)):k.value=v;k.keyframe_insert(data_path='value',frame=t)
  k.value=0
 for fc in new.data.shape_keys.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);bpy.ops.wm.open_mainfile(filepath=str(dest));s=bpy.context.scene;body=next(o for o in s.objects if 'connected cc0 body'in o.name.lower()and o.type=='MESH');torso=next(o for o in s.objects if 'continuous fitted torso'in o.name.lower());pieces=[o for o in s.objects if str(o.get('coherent_role','')).startswith('supported_vest_')];qa=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();ts=[tree(v,fs)for o in (body,torso)for v,fs,e in [geom(o)]];c={}
 for o in pieces:
  V,F,E=geom(o);T=tree(V,F);c[o.name]=[len(T.overlap(t))for t in ts]+[len(selfpairs(T,[set(q)for q in F]))]
 qa.append({'frame':f,'contacts':c});print('REOPEN',f,c,flush=True)
dest.with_suffix('.json').write_text(json.dumps({'native_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'frames':rows,'reopened':qa},indent=2))
