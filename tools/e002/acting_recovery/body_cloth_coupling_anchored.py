import bpy,numpy as np,json,time,math
from pathlib import Path
from scipy.spatial import cKDTree
from mathutils import Vector,Quaternion,Matrix
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent
exec((P/'coherent_solver_defs.py').read_text())
src=(P/'body_pose_probe.py').read_text();exec(src[src.index('def move_side'):src.index('def tree')].replace('S1=S+Vector((.002,-.001,-.003))*amp','S1=S.copy()'));r=bpy.data.objects['Lakshmi armature']
s.frame_set(40);bpy.context.view_layer.update();r.animation_data.action=r.animation_data.action.copy();r.animation_data.action.name='Static right-arm coupled proof f40 only';pose=move_side('r',1.0)
for b in ['r-upper_arm','r-forearm','r-hand']:
 pb=r.pose.bones[b];pb.keyframe_insert('location',frame=40);pb.keyframe_insert('rotation_quaternion',frame=40);pb.keyframe_insert('scale',frame=40)
s.frame_set(40);bpy.context.view_layer.update()
last=cloth.modifiers.find('Coherent anchored local collision displacement before thickness')
v,f,n,ed,_=evaluated(cloth,last);vf,ff,*_=evaluated(cloth);sv,sf,*_=evaluated(proxy);skin_b=bvh(sv,sf);bv,bf,*_=evaluated(shirt);shirt_b=bvh(bv,bf)
pairs=bvh(vf,ff).overlap(skin_b);assert pairs
pts=vf[np.unique(ff[np.unique([a for a,b in pairs])].ravel())]
print('ACTUAL_COLLISION',len(pairs),'bbox',pts.min(0).tolist(),pts.max(0).tolist(),'pre',len(v),flush=True)
# Local continuous field before fabric thickness, using original connected topology and existing old coherent correction.
A=adjacency(len(v),ed);dist,_=cKDTree(pts).query(v)
control_mesh=bpy.data.meshes.new('Scoped right-arm cloth coupling vectors mesh');control_mesh.from_pydata([(0,0,0)]*len(v),[],[]);control=bpy.data.objects.new('Scoped right-arm coherent cloth correction vectors',control_mesh);cloth.users_collection[0].objects.link(control);control.hide_render=True
mod=cloth.modifiers.new('Scoped coherent shoulder residual before physical thickness','NODES');gn=bpy.data.node_groups.new('Scoped coherent shoulder residual offset','GeometryNodeTree');mod.node_group=gn
gn.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');gn.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
ns=gn.nodes;ls=gn.links;inp=ns.new('NodeGroupInput');out=ns.new('NodeGroupOutput');info=ns.new('GeometryNodeObjectInfo');info.transform_space='RELATIVE';info.inputs['Object'].default_value=control;idx=ns.new('GeometryNodeInputIndex');pos=ns.new('GeometryNodeInputPosition');sam=ns.new('GeometryNodeSampleIndex');sam.data_type='FLOAT_VECTOR';sam.domain='POINT';setp=ns.new('GeometryNodeSetPosition');ls.new(info.outputs['Geometry'],sam.inputs['Geometry']);ls.new(pos.outputs['Position'],sam.inputs['Value']);ls.new(idx.outputs['Index'],sam.inputs['Index']);ls.new(inp.outputs['Geometry'],setp.inputs['Geometry']);ls.new(sam.outputs['Value'],setp.inputs['Offset']);ls.new(setp.outputs['Geometry'],out.inputs['Geometry'])
bpy.context.view_layer.objects.active=cloth
while cloth.modifiers.find(mod.name)>last+1:bpy.ops.object.modifier_move_up(modifier=mod.name)
def qa():
 vv,fff,*_=evaluated(cloth);bb=bvh(vv,fff);return {'pallu_skin':len(bb.overlap(skin_b)),'pallu_self_local':self_local(vv,fff),'layer_local':count_pairs(vv,fff,shirt_b)[1],'layer_global':len(bb.overlap(shirt_b))}
rows=[];best=None;before=qa();print('BASE',before,flush=True)
for margin,radius in [(.003,.035),(.0045,.05),(.006,.065)]:
 w=np.clip((radius-dist)/(radius*.65),0,1);w=w*w*(3-2*w);roi=np.flatnonzero(w>1e-6);x=v.copy()
 for step in range(30):
  sd,p,nn=signs(x[roi],skin_b);corr=np.zeros_like(x);corr[roi]=np.maximum(0,margin-sd)[:,None]*nn
  for j in range(4):corr+=.4*w[:,None]*(A@corr-corr);corr[w==0]=0
  x+=.85*w[:,None]*corr
  u=x-v;u+=.5*w[:,None]*(A@u-u);x=v+u;x[w==0]=v[w==0]
 delta=x-v;control_mesh.vertices.foreach_set('co',delta.astype(np.float32).ravel());control_mesh.update();bpy.context.view_layer.update()
 q=qa();q.update({'radius':radius,'margin':margin,'max_displacement_mm':float(np.max(np.linalg.norm(delta,axis=1))*1000),'active_vertices':int(len(roi))});rows.append(q);print('TRIAL',q,flush=True)
 (P/'body_cloth_coupling_anchored_probe.json').write_text(json.dumps({'frame':40,'pose':pose,'collision_region':{'min':pts.min(0).tolist(),'max':pts.max(0).tolist()},'before':before,'trials':rows},indent=2))
 if q['pallu_skin']==0 and q['pallu_self_local']==0 and q['layer_local']==0:
  best=delta.copy();break
if best is not None:
 control_mesh.vertices.foreach_set('co',best.astype(np.float32).ravel());control_mesh.update();bpy.context.view_layer.update();s['REVIEW_SCOPE']='Right arm coupled local pallu static f40 only, not animation'
 bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_RightArm_Coherent_Cloth_Anchored_F40_Candidate.blend'),compress=True)
 s.render.resolution_x=270;s.render.resolution_y=480;s.cycles.samples=8;s.render.use_sequencer=False;s.render.filepath=str(P/'matched_stills/body_cloth_coupling_anchored_f0040.png');bpy.ops.render.render(write_still=True)
else:print('REJECTED no zero scoped clearance variant',flush=True)
