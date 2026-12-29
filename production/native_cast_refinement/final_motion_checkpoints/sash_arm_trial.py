import bpy,numpy as np,sys,pathlib,math,json,hashlib
from mathutils import Matrix
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'))
from contact_helpers import geom,tree,selfpairs
a=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(a[0]);s=bpy.context.scene
arm=next(o for o in s.objects if o.type=='ARMATURE');r=next(b for b in arm.pose.bones if b.name.startswith('r-') and any(z in b.name for z in ('upper-arm','upperarm','upper_arm')))
body=next(o for o in s.objects if o.type=='MESH'and'connected cc0 body'in o.name.lower());lower=next(o for o in s.objects if o.get('coherent_role')=='layer_0');torso=next(o for o in s.objects if 'continuous fitted torso' in o.name.lower() and not o.hide_render);sash=next(o for o in s.objects if o.get('coherent_role')=='waist_sash')
poses={};trees={};feet={};fb=[arm.pose.bones[n]for n in ('l-foot','r-foot')]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();poses[f]=r.matrix_basis.copy();feet[f]=[b.matrix.copy()for b in fb]
 if f<25:trees[f]=[tree(v,fs)for o in (sash,lower)for v,fs,e in [geom(o)]]
def trial(axis,q,fs):
 count=0
 for f in fs:
  s.frame_set(f);r.matrix_basis=poses[f]@Matrix.Rotation(math.radians(q),4,axis);bpy.context.view_layer.update()
  B,BF,_=geom(body);T=tree(B,BF);V,F,_=geom(torso);TT=tree(V,F);S,L=trees[f];count+=len(S.overlap(T))+len(L.overlap(T))+len(S.overlap(TT))
 return count
candidate=[(axis,q)for axis in 'XYZ'for q in (0,3,-3,5,-5,8,-8,12,-12,16,-16)]
rank=sorted((trial(axis,q,[9,11,13,15,16,17,19,21]),abs(q),axis,q)for axis,q in candidate)
print('rank',rank[:8],flush=True)
rank2=sorted((trial(axis,q,range(1,25)),abs(q),axis,q)for _,_,axis,q in rank[:8]);print('full',rank2,flush=True)
_,_,axis,q=rank2[0]
for f in range(1,50):
 s.frame_set(f);r.matrix_basis=poses[f]@Matrix.Rotation(math.radians(q),4,axis);r.keyframe_insert('rotation_quaternion'if r.rotation_mode=='QUATERNION'else'rotation_euler',frame=f)
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
bpy.ops.wm.open_mainfile(filepath=str(dest));s=bpy.context.scene;body=next(o for o in s.objects if o.type=='MESH'and'connected cc0 body'in o.name.lower());lower=next(o for o in s.objects if o.get('coherent_role')=='layer_0');torso=next(o for o in s.objects if 'continuous fitted torso' in o.name.lower() and not o.hide_render);sash=next(o for o in s.objects if o.get('coherent_role')=='waist_sash');arm=next(o for o in s.objects if o.type=='ARMATURE');fb=[arm.pose.bones[n]for n in ('l-foot','r-foot')]
rows=[];fd=0.
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();B,BF,_=geom(body);T=tree(B,BF);V,F,_=geom(torso);TT=tree(V,F);V,F,_=geom(sash);S=tree(V,F);V,F,_=geom(lower);L=tree(V,F)
 c=[len(T.overlap(S)),len(T.overlap(L)),len(TT.overlap(S)),len(T.overlap(TT))];fd=max(fd,max(np.abs(np.array(b.matrix)-np.array(p)).max()for b,p in zip(fb,feet[f])));rows.append({'frame':f,'contacts':c});print('REOPEN',f,c,flush=True)
dest.with_suffix('.json').write_text(json.dumps({'angle':[axis,q],'feet_delta':fd,'frames':rows,'scope':['sash/body','lower/body','sash/torso','torso/body'],'sha':hashlib.sha256(dest.read_bytes()).hexdigest()},indent=2))
