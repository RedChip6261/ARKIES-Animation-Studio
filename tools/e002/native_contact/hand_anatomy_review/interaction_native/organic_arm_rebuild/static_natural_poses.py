"""Actual armature diagnostic positions: natural open-rest and gently cupped
hand, elbow 55 degrees and wrist 30 degrees. No new animation or saved pose keys.
"""
import math,bpy,numpy as np
from mathutils import Vector,Quaternion,Matrix
def rotate_at(p,q,pt):
 p.matrix=Matrix.Translation(pt)@q.to_matrix().to_4x4()@Matrix.Translation(-pt)@p.matrix
 bpy.context.view_layer.update()
def capture(r):
 return (r.animation_data.action if r.animation_data else None,{p.name:p.matrix_basis.copy()for p in r.pose.bones},r.data.pose_position)
def restore(r,cap):
 act,base,pos=cap
 if r.animation_data:r.animation_data.action=act
 for pb in r.pose.bones:pb.matrix_basis=base[pb.name]
 r.data.pose_position=pos;bpy.context.view_layer.update()
def controlled(r,pose):
 if r.animation_data:r.animation_data.action=None
 r.data.pose_position='POSE'
 for p in r.pose.bones:p.rotation_mode='QUATERNION';p.matrix_basis=Matrix.Identity(4)
 bpy.context.view_layer.update();B=r.data.bones;P=r.pose.bones
 # For isolated diagnostics, naturally abduct each entire arm from torso.
 for sd,sg in [('l',1),('r',-1)]:
  up=P[sd+'-upper_arm'];old=(up.tail-up.head).normalized();goal=Vector((sg*.94,-.18,-.28)).normalized();q=old.rotation_difference(goal);rotate_at(up,q,up.head.copy())
  elbow=P[sd+'-forearm'];U=(up.tail-up.head).normalized();F=(elbow.tail-elbow.head).normalized();a=U.cross(F)
  if a.length<1e-6:a=Vector((0,0,1))
  desire=Quaternion(a.normalized(),math.radians(24 if pose=='neutral' else 55))@U
  rotate_at(elbow,F.rotation_difference(desire),elbow.head.copy())
  hand=P[sd+'-hand'];W=hand.head.copy();M=P[sd+'-finger-3-1'].head.copy();I=P[sd+'-finger-2-1'].head.copy();L=P[sd+'-finger-5-1'].head.copy();Y=(M-W).normalized();X=I-L;X-=Y*X.dot(Y);X.normalize();Z=X.cross(Y).normalized();Pdir=Z*(1 if(P[sd+'-finger-1-3'].tail-W).dot(Z)>0 else -1);F=(elbow.tail-elbow.head).normalized()
  # controlled wrist flex is modest, with no extreme reverse bent wrist.
  p=Pdir-F*Pdir.dot(F);p.normalize();ang=math.radians(6 if pose=='neutral' else 30);target=F*math.cos(ang)+p*math.sin(ang);rotate_at(hand,Y.rotation_difference(target),W)
  if pose!='neutral':
   w=B[sd+'-hand'].head_local;m=B[sd+'-finger-3-1'].head_local;i=B[sd+'-finger-2-1'].head_local;l=B[sd+'-finger-5-1'].head_local;y=(m-w).normalized();x=i-l;x-=y*x.dot(y);x.normalize();z=x.cross(y).normalized();palmar=z*(1 if(B[sd+'-finger-1-3'].tail_local-w).dot(z)>0 else -1)
   angles={2:(13,24,9),3:(16,28,11),4:(20,32,13),5:(23,34,14)}
   for f in range(2,6):
    for j in range(1,4):
     b=P[f'{sd}-finger-{f}-{j}'];axis=(b.bone.tail_local-b.bone.head_local).normalized().cross(palmar).normalized();local=b.bone.matrix_local.to_quaternion().inverted()@axis;b.rotation_quaternion=Quaternion(local,math.radians(angles[f][j-1]))
   # Natural thumb opposition mild, independently articulating its own links.
   b=P[sd+'-finger-1-1'];dr=(b.bone.tail_local-b.bone.head_local).normalized();tar=(B[sd+'-finger-2-1'].head_local-b.bone.head_local).normalized();q=Quaternion().slerp(dr.rotation_difference(tar),.30);R=b.bone.matrix_local.to_quaternion();b.rotation_quaternion=R.inverted()@q@R
   for j,ang0 in [(2,8),(3,10)]:
    b=P[f'{sd}-finger-1-{j}'];axis=(b.bone.tail_local-b.bone.head_local).normalized().cross(palmar).normalized();local=b.bone.matrix_local.to_quaternion().inverted()@axis;b.rotation_quaternion=Quaternion(local,math.radians(ang0))
  bpy.context.view_layer.update()
