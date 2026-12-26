"""Rig recovery for exact approved source. Geometry basis unchanged. Isolated source.
36 native frames with final pose exact original opener frame1; no render on failed QA."""
import bpy, numpy as np,sys,math,json, pathlib,hashlib
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
sys.path.insert(0,'/workspace/scratch/06e52428a14f/anatomy2/motion')
from native_krishna import get_components
OUT=pathlib.Path(__file__).parent
s=bpy.context.scene;s.frame_set(1);h=bpy.data.objects['E002 / 008 • animated geometry'];r=bpy.data.objects['Krishna actual source native rig'];co=get_components(h,'01 krishna / costume')
v=np.array([p.co[:] for p in h.data.vertices]);basis_hash=hashlib.sha256(v.astype(np.float32).tobytes()).hexdigest()
def evalv(obj):
 dg=bpy.context.evaluated_depsgraph_get();ev=obj.evaluated_get(dg);me=ev.to_mesh();a=np.array([ev.matrix_world@p.co for p in me.vertices]);ev.to_mesh_clear();return a
base=evalv(h)
F0={p.name:p.matrix_basis.copy() for p in r.pose.bones}
R={p.name:p.matrix.copy() for p in r.pose.bones}
# Costume's actual connected meshes retain exact foot, toes, shin, dhoti separate.
# Dhoti 70x48 topology, lower ring up from shin, last rows merge under sash.
assert len(co[7])==len(co[15])==70*48 and len(co[0])==len(co[6])==24*23
def smooth(a,b,x):
 t=max(0.,min(1.,(x-a)/(b-a)));return t*t*(3-2*t)
bone_names=set(r.data.bones.keys());vg={x.name:x for x in h.vertex_groups if x.name in bone_names}
affected=set(map(int,np.concatenate([*co[:16],co[26],co[27]])))
for g in vg.values():g.remove(list(affected))
maps={}
def assign(ids,weights):
 for i in ids:maps[int(i)]=weights
for prefix,i in [('Near',0),('Far',8)]:
 for j in range(6):assign(co[i+j],{prefix+'Foot':1.})
 for j,ring in enumerate(co[i+6].reshape(23,24)):
  foot=1-smooth(0,4,j);assign(ring,{prefix+'Foot':foot,prefix+'Shin':1-foot})
 # Ring centroids map to exact seated knee and hip. Blend over actual bend span.
 rings=co[i+7].reshape(70,48); centers=v[rings].mean(1)
 knee=np.array(r.data.bones[prefix+'Shin'].head_local); hip=np.array(r.data.bones[prefix+'Thigh'].head_local)
 knee_j=int(np.argmin(np.linalg.norm(centers-knee,axis=1)));hip_j=int(np.argmin(np.linalg.norm(centers-hip,axis=1)))
 print(prefix,'knee row',knee_j,'hip row',hip_j,flush=True)
 for j,ring in enumerate(rings):
  t=smooth(knee_j-9,knee_j+9,j);pel=smooth(hip_j-10,min(69,hip_j+10),j);assign(ring,{prefix+'Shin':1-t,prefix+'Thigh':t*(1-pel),'Pelvis':t*pel})
# Sash tails remain hanging from waist rather than bending with a leg.
for j in (26,27):assign(co[j],{'Pelvis':1.})
assert set(maps)==affected
batches={}
for i,w in maps.items():
 assert abs(sum(w.values())-1)<1e-6
 for n,wei in w.items():
  if wei>1e-6:batches.setdefault((n,round(wei,6)),[]).append(i)
for (n,w),ii in batches.items():vg[n].add(ii,w,'REPLACE')
# Ensure rebinding seated neutral source geometry remains EXACT (within float tolerance).
bpy.context.view_layer.update();rebound=evalv(h); print('rebind seated max delta',np.linalg.norm(rebound-base,axis=1).max(),flush=True)
# New independent action; do not modify inherited body source or existing camera/elder.
r.animation_data_clear()
# preserve all upper-body frame1 controls; root translation carries the pose.
def set_basis():
 for p in r.pose.bones:p.matrix_basis=F0[p.name]
def set_bone(n,head,tail,restM):
 # Preserve rest roll by swing; target length matches native fixed segment length.
 pb=r.pose.bones[n];old=restM.to_3x3();old_dir=old.col[1].normalized();new_dir=(tail-head).normalized()
 rot=old_dir.rotation_difference(new_dir).to_matrix()@old
 M=rot.to_4x4();M.translation=head
 # Convert desired armature-space target to local pose basis, no depsgraph updates.
 # Given parent Pose matrix already set, apply exact conversion.
 parent=pb.parent
 if parent:
  pb.matrix_basis=pb.bone.convert_local_to_pose(M,pb.bone.matrix_local,parent_matrix=parent.matrix,parent_matrix_local=parent.bone.matrix_local,invert=True)
 else:pb.matrix_basis=pb.bone.convert_local_to_pose(M,pb.bone.matrix_local,invert=True)
 bpy.context.view_layer.update()
def knee_solve(A,B,L1,L2,ref):
 d=B-A;q=d.length
 if q>=(L1+L2) or q<=abs(L1-L2):raise ValueError(('unreachable',q,L1,L2))
 u=d/q;x=(L1*L1-L2*L2+q*q)/(2*q);hh=math.sqrt(max(0,L1*L1-x*x));v=ref-A;v-=u*v.dot(u)
 if v.length<1e-5:v=Vector((0,-1,0))-u*u.dot(Vector((0,-1,0)))
 return A+u*x+v.normalized()*hh
# pose root offset. One backward half-step from near the seat, then controlled lowering.
# Time path keyframes: anticipation 0-7; far ankle swing 4-13; controlled sit 12-36.
# Ensure final matched source pose exactly.
orig_feet={pre:Vector(R[pre+'Foot'].translation) for pre in ('Near','Far')}
orig_hip={pre:Vector(R[pre+'Thigh'].translation) for pre in ('Near','Far')}
orig_knee={pre:Vector(R[pre+'Shin'].translation) for pre in ('Near','Far')}
# find safe pelvis start shift, keep pelvis inside reach.
root=r.pose.bones['Pelvis'];root_rot=R['Pelvis'].to_3x3()
json_poses=[]
def author_frame(f):
 if f==36:
  set_basis();bpy.context.view_layer.update();return
 set_basis();bpy.context.view_layer.update()
 # Slight pre-sit standing crouch, then smooth downward/backward weight transfer.
 t=smooth(9,36,f);u=smooth(1,10,f)
 off=Vector((-.015*(1-t),-.255*(1-t),.248*(1-t)))
 # small initial weight shift toward planted Near foot; remove by f23.
 off.x+=.013*math.sin(math.pi*min(1,max(0,(f-1)/20)))
 M=R['Pelvis'].copy();M.translation+=off;root.matrix=M;bpy.context.view_layer.update()
 # Foot targets: left/near foot remains stationary. Far foot retracts from 0.14m ahead.
 tt=smooth(3,14,f); swing=.038*math.sin(math.pi*tt)
 for pre in ('Near','Far'):
  A=orig_hip[pre]+off;B=orig_feet[pre].copy()
  if pre=='Far':B.y-=.132*(1-tt);B.z+=swing
  L1=r.data.bones[pre+'Thigh'].length;L2=r.data.bones[pre+'Shin'].length
  # Pole follows original knee orientation in seated; projected in solve plane.
  ref=orig_knee[pre]+Vector((0,-.14*(1-t),.1*(1-t)))
  K=knee_solve(A,B,L1,L2,ref)
  set_bone(pre+'Thigh',A,K,R[pre+'Thigh'])
  set_bone(pre+'Shin',K,B,R[pre+'Shin'])
  foot_rest=R[pre+'Foot'];F=foot_rest.copy();F.translation=B;r.pose.bones[pre+'Foot'].matrix=F;bpy.context.view_layer.update()
 # source upper hand/portrait channels unchanged; mild head anticipation already present in source pose
 # Add subtle chest tilt toward step during lowering, returning exactly at end.
 chest=r.pose.bones['Chest'];orig=F0['Chest'];q=Quaternion((1,0,0),.06*math.sin(math.pi*t)); chest.matrix_basis=orig@q.to_matrix().to_4x4()
 bpy.context.view_layer.update()
for f in range(1,37):
 # isolate frame clock from original animated elder/camera; frame is authored independently
 s.frame_set(1);author_frame(f)
 for pb in r.pose.bones:
  for path in ['location','rotation_quaternion','scale']:pb.keyframe_insert(data_path=path,frame=f,group=pb.name)
 json_poses.append({'frame':f,'pelvis':list(r.pose.bones['Pelvis'].head),'feet':{pre: list(r.pose.bones[pre+'Foot'].head) for pre in ('Near','Far')},'thigh_lengths':{pre:r.pose.bones[pre+'Thigh'].length for pre in ('Near','Far')},'shin_lengths':{pre:r.pose.bones[pre+'Shin'].length for pre in ('Near','Far')}})
 if f%9==0:print('authored',f,flush=True)
for fc in r.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
r.animation_data.action.name='E002 Krishna fixed length near-step sit | REVIEW'
# Freeze cloned opener to frame1 for elder and camera; other objects remain unique original geometry.
# Native existing elder action can independently settle small motion; keep frame1 exact in arrival including props.
for o in s.objects:
 if o==r:continue
 if o.animation_data and o.animation_data.action:
  a=o.animation_data.action
  for fc in a.fcurves:
   val=fc.evaluate(1)
   fc.keyframe_points.clear()
   p=fc.keyframe_points.insert(1,val)
   p.interpolation='CONSTANT'
# All shape key values for actual user-approved expression fixed at f1.
for d in bpy.data.shape_keys:
 if d.animation_data and d.animation_data.action:
  for fc in d.animation_data.action.fcurves:
   val=fc.evaluate(1);fc.keyframe_points.clear();fc.keyframe_points.insert(1,val).interpolation='CONSTANT'
s.frame_start=1;s.frame_end=36;s.render.fps=24
s.frame_set(36); end=evalv(h)
max_delta=float(np.linalg.norm(end-base,axis=1).max());print('final exact delta',max_delta,flush=True)
# Preserve original step geometry and camera; choose wider diagnostic camera in separate scene if rendered.
s['arrival_qa_note']='REVIEW ONLY; 36 frames, final seated opener match and actual leg bones. No motion approval until geometry and visual checks.'
s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'E002_Krishna_Arrival_Step_Sit_REVIEW.blend'))
json.dump({'source_mesh_basis_sha256':basis_hash,'affected_vertices':len(affected),'final_evaluated_mesh_max_delta_m':max_delta,'poses':json_poses},open(OUT/'arrival_authored.json','w'),indent=2)
