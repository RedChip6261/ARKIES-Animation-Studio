import bpy,numpy as np,sys,pathlib,json,math,hashlib
from mathutils import Matrix
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'));from contact_helpers import geom,tree,selfpairs,lapfun
a=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(a[0]);dest=pathlib.Path(a[1]);s=bpy.context.scene
arm=next(o for o in s.objects if o.type=='ARMATURE');body=next(o for o in s.objects if o.type=='MESH'and('connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower())))
lower=next(o for o in s.objects if o.get('coherent_role')=='layer_0');g={x.index:x.name for x in body.vertex_groups};w=[g[max(v.groups,key=lambda a:a.weight).group] if v.groups else '?' for v in body.data.vertices]
print('bones',list(arm.pose.bones.keys()),flush=True)
names={h:next(n for n in arm.pose.bones.keys() if n.startswith(h+'-') and ('upper-arm' in n or 'upper_arm' in n or 'upperarm' in n))for h in ('l','r')}
bs={h:arm.pose.bones[n]for h,n in names.items()};feet=[arm.pose.bones[n]for n in ('l-foot','r-foot')];orig={};oldfeet={};samples={}
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();orig[f]={h:b.matrix_basis.copy()for h,b in bs.items()};oldfeet[f]=[b.matrix.copy()for b in feet]
 if f<=24:
  V,F,E=geom(lower);samples[f]=tree(V,F)
# fixed outward abduction per entire cycle avoids abrupt motion; test exact angles and verify all frames
chosen={}
for h,b in bs.items():
 candidates=[('X',0)]+[(ax,q)for q in (5,-5,8,-8,11,-11,15,-15,20,-20,25,-25)for ax in 'XYZ']
 def trial(c,fs):
  score=0
  for f in fs:
   s.frame_set(f);b.matrix_basis=orig[f][h]@Matrix.Rotation(math.radians(c[1]),4,c[0]);bpy.context.view_layer.update();V,F,_=geom(body);t=tree(V,F);score+=sum(1 for i,j in samples[f].overlap(t) if any(w[k].startswith(h+'-')and 'finger' in w[k]for k in F[j]))
  return score
 fs=[1,4,7,8,11,13,17,19,21,23];rank=sorted((trial(c,fs),abs(c[1]),c)for c in candidates);print('rank',h,rank[:8],flush=True)
 for _,_,c in rank[:8]:
  n=trial(c,range(1,25));print('verify',h,c,n,flush=True)
  if n==0:break
 chosen[h]=c
# preserve original rest of pose and exact feet
for f in range(1,50):
 s.frame_set(f)
 for h,b in bs.items():
  axis,q=chosen[h];b.matrix_basis=orig[f][h]@Matrix.Rotation(math.radians(q),4,axis);b.keyframe_insert('rotation_quaternion'if b.rotation_mode=='QUATERNION'else'rotation_euler',frame=f)
# eliminate tiny local cloth self crossings with local regularization
rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(lower);B,BF,_=geom(body);bt=tree(B,BF);FS=[set(x)for x in F];lap=lapfun(E,len(V));Q=V.copy();old=selfpairs(tree(Q,F),FS)
 for it in range(25):
  T=tree(Q,F);p=selfpairs(T,FS)
  if not p:break
  mask=np.zeros(len(Q))
  for i,j in p:mask[list(F[i])+list(F[j])]=1.
  for _ in range(2):mask=np.maximum(mask,.65*lap(np.repeat(mask[:,None],3,axis=1))[:,0])
  R=Q+.32*(lap(Q)-Q)*mask[:,None]
  if len(tree(R,F).overlap(bt))>len(T.overlap(bt)):break
  Q=R
 name='Basis'if f==1 else f'Native cloth pose {f:03}';lower.data.shape_keys.key_blocks[name].data.foreach_set('co',Q.astype('f').ravel());lower.data.update()
 s.frame_set(f);bpy.context.view_layer.update();T=tree(Q,F);rows.append({'frame':f,'body':len(T.overlap(bt)),'self':len(selfpairs(T,FS)),'self_before':len(old)});print('fix',rows[-1],flush=True)
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
bpy.ops.wm.open_mainfile(filepath=str(dest));s=bpy.context.scene;lower=next(o for o in s.objects if o.get('coherent_role')=='layer_0');arm=next(o for o in s.objects if o.type=='ARMATURE');body=next(o for o in s.objects if o.type=='MESH'and('connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower())));feet=[arm.pose.bones[n]for n in ('l-foot','r-foot')];qa=[];maxfoot=0.
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(lower);B,BF,_=geom(body);T=tree(V,F);qa.append({'frame':f,'body':len(T.overlap(tree(B,BF))),'self':len(selfpairs(T,[set(x)for x in F]))});maxfoot=max(maxfoot,max(float(np.max(np.abs(np.array(b.matrix)-np.array(M))))for b,M in zip(feet,oldfeet[f])));print('REOPEN',qa[-1],flush=True)
out.write_text(json.dumps({'chosen':chosen,'frames':qa,'fix':rows,'max_foot_matrix_delta':maxfoot},indent=2))
