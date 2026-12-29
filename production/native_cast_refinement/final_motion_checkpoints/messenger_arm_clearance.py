import bpy,numpy as np,sys,pathlib,json,math
from mathutils import Matrix
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'));from contact_helpers import geom,tree,selfpairs
s=bpy.context.scene;a=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(a[0]);out=pathlib.Path(a[1]);arm=next(o for o in s.objects if o.type=='ARMATURE');b=arm.pose.bones['RUpperArm'];body=next(o for o in s.objects if o.type=='MESH'and'integrated cc0 body'in o.name.lower());parts={o.get('coherent_role'):o for o in s.objects if o.get('coherent_role')and not o.hide_render};orig={};feet=[arm.pose.bones[n]for n in ('LFoot','RFoot')];oldfeet={};obs={}
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();orig[f]=b.matrix_basis.copy();oldfeet[f]=[x.matrix.copy()for x in feet]
 if f in (18,19,20,21,22,23,24):obs[f]=[tree(V,F)for o in parts.values()for V,F,E in [geom(o)]]
profile={18:.0,19:.25,20:.65,21:1,22:1,23:.5,24:.0}
rank=[]
for axis in 'XYZ':
 for ang in (-12,-8,-5,5,8,12):
  hits=0
  for f,w in profile.items():
   s.frame_set(f);b.matrix_basis=orig[f]@Matrix.Rotation(math.radians(ang*w),4,axis);bpy.context.view_layer.update();V,F,_=geom(body);bt=tree(V,F);hits+=sum(len(t.overlap(bt))for t in obs[f])
  rank.append((hits,abs(ang),axis,ang))
print('rank',sorted(rank)[:8],flush=True);_,_,axis,ang=min(rank)
for f in range(1,50):
 s.frame_set(f);b.matrix_basis=orig[f]@Matrix.Rotation(math.radians(ang*profile.get((f-1)%24+1,0)),4,axis);b.keyframe_insert('rotation_quaternion'if b.rotation_mode=='QUATERNION'else'rotation_euler',frame=f)
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
bpy.ops.wm.open_mainfile(filepath=str(dest));s=bpy.context.scene;arm=next(o for o in s.objects if o.type=='ARMATURE');feet=[arm.pose.bones[n]for n in ('LFoot','RFoot')];body=next(o for o in s.objects if o.type=='MESH'and'integrated cc0 body'in o.name.lower());parts={o.get('coherent_role'):o for o in s.objects if o.get('coherent_role')and not o.hide_render};qa=[];delta=0
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();B,BF,_=geom(body);bt=tree(B,BF);D={k:geom(o)for k,o in parts.items()};T={k:tree(V,F)for k,(V,F,E)in D.items()};p={}
 for k,(V,F,E)in D.items():p[k+'/body']=len(T[k].overlap(bt));p[k+'/self']=len(selfpairs(T[k],[set(x)for x in F]))
 p['pants/tunic']=len(T['layer_0'].overlap(T['layer_1']));p['pants/hem']=len(T['layer_0'].overlap(T['hem']));delta=max(delta,max(float(np.max(np.abs(np.array(x.matrix)-np.array(M))))for x,M in zip(feet,oldfeet[f])));qa.append({'frame':f,'contacts':p});print('REOPEN',qa[-1],flush=True)
out.write_text(json.dumps({'chosen':[axis,ang],'profile':profile,'foot_max_delta':delta,'frames':qa},indent=2))
