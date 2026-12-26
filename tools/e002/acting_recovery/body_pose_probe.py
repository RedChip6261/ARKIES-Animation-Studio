import bpy, math,json
from pathlib import Path
from mathutils import Vector,Quaternion,Matrix
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;s=bpy.context.scene;r=bpy.data.objects['Lakshmi armature']
def move_side(sd,amp):
 b=r.pose.bones;u=b[sd+'-upper_arm'];f=b[sd+'-forearm'];h=b[sd+'-hand']
 S=u.head.copy();E=f.head.copy();W=h.head.copy();mu=u.matrix.copy();mf=f.matrix.copy();mh=h.matrix.copy()
 # Small purposeful upper-body shoulder lead, elbow follows, right relaxed hand settles away from hero.
 if sd=='l':S1=S+Vector((-.002,0,.004))*amp;W1=W.copy();pole_angle=math.radians(-6)*amp
 else:S1=S+Vector((.002,-.001,-.003))*amp;W1=W+Vector((.006,-.003,-.006))*amp;pole_angle=math.radians(7)*amp
 L1=(E-S).length;L2=(W-E).length;d=(W1-S1).length;axis=(W1-S1).normalized()
 a=(L1*L1-L2*L2+d*d)/(2*d);rad=math.sqrt(max(0,L1*L1-a*a))
 pole=(E-S1)-(E-S1).dot(axis)*axis;pole=Quaternion(axis,pole_angle)@pole.normalized()
 E1=S1+axis*a+pole*rad
 def align(mat,v0,v1,pos):
  q=v0.normalized().rotation_difference(v1.normalized());rot=q.to_matrix().to_4x4()@mat;rot.translation=pos;return rot
 u.matrix=align(mu,E-S,E1-S1,S1);bpy.context.view_layer.update()
 f.matrix=align(mf,W-E,W1-E1,E1);bpy.context.view_layer.update()
 mh.translation=W1;h.matrix=mh;bpy.context.view_layer.update()
 return {'shoulder_mm':(S1-S).length*1000,'elbow_mm':(E1-E).length*1000,'wrist_mm':(h.head-W).length*1000,'wrist_target_error_mm':(h.head-W1).length*1000,'arm_length_delta_mm':abs((f.head-u.head).length-L1)*1000,'fore_length_delta_mm':abs((h.head-f.head).length-L2)*1000}
def tree(o,dg):
 ev=o.evaluated_get(dg);m=ev.to_mesh();t=BVHTree.FromPolygons([ev.matrix_world@v.co for v in m.vertices],[tuple(p.vertices)for p in m.polygons]);ev.to_mesh_clear();return t
names=['Lakshmi connected fitted blouse','Lakshmi continuous woven saree ribbon','Lakshmi master collision reference • full unmasked skin','Lakshmi unique elderly female body','E002 / 008 • animated geometry']
rows=[]
for frame in [20,40,72,96,105]:
 s.frame_set(frame);bpy.context.view_layer.update();bs={b.name:b.matrix_basis.copy()for b in r.pose.bones}
 for a in [0,.5,1.]:
  for b in r.pose.bones:b.matrix_basis=bs[b.name]
  bpy.context.view_layer.update();metrics={sd:move_side(sd,a)for sd in 'lr'}
  dg=bpy.context.evaluated_depsgraph_get();t=[tree(bpy.data.objects[n],dg)for n in names]
  ov={'shirt_skin':len(t[0].overlap(t[2])),'pallu_skin':len(t[1].overlap(t[2])),'shirt_hero':len(t[0].overlap(t[4])),'pallu_hero':len(t[1].overlap(t[4])),'actor':len(t[3].overlap(t[4])),'global_layer':len(t[0].overlap(t[1]))}
  rows.append({'frame':frame,'amplitude':a,'arm':metrics,'overlaps':ov});print('POSE',frame,a,metrics,ov,flush=True)
(P/'body_pose_probe.json').write_text(json.dumps(rows,indent=2))
