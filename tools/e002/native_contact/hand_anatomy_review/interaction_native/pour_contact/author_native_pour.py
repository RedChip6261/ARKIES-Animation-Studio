"""Native actual prop pour proof, original ceramic vessels and approved skin/rig."""
import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
sys.path.insert(0,str(Path(__file__).resolve().parent));from vessel_pose import *
s=bpy.context.scene;s.frame_set(25);bpy.context.view_layer.update();r=bpy.data.objects['Lakshmi armature'];kr=bpy.data.objects['Krishna actual source native rig'];hero=next(o for o in s.objects if o.name.endswith('animated geometry'));cup=bpy.data.objects['Buttermilk cup'];pot=bpy.data.objects['Pouring pitcher'];lip=bpy.data.objects['Pitcher lip'];milk=bpy.data.objects['Buttermilk inside cup'];A=json.load(open('fill_pose_hero_rest_clean.json'));B=json.load(open('pour_start_candidate.json'));G=json.load(open('palmar_grip_candidates.json'));EG=Matrix(G['elder_l_cup'][0]['matrix']);PG=Matrix(G['elder_r_pot'][0]['matrix']);digits=json.load(open('refined_vessel_grip.json'))['elder_r_pot']['digit_local'];C=Matrix(A['cup']);P0=Matrix(B['pot']);P1=Matrix(A['pot']);E=capture(r);K=capture(kr);eb=basis_capture(r);kb=basis_capture(kr);SP=Vector((-.09324955,0,.17829264));FILL=.074835;RADIUS=.04295447
for o in [r,kr,hero.data.shape_keys,cup,pot,lip,milk]:
 if o.animation_data and o.animation_data.action:o.animation_data.action.use_fake_user=True;o.animation_data_clear()
restore(r,eb);restore(kr,kb)
# Create actual 3D liquid stream tube. Existing pot lip, cup and milk material retained.
N=20;M=10;verts=[(0,0,0)]*((N+1)*M);faces=[]
for k in range(N):
 for j in range(M):a=k*M+j;b=k*M+(j+1)%M;faces.append((a,b,b+M,a+M))
faces.append(tuple(range(M-1,-1,-1)));faces.append(tuple(N*M+j for j in range(M)))
me=bpy.data.meshes.new('Native ballistic buttermilk stream surface');me.from_pydata(verts,[],faces);me.update();stream=bpy.data.objects.new('Actual buttermilk from pitcher spout',me);s.collection.objects.link(stream);me.materials.append(milk.data.materials[0]);
for po in me.polygons:po.use_smooth=True
stream.shape_key_add(name='Basis');
def sm(a,b,t):u=max(0,min(1,(t-a)/(b-a)));return u*u*(3-2*u)
def stream_geometry(start,end,flow,length):
 dz=max(.025,start.z-end.z);T=math.sqrt(2*dz/9.81);vel=Vector(((end.x-start.x)/T,(end.y-start.y)/T,0));out=[]
 for k in range(N+1):
  u=k/N;tt=T*u*length;pos=start+vel*tt+Vector((0,0,-.5*9.81*tt*tt));tan=(vel+Vector((0,0,-9.81*max(.01,tt)))).normalized();X=tan.cross(Vector((0,1,0)))
  if X.length<1e-6:X=tan.cross(Vector((1,0,0)))
  X.normalize();Y=tan.cross(X).normalized();rad=.0046*flow*(1-.20*u)*(1+.08*math.sin(u*12.5));
  for j in range(M):a=2*math.pi*j/M;out.append(pos+rad*(X*math.cos(a)+Y*math.sin(a)))
 return out
hidden={o.name:o.hide_viewport for o in s.objects}
for o in s.objects:
 if o.type!='ARMATURE':o.hide_viewport=True
bpy.context.view_layer.update();rows=[];volume=0.;frames=96
for f in range(1,frames+1):
 t=f-1;restore(r,eb);restore(kr,kb);u=sm(0,24,t)*(1-sm(60,90,t));P=lerp_matrix(P0,P1,u);HL=grip_hand(C,EG,A['cup_az']);HR=grip_hand(P,PG,A['pot_az']);L=solve_arm(r,'l',HL,E,limit=42);R=solve_arm(r,'r',HR,E,limit=45);Kp=solve_arm(kr,'Far',Matrix(A['H_k_rest']),K,swivel=A['hero_swivel'],limit=42)
 if not L or not R or not Kp:raise ValueError(f'held pose unreachable frame {f}')
 for n,q in digits.items():R[0][n]=HR@Matrix(q)
 # Quiet head reaction while keeping exact actor models, foot plants and original hand shapes.
 spin_world(r,'head',Vector((0,0,1)),math.radians(-1.1*u));spin_world(kr,'Head',Vector((1,0,0)),math.radians(1.2*u));apply_absolute(r,{**L[0],**R[0]});apply_absolute(kr,Kp[0]);pot.matrix_world=P;lip.matrix_world=P;cup.matrix_world=C
 flow=sm(21,26,t)*(1-sm(57,62,t));length=sm(21,26,t);volume+=flow;fill=.012+.047*min(1,volume/34);rad=.028+(.041-.028)*min(1,volume/34);milk.matrix_world=C;milk.location=C.translation+Vector((0,0,fill-FILL));milk.scale=(rad/RADIUS,rad/RADIUS,1.);milk.hide_render=(volume<.5);milk.keyframe_insert('hide_render',frame=f)
 start=P@SP;end=C.translation+Vector((0,0,fill+.001));active=flow>.01 and start.z>end.z+.025;stream.hide_render=not active;stream.keyframe_insert('hide_render',frame=f)
 coords=stream_geometry(start,end,max(flow,.0001),length) if active else [start]*len(verts);key=stream.shape_key_add(name=f'Native liquid {f:03d}');
 for j,v in enumerate(coords):key.data[j].co=v
 key.value=0.;key.keyframe_insert('value',frame=f-1);key.value=1.;key.keyframe_insert('value',frame=f);key.value=0.;key.keyframe_insert('value',frame=f+1)
 for rig in [r,kr]:
  for b in rig.pose.bones:
   b.rotation_mode='QUATERNION';b.keyframe_insert('location',frame=f);b.keyframe_insert('rotation_quaternion',frame=f);b.keyframe_insert('scale',frame=f)
 for o in [cup,pot,lip,milk]:
  o.rotation_mode='QUATERNION';o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_quaternion',frame=f);o.keyframe_insert('scale',frame=f)
 # Verify algebraic continuity of the actual stream start and target. Native geometry audit later.
 rows.append({'frame':f,'tilt_weight':u,'flow':flow,'active':active,'stream_start':list(start),'stream_target':list(end),'fill_depth':fill,'left_wrist':L[1],'right_wrist':R[1],'hero_wrist':Kp[1]});print('FRAME',f,round(u,3),round(flow,3),round(L[1],1),round(R[1],1),flush=True)
for o in [r,kr,cup,pot,lip,milk,stream,stream.data.shape_keys]:
 if o.animation_data and o.animation_data.action:
  for fc in o.animation_data.action.fcurves:
   for k in fc.keyframe_points:k.interpolation='CONSTANT'if fc.data_path=='hide_render'else 'LINEAR'
for o in s.objects:o.hide_viewport=hidden[o.name]
bpy.context.view_layer.update();s.frame_start=1;s.frame_end=frames;s.render.fps=24;s.render.fps_base=1;s.frame_set(1);s['review_scope']='Native pour proof in original courtyard. Both real vessels retained in supporting hands at end; no final episode or dialogue changes.';json.dump(rows,open('native_pour_timeline.json','w'),indent=2);bpy.ops.wm.save_as_mainfile(filepath=str(Path('E002_Native_Pour_Review_Candidate.blend').resolve()),compress=True)
