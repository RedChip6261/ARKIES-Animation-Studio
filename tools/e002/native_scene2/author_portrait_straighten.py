"""Native B3 portrait straightening candidate. One continuous framed object and actual hand IK.
Do not accept until all frame collisions inspected; old source retained."""
import bpy,json,math,sys,numpy as np
from pathlib import Path
from mathutils import Vector,Quaternion,Matrix,Euler
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'motion/pour_contact'));from vessel_pose import *
s=bpy.context.scene;r=bpy.data.objects['Lakshmi armature'];root=bpy.data.objects['Scene2 father shrine frame pivot'];stay=bpy.data.objects['Portrait wooden rear stay'];fps=24
def k(t):return 1+round(t*fps)
start,reach,finish,end=map(k,(32.567,33.02,33.77,34.48))
s.frame_set(start);bpy.context.view_layer.update();E0=capture(r);eb=basis_capture(r);M0=E0['l-hand'].copy();Q0=root.matrix_world.copy()
data=json.loads((P/'portrait_contact_probe.json').read_text());valid=data['valid'];assert valid
# Choose eligible near-contact with plausible wrist and at least >1mm separation from point.
q=next((z for z in valid if z['tip_to_edge_mm']>1.2 and z['tip_to_edge_mm']<4.5 and z['wrist_deg']<40),valid[0])
T=Quaternion(q['q']).to_matrix().to_4x4();T.translation=Vector(q['wrist']);rel=Q0.inverted()@T
# Attach original rear support to same moving portrait pivot, physically touches tabletop.
stay.parent=root;A=Vector((0,.018,.23));B=Vector((0,.10,.01));stay.location=(A+B)*.5;stay.rotation_mode='QUATERNION';stay.rotation_quaternion=(A-B).to_track_quat('Z','Y');stay.dimensions=(.016,.018,(A-B).length)
# Preserve exact old action, overwrite only left arm channels during f783..828.
orig=r.animation_data.action;orig.use_fake_user=True;r.animation_data.action=orig.copy();r.animation_data.action.name='S2 B3 portrait hand contact correction candidate'
names=['l-upper_arm','l-forearm','l-hand']+[f'l-finger-{d}-{b}'for d in range(1,6)for b in range(1,4)]
for fc in r.animation_data.action.fcurves:
 if any('pose.bones["'+n+'"]'in fc.data_path for n in names):
  for point in list(fc.keyframe_points):
   if start<point.co.x<end:fc.keyframe_points.remove(point,fast=True)
  fc.update()
# Leading picture slightly skewed in ground-plane yaw; her hand straightens around its base.
def smooth(a,b,t):
 u=np.clip((t-a)/(b-a),0,1);return float(u*u*(3-2*u))
def angle(f):return math.radians(-66+6*smooth(reach,finish,f))
for f in [1,start,reach,*range(reach+1,finish,2),finish,end,1200]:
 root.rotation_euler=(math.radians(-7),0,angle(f));root.keyframe_insert('rotation_euler',frame=f)
for fc in root.animation_data.action.fcurves:
 for point in fc.keyframe_points:point.interpolation='LINEAR'
rows=[]
for f in range(start,end+1,2):
 s.frame_set(f);restore(r,eb)
 target=root.matrix_world@rel
 if f<reach:
  u=smooth(start,reach,f);M=lerp_matrix(M0,target,u);M.translation+=Vector((0,-.045,.03))*math.sin(math.pi*u)
 elif f<=finish:M=target
 else:
  u=smooth(finish,end,f);M=lerp_matrix(target,M0,u);M.translation+=Vector((0,-.035,.025))*math.sin(math.pi*u)
 A=solve_arm(r,'l',M,E0,limit=55)
 if not A:raise RuntimeError(('native portrait reach not solved',f))
 apply_absolute(r,A[0])
 for n in names:
  b=r.pose.bones[n]
  for prop in ('location','rotation_quaternion','scale'):b.keyframe_insert(prop,frame=f)
 rows.append({'frame':f,'episode_s':50+(f-1)/24,'frame_angle_deg':math.degrees(angle(f)),'left_wrist_deg':A[1]})
s.frame_set(end);restore(r,eb)
for n in names:
 b=r.pose.bones[n]
 for prop in ('location','rotation_quaternion','scale'):b.keyframe_insert(prop,frame=end)
for fc in r.animation_data.action.fcurves:
 for pt in fc.keyframe_points:
  if start<=pt.co.x<=end:pt.interpolation='LINEAR'
s['portrait_contact_candidate']='Native f783–828 frame straightening: near-contact static probe, full body/cloth/prop path must pass; no approval claim.'
s.frame_set(reach);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_Scene2_Portrait_Contact_CANDIDATE.blend'),compress=True)
(P/'portrait_contact_authoring.json').write_text(json.dumps({'probe':q,'frames':rows,'scope':'Candidate only, independent geometry/actual still mandatory'},indent=2))
