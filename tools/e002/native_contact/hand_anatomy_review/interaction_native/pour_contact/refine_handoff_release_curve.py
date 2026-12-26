import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
sys.path.insert(0,str(Path(__file__).resolve().parent));from vessel_pose import *
src=str(Path('../organic_contact/E002_Organic_Arm_Contact_Final_Review.blend').resolve());base=str(Path('E002_Cup_Handoff_Sip_Scoped_Review.blend').resolve());bpy.ops.wm.open_mainfile(filepath=src);s=bpy.context.scene;s.frame_set(25);bpy.context.view_layer.update();E=capture(bpy.data.objects['Lakshmi armature']);bpy.ops.wm.open_mainfile(filepath=base);s=bpy.context.scene;r=bpy.data.objects['Lakshmi armature'];A=json.load(open('handoff_rigid_candidate.json'));release=json.load(open('release_curve_candidate.json'));H0=Matrix(A['H_l']);mid=Matrix(release['mid1']);x,y,z=release['curve_xyz'];old=r.animation_data.action;old.use_fake_user=True;r.animation_data.action=old.copy();r.animation_data.action.name='E002 Cup release • outward clearance correction';hidden={o.name:o.hide_viewport for o in s.objects}
for o in s.objects:
 if o.type!='ARMATURE':o.hide_viewport=True
bpy.context.view_layer.update()
def sm(a,b,t):u=max(0,min(1,(t-a)/(b-a)));return u*u*(3-2*u)
def free(H):
 A=solve_arm(r,'l',H,E,limit=46)
 if A:return A
 W=H.translation.copy();Q=H.to_quaternion();Y=Q@Vector((0,1,0));want=(W-E['l-forearm'].translation).normalized();R=Y.rotation_difference(want)
 for u in [.2,.4,.6,.8,1.]:
  q=Quaternion().slerp(R,u)@Q;M=q.to_matrix().to_4x4();M.translation=W;A=solve_arm(r,'l',M,E,limit=46)
  if A:return A
 raise ValueError('unreachable return')
def opened(T,amount):
 for j in range(1,6):
  for k in range(1,4):
   n=f'l-finger-{j}-{k}';pa=r.data.bones[n].parent.name;old=E[pa].inverted()@E[n];rest=r.data.bones[pa].matrix_local.inverted()@r.data.bones[n].matrix_local;u=min(1,amount*(1.25 if j==1 else 1.0));D=old.to_quaternion().slerp(rest.to_quaternion(),u).to_matrix().to_4x4();D.translation=old.translation;T[n]=T[pa]@D
 return T
rows=[]
for f in range(36,102):
 t=f-1;s.frame_set(f);bpy.context.view_layer.update()
 if t<50:
  u=sm(35,50,t);H=H0.copy();H.translation+=Vector((x*u*u,y*u*u,-z*u));p=solve_arm(r,'l',H,E,limit=46);a=min(1,u*1.8)
 elif t<83:p=solve_arm(r,'l',mid,E,limit=46);a=1.
 else:
  u=sm(83,101,t);H=lerp_matrix(mid,E['l-hand'],u);p=free(H);a=1-u
 if not p:raise ValueError(f'release {f}')
 T=opened(p[0],a);apply_absolute(r,T)
 for n in T:
  b=r.pose.bones[n];b.keyframe_insert('location',frame=f);b.keyframe_insert('rotation_quaternion',frame=f);b.keyframe_insert('scale',frame=f)
 rows.append({'frame':f,'opening':a,'wrist_deg':p[1],'wrist':list(T['l-hand'].translation)});print('RELEASE',f,round(p[1],2),flush=True)
for fc in r.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
for o in s.objects:o.hide_viewport=hidden[o.name]
bpy.context.view_layer.update();s.frame_start=18;s.frame_end=144;s.frame_set(18);s['review_scope']='Frames 18–144 (5.292s) actual handoff, diagonally outward opening release, isolated sip and visible final hold. Earlier approach study not approved; canonical story unchanged.';json.dump(rows,open('handoff_release_curve_timeline.json','w'),indent=2);bpy.ops.wm.save_as_mainfile(filepath=str(Path('E002_Cup_Handoff_Sip_Final_Review.blend').resolve()),compress=True)
