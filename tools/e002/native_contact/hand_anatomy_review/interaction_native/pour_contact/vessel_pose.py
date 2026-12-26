"""Fixed native arm-link geometry for actual ARKIES pitcher/cup pose solving."""
import math,bpy,sys,numpy as np
from mathutils import Vector,Matrix,Quaternion
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from elder_native_pose import capture,basis_capture,restore,arm_aim,apply_absolute,spin_world

def solve_arm(r,sd,H,orig,swivel=None,limit=38):
 e=sd in 'lr';up=sd+'-upper_arm'if e else sd+'UpperArm';fore=sd+'-forearm'if e else sd+'Forearm';hand=sd+'-hand'if e else sd+'Hand';B=r.data.bones;S=r.pose.bones[up].head.copy();W=H.translation;a=B[up].length;b=B[fore].length;D=W-S;dist=D.length
 if not abs(a-b)+.005<dist<a+b-.005:return None
 d=D.normalized();along=(a*a-b*b+dist*dist)/(2*dist);C=S+along*d;rad=math.sqrt(max(0,a*a-along*along));pref=orig[fore].translation-C;pref-=d*pref.dot(d)
 if pref.length<1e-7:pref=Vector((0,0,-1))-d*d.dot(Vector((0,0,-1)))
 pref.normalize();Y=H.to_quaternion()@Vector((0,1,0));opt=W-Y*b-C;opt-=d*opt.dot(d);opt.normalize();angle=math.atan2(d.dot(pref.cross(opt)),pref.dot(opt));
 def q(sw):
  A=C+Quaternion(d,sw)@pref*rad;return A,math.degrees((W-A).angle(Y))
 if swivel is None:
  q0,ang=q(0)
  if ang<=limit:sw=0
  else:
   q1,a1=q(angle)
   if a1>limit:return None
   lo=0;hi=1
   for _ in range(12):
    u=(lo+hi)/2;A,ang=q(angle*u)
    if ang>limit:lo=u
    else:hi=u
   sw=angle*hi
 else:sw=math.radians(swivel)
 E,ang=q(sw)
 if ang>limit+1:return None
 out={up:arm_aim(orig[up],S,E),fore:arm_aim(orig[fore],E,W),hand:H.copy()}
 for j in range(5):
  for k in range(3):
   n=f'{sd}-finger-{j+1}-{k+1}'if e else f'{sd}Digit{j}_{k}';pa=B[n].parent.name;out[n]=out[pa]@(orig[pa].inverted()@orig[n])
 return out,ang,math.degrees(sw),(E-orig[fore].translation).length

def object_from_pose(center,q=None):
 M=(q or Quaternion()).to_matrix().to_4x4();M.translation=Vector(center);return M

def grip_hand(M,G,az=0):return M@Quaternion(Vector((0,0,1)),math.radians(az)).to_matrix().to_4x4()@G.inverted()

def lerp_matrix(A,B,u):
 M=A.to_quaternion().slerp(B.to_quaternion(),u).to_matrix().to_4x4();M.translation=A.translation.lerp(B.translation,u);return M

def mesh(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();m.calc_loop_triangles();v=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',v);M=np.array(ev.matrix_world);v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3];f=np.empty(len(m.loop_triangles)*3,dtype=np.int32);m.loop_triangles.foreach_get('vertices',f);ev.to_mesh_clear();return v,f.reshape(-1,3)
from mathutils.bvhtree import BVHTree
def bvh(v,f):
 ix,iv=np.unique(f,return_inverse=True);return BVHTree.FromPolygons(v[ix].tolist(),iv.reshape(-1,3).tolist(),all_triangles=True)
