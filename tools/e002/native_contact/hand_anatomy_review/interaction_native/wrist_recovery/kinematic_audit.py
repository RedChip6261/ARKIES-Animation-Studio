"""Robotics-style kinematic audit of actual saved native pose actions.
No change to scene keys; all world trajectories captured at native 24fps.
"""
import bpy, math, json, numpy as np
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;rigs={'Ammamma':next(o for o in s.objects if o.type=='ARMATURE'and o.name.startswith('Lakshmi')),'Krishna':next(o for o in s.objects if o.type=='ARMATURE'and o.name.startswith('Krishna'))};fps=24
for o in s.objects:
 if o.type!='ARMATURE':o.hide_viewport=True
bpy.context.view_layer.update();data={n:{b.name:{'q':[],'p':[],'tip':[],'length':[],'rest':b.bone.length}for b in r.pose.bones}for n,r in rigs.items()}
for f in range(1,145):
 s.frame_set(f);bpy.context.view_layer.update()
 for n,r in rigs.items():
  for b in r.pose.bones:
   h=r.matrix_world@b.head;t=r.matrix_world@b.tail;q=b.matrix_basis.to_quaternion().normalized();d=data[n][b.name];d['q'].append(list(q));d['p'].append(list(h));d['tip'].append(list(t));d['length'].append((t-h).length)
def norm(x):return np.linalg.norm(x,axis=-1)
def stat(V):
 if len(V)==0:return {'max':0.,'p95':0.}
 return {'max':float(np.max(V)),'p95':float(np.percentile(V,95))}
def angle_vel(q):
 from mathutils import Quaternion
 rows=[];qa=Quaternion(q[0])
 for qb0 in q[1:]:
  qb=Quaternion(qb0)
  if qa.dot(qb)<0:qb.negate()
  d=qb@qa.inverted();d.normalize();a=d.angle
  if a>math.pi:a-=2*math.pi
  rows.append(np.array(d.axis[:])*math.degrees(a)*fps if abs(a)>1e-7 else np.zeros(3));qa=qb
 return np.array(rows)
summary={};traj={}
for n,bones in data.items():
 summary[n]={};traj[n]={}
 for b,d in bones.items():
  q=np.array(d['q']);p=np.array(d['p']);tip=np.array(d['tip']);L=np.array(d['length']);av=angle_vel(q);avm=norm(av);aa=norm(np.diff(av,axis=0)*fps);v=np.diff(tip,axis=0)*fps;acc=np.diff(v,axis=0)*fps;jerk=np.diff(acc,axis=0)*fps
  summary[n][b]={'rest_length_mm':float(d['rest']*1000),'minimum_length_mm':float(L.min()*1000),'maximum_length_mm':float(L.max()*1000),'length_range_mm':float(np.ptp(L)*1000),'max_rest_length_deviation_mm':float(np.max(np.abs(L-d['rest']))*1000),'tip_travel_mm':float(np.max(norm(tip-tip[0]))*1000),'tip_speed_mm_s':stat(norm(v)*1000),'tip_accel_mm_s2':stat(norm(acc)*1000),'tip_jerk_mm_s3':stat(norm(jerk)*1000),'local_angular_speed_deg_s':stat(avm),'local_angular_accel_deg_s2':stat(aa),'max_per_frame_local_rotation_deg':float(avm.max()/fps)}
  traj[n][b]={'bone_head_world_m':d['p'],'bone_tip_world_m':d['tip'],'local_rotation_quaternion':d['q'],'bone_length_m':d['length']}
Path('wrist_recovery/kinematic_summary.json').write_text(json.dumps(summary,indent=2));Path('wrist_recovery/kinematic_trajectories.json').write_text(json.dumps(traj,separators=(',',':')));print('KINEMATIC_CAPTURE',len(data['Ammamma']),len(data['Krishna']),144,flush=True)
