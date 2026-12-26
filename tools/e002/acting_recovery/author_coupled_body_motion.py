import bpy,numpy as np,json,math,time
from pathlib import Path
from scipy.spatial import cKDTree
from mathutils import Vector,Quaternion,Matrix
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent
exec((P/'coherent_solver_defs.py').read_text())
src=(P/'body_pose_probe.py').read_text();exec(src[src.index('def move_side'):src.index('def tree')].replace('S1=S+Vector((.002,-.001,-.003))*amp','S1=S.copy()'));r=bpy.data.objects['Lakshmi armature']
r.animation_data.action=r.animation_data.action.copy();r.animation_data.action.name='D01 scoped right rest elbow settle, fixed shoulder'
def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
def amp(frame):return smooth((frame-10)/30)*(1-smooth((frame-40)/42))
pose_rows=[]
for frame in range(10,106):
 s.frame_set(frame);bpy.context.view_layer.update();a=amp(frame)
 if a<=1e-7:continue
 q=move_side('r',a)
 for n in ['r-upper_arm','r-forearm','r-hand']:
  pb=r.pose.bones[n];pb.keyframe_insert('location',frame=frame);pb.keyframe_insert('rotation_quaternion',frame=frame);pb.keyframe_insert('scale',frame=frame)
 pose_rows.append({'frame':frame,'amplitude':a,**q})
(P/'body_motion_pose_authoring.json').write_text(json.dumps(pose_rows,indent=2))
print('POSE_KEYS',len(pose_rows),flush=True)
last=cloth.modifiers.find('Coherent anchored local collision displacement before thickness')
s.frame_set(40);bpy.context.view_layer.update();v,f,n,ed,_=evaluated(cloth,last)
control_mesh=bpy.data.meshes.new('Native coupled shoulder residual indexed vector carrier');control_mesh.from_pydata([(0,0,0)]*len(v),[],[]);control=bpy.data.objects.new('Native right-arm coherent pallu coupling vectors',control_mesh);cloth.users_collection[0].objects.link(control);control.hide_render=True
mod=cloth.modifiers.new('Native coherent shoulder residual before thickness','NODES');gn=bpy.data.node_groups.new('Native coherent shoulder residual sampled vectors','GeometryNodeTree');mod.node_group=gn
gn.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');gn.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
ns=gn.nodes;ls=gn.links;inp=ns.new('NodeGroupInput');out=ns.new('NodeGroupOutput');info=ns.new('GeometryNodeObjectInfo');info.transform_space='RELATIVE';info.inputs['Object'].default_value=control;idx=ns.new('GeometryNodeInputIndex');pos=ns.new('GeometryNodeInputPosition');sam=ns.new('GeometryNodeSampleIndex');sam.data_type='FLOAT_VECTOR';sam.domain='POINT';setp=ns.new('GeometryNodeSetPosition');ls.new(info.outputs['Geometry'],sam.inputs['Geometry']);ls.new(pos.outputs['Position'],sam.inputs['Value']);ls.new(idx.outputs['Index'],sam.inputs['Index']);ls.new(inp.outputs['Geometry'],setp.inputs['Geometry']);ls.new(sam.outputs['Value'],setp.inputs['Offset']);ls.new(setp.outputs['Geometry'],out.inputs['Geometry'])
bpy.context.view_layer.objects.active=cloth
while cloth.modifiers.find(mod.name)>last+1:bpy.ops.object.modifier_move_up(modifier=mod.name)
A=adjacency(len(v),ed);zeros=np.zeros_like(v,dtype=np.float32)
def set_field(field):
 control_mesh.vertices.foreach_set('co',field.astype(np.float32).ravel());control_mesh.update();bpy.context.view_layer.update()
anchor_frames=[10,20,30,40,52,64,72,82,105];fields={};logs=[]
for frame in anchor_frames:
 s.frame_set(frame);set_field(zeros);v,f,n,ed,_=evaluated(cloth,last);vf,ff,*_=evaluated(cloth);sv,sf,*_=evaluated(proxy);skin_b=bvh(sv,sf);bv,bf,*_=evaluated(shirt);shirt_b=bvh(bv,bf);pairs=bvh(vf,ff).overlap(skin_b)
 if not pairs:
  fields[frame]=zeros.copy();logs.append({'frame':frame,'before_skin':0,'result_skin':0,'displacement_mm':0});print('ZERO_ANCHOR',frame,flush=True);continue
 pts=vf[np.unique(ff[np.unique([a for a,b in pairs])].ravel())];center=pts.mean(0);dist,_=cKDTree(pts).query(v)
 def qa():
  vv,fff,*_=evaluated(cloth);bb=bvh(vv,fff)
  return {'pallu_skin':len(bb.overlap(skin_b)),'old_local_self':self_local(vv,fff),'new_roi_self':self_local(vv,fff,center=center,r=.085),'old_layer_local':count_pairs(vv,fff,shirt_b)[1],'layer_global':len(bb.overlap(shirt_b))}
 before=qa();best=None;trials=[]
 for margin,radius in [(.003,.035),(.0045,.05),(.006,.065)]:
  w=np.clip((radius-dist)/(radius*.65),0,1);w=w*w*(3-2*w);roi=np.flatnonzero(w>1e-6);x=v.copy()
  for step in range(30):
   sd,p,nn=signs(x[roi],skin_b);corr=np.zeros_like(x);corr[roi]=np.maximum(0,margin-sd)[:,None]*nn
   for j in range(4):corr+=.4*w[:,None]*(A@corr-corr);corr[w==0]=0
   x+=.85*w[:,None]*corr
   u=x-v;u+=.5*w[:,None]*(A@u-u);x=v+u;x[w==0]=v[w==0]
  delta=x-v;set_field(delta);q=qa();q.update({'margin':margin,'radius':radius,'max_disp_mm':float(np.max(np.linalg.norm(delta,axis=1))*1000),'active':int(len(roi))});trials.append(q);print('ANCHOR',frame,q,flush=True)
  if q['pallu_skin']==0 and q['old_local_self']==0 and q['new_roi_self']<=before['new_roi_self'] and q['old_layer_local']==0 and q['layer_global']<=before['layer_global']:
   best=delta.astype(np.float32);break
 logs.append({'frame':frame,'before':before,'trials':trials,'pass':best is not None,'collision_center':center.tolist()})
 (P/'body_coupled_anchor_solve.json').write_text(json.dumps(logs,indent=2))
 if best is None:
  print('REJECTED_ANCHOR',frame,flush=True);raise RuntimeError('Anchor geometry did not pass')
 fields[frame]=best
# Continuous time-varying indexed vector carrier. Original woven ribbon surface, UVs, border and thickness retained.
set_field(zeros);control.shape_key_add(name='Basis zero',from_mix=False)
for frame,field in fields.items():
 k=control.shape_key_add(name=f'Coupled residual {frame:04d}',from_mix=False);k.data.foreach_set('co',field.ravel())
 for at in anchor_frames:
  k.value=1.0 if at==frame else 0.;k.keyframe_insert('value',frame=at)
a=control.data.shape_keys.animation_data.action
for fc in a.fcurves:
 for p in fc.keyframe_points:p.interpolation='LINEAR'
s.frame_set(10);bpy.context.view_layer.update()
s['REVIEW_SCOPE']='D01 4s facial+bounded right rest elbow candidate. Continuous interpolated coherent pallu field anchored to actual skin collisions; must independently audit every native frame before review render.'
bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_D01_Face_RightArm_Coupled_4s_Candidate.blend'),compress=True)
(P/'body_coupled_anchor_solve.json').write_text(json.dumps(logs,indent=2));print('SAVED_COUPLED',len(fields),flush=True)
