"""Anatomical native elder pose utility, fixed actual CC0 link lengths."""
import math,bpy
from mathutils import Vector,Quaternion,Matrix

def capture(r):return {p.name:p.matrix.copy()for p in r.pose.bones}
def basis_capture(r):return {p.name:p.matrix_basis.copy()for p in r.pose.bones}
def restore(r,b):
 for p in r.pose.bones:p.matrix_basis=b[p.name]
 bpy.context.view_layer.update()
def smooth(a,b,t):
 t=max(0.,min(1.,(t-a)/(b-a)));return t*t*(3-2*t)
def spin_world(r,name,axis,angle):
 p=r.pose.bones[name];m=p.matrix.copy();h=m.translation.copy();q=Quaternion(axis,angle);m=Matrix.Translation(h)@q.to_matrix().to_4x4()@Matrix.Translation(-h)@m;p.matrix=m;bpy.context.view_layer.update()
def lean(r,deg,direction=Vector((-.65,-.75,0))):
 axis=Vector((0,0,1)).cross(direction.normalized()).normalized()
 # Continuous trunk rotation about the actual spine, not detached shoulders.
 for n,w in [('spine-4',.40),('spine-3',.35),('spine-2',.25)]:spin_world(r,n,axis,math.radians(deg*w))
def arm_aim(old,start,end):
 q=old.to_quaternion();axis=q@Vector((0,1,0));rot=axis.rotation_difference((end-start).normalized())@q;m=rot.to_matrix().to_4x4();m.translation=start;return m

def arm_target(r,sd,orig,H,swivel=0,shoulder=None):
 b=r.data.bones;P=r.pose.bones;S=shoulder.copy()if shoulder is not None else P[sd+'-upper_arm'].head.copy();W=H.translation.copy();E0=orig[sd+'-forearm'].translation.copy();a=b[sd+'-upper_arm'].length;c=b[sd+'-forearm'].length;D=W-S;dist=D.length
 if dist>=a+c-.001 or dist<=abs(a-c)+.001:raise ValueError(f'{sd} native target out of reach {dist:.5f}, allowed {a+c:.5f}')
 axis=D.normalized();along=(a*a-c*c+dist*dist)/(2*dist);C=S+axis*along;rad=math.sqrt(max(0,a*a-along*along));pole=E0-C;pole-=axis*pole.dot(axis);pole.normalize();E=C+(Quaternion(axis,math.radians(swivel))@pole)*rad
 out={sd+'-upper_arm':arm_aim(orig[sd+'-upper_arm'],S,E),sd+'-forearm':arm_aim(orig[sd+'-forearm'],E,W),sd+'-hand':H.copy()}
 for fi in range(1,6):
  for j in range(1,4):
   n=f'{sd}-finger-{fi}-{j}';pn=b[n].parent.name;rel=orig[pn].inverted()@orig[n];out[n]=out[pn]@rel
 return out

def apply_absolute(r,targets):
 old=capture(r);B=r.data.bones;P=r.pose.bones;m={**old,**targets}
 for pb in P:
  n=pb.name
  if n not in targets:continue
  b=pb.bone;pa=b.parent;kwargs={}if pa is None else {'parent_matrix':m[pa.name],'parent_matrix_local':pa.matrix_local};pb.rotation_mode='QUATERNION';pb.matrix_basis=b.convert_local_to_pose(m[n],b.matrix_local,invert=True,**kwargs)
 bpy.context.view_layer.update()

def shifted(M,offset,ang=0,axis=Vector((0,0,1))):
 h=M.translation.copy();q=Quaternion(axis,math.radians(ang));return Matrix.Translation(h+offset)@q.to_matrix().to_4x4()@Matrix.Translation(-h)@M

def pelvis_sink(r,dz,orig,forward=Vector((-.65,-.75,0)),shift=.0):
 """Subtle weight transfer/sink. Foot rotations and actual original pose leg
 lengths remain pinned; solve only hips/knees, no stance-foot sliding."""
 p=r.pose.bones['pelvis'];m=p.matrix.copy();m.translation+=Vector((0,0,-dz))+forward.normalized()*shift;p.matrix=m;bpy.context.view_layer.update();out={}
 for sd in 'lr':
  n1=sd+'-thigh';n2=sd+'-shin';n3=sd+'-foot';S=r.pose.bones[n1].head.copy();A=orig[n3].translation.copy();E0=orig[n2].translation.copy();a=(orig[n1].translation-E0).length;b=(E0-A).length;D=A-S;dist=D.length
  if dist>=a+b-.0001:raise ValueError('Planted leg unreachable')
  axis=D.normalized();along=(a*a-b*b+dist*dist)/(2*dist);C=S+axis*along;rad=math.sqrt(max(0,a*a-along*along));pole=E0-C;pole-=axis*pole.dot(axis);pole.normalize();E=C+pole*rad
  M1=arm_aim(orig[n1],S,E);M2=arm_aim(orig[n2],E,A)
  for k in range(3):M1[k][1]*=a/r.data.bones[n1].length;M2[k][1]*=b/r.data.bones[n2].length
  out.update({n1:M1,n2:M2,n3:orig[n3]})
 apply_absolute(r,out)
