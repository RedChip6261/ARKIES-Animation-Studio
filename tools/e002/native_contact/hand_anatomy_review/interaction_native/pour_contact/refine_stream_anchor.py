import bpy,math,json,sys
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
s=bpy.context.scene;pot=bpy.data.objects['Pouring pitcher'];stream=bpy.data.objects['Actual buttermilk from pitcher spout'];A=json.load(open('stream_anchor_candidate.json'));timeline=json.load(open('native_pour_timeline.json'));x,z=A['spout'];SP=Vector((x,0,z));N=20;M=10;P0=Matrix(json.load(open('pour_start_candidate.json'))['pot']);P1=Matrix(json.load(open('fill_pose_hero_rest_clean.json'))['pot'])
# Original spout itself unchanged; tiny opening-side coordinate and tapered exterior stream avoid clay crossings.
def geom(start,end,flow,length):
 dz=max(.025,start.z-end.z);T=math.sqrt(2*dz/9.81);vel=Vector(((end.x-start.x)/T,(end.y-start.y)/T,0));out=[]
 for k in range(N+1):
  u=k/N;tt=T*u*length;pos=start+vel*tt+Vector((0,0,-.5*9.81*tt*tt));tan=(vel+Vector((0,0,-9.81*max(.01,tt)))).normalized();X=tan.cross(Vector((0,1,0)))
  if X.length<1e-6:X=tan.cross(Vector((1,0,0)))
  X.normalize();Y=tan.cross(X).normalized();rad=.0046*flow*(1-.20*u)*(1+.08*math.sin(u*12.5))*min(1,A['start_taper']+u*8)
  for j in range(M):a=2*math.pi*j/M;out.append(pos+rad*(X*math.cos(a)+Y*math.sin(a)))
 return out
for row in timeline:
 f=row['frame'];u=row['tilt_weight'];P=P0.to_quaternion().slerp(P1.to_quaternion(),u).to_matrix().to_4x4();P.translation=P0.translation.lerp(P1.translation,u);start=P@SP;end=Vector(row['stream_target']);t=f-1;u=max(0,min(1,(t-21)/5));length=u*u*(3-2*u);key=stream.data.shape_keys.key_blocks[f'Native liquid {f:03d}'];coords=geom(start,end,row['flow'],length)if row['active']else [start]*((N+1)*M)
 for i,a in enumerate(coords):key.data[i].co=a
 row['stream_start']=list(start);row['spout_local']=list(SP)
json.dump(timeline,open('native_pour_v2_timeline.json','w'),indent=2);s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(Path('E002_Native_Pour_V2_Stream.blend').resolve()),compress=True)
