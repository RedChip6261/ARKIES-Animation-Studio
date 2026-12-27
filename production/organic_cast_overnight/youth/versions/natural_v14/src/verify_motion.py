"""A true native 25-frame contact study per solved target motion. Preserve exact
primary angle at midpoint and evaluate every Blender frame. Saves each native
action, full contact ledger, and representative C++ packets. Fails explicitly."""
import bpy,sys,json,math,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
role=sys.argv[sys.argv.index('--')+1];o=Path(__file__).resolve().parents[1]/'output'/role
R=json.load(open(o/'native.json'));src=np.load(o/'native_eval.npz')
solver=json.load(open(o/'contact_solver.json'))
arm=next(x for x in bpy.data.objects if x.type=='ARMATURE')
body=next(x for x in bpy.data.objects if x.type=='MESH' and x.name.startswith('Anatomy'))
ward=[x for x in bpy.data.objects if x.type=='MESH' and x.name.startswith(('Wardrobe','Royal','Envoy','Athlete'))]
def points(obj):
 m=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
 p=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',p);return p.reshape(-1,3)
def tri_faces_eval(obj):
 m=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;m.calc_loop_triangles()
 return [tuple(x.vertices)for x in m.loop_triangles]
def tree(obj):
 p=points(obj);f=tri_faces_eval(obj)
 return BVHTree.FromPolygons([Vector(x)for x in p],f,all_triangles=True,epsilon=0)
def principal_self(obj):
 m=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;m.calc_loop_triangles();q=points(obj)
 faces=[tuple(x.vertices)for x in m.loop_triangles];ss=[set(x)for x in faces]
 T=BVHTree.FromPolygons([Vector(v)for v in q],faces,all_triangles=True,epsilon=0)
 return int(sum(i<j and not ss[i].intersection(ss[j])for i,j in T.overlap(T)))
baseline=src['p']
report=[]
for t in solver['tests']:
 if not t['pass']:continue
 label='Motion '+t['primary']+' '+str(t['degrees'])+'deg';arm.animation_data.action=None
 components=[(t['primary'],t['axis'],t['degrees'])]+t['best']['correction']
 for frame in [1,7,13,19,25]:
  for pb in arm.pose.bones:pb.rotation_euler=(0,0,0)
  q=1-abs(frame-13)/12;q=q*q*(3-2*q)
  for name,axis,deg in components:arm.pose.bones[name].rotation_euler[axis]=math.radians(deg*q)
  for pb in arm.pose.bones:pb.keyframe_insert(data_path='rotation_euler',frame=frame,group=pb.name)
 act=arm.animation_data.action;act.name=label;act.use_fake_user=True
 frames=[]
 for f in range(1,26):
  bpy.context.scene.frame_set(f);bpy.context.view_layer.update()
  b=tree(body);bf=[set(f)for f in tri_faces_eval(body)];ss=sum(i<j and not bf[i].intersection(bf[j]) for i,j in b.overlap(b))
  cc={ob.name:len(b.overlap(tree(ob))) for ob in ward}
  cs={ob.name:principal_self(ob)for ob in ward if ob.name.startswith(('Wardrobe • physically separated leg fabric','Wardrobe • smoothly tailored collar and sleeves','Wardrobe • flared continuous woven tunic'))}
  primary=math.degrees(arm.pose.bones[t['primary']].rotation_euler[t['axis']])
  p=baseline.copy()
  for n,a,v,*_ in R['sections']:p[a:a+v]=points(bpy.data.objects[n])
  frames.append({'frame':f,'primary_angle_deg':primary,'skin_self_pairs':int(ss),'body_clothing_pairs':sum(cc.values()),'principal_cloth_self_pairs':sum(cs.values()),'cloth_self_by_part':cs,'by_part':cc,'max_mm':float(np.linalg.norm(p-baseline,axis=1).max()*1000)})
  if f in [1,7,13,19,25]:
   key=t['primary']+'_'+str(t['degrees']);np.savez_compressed(o/f'motion_{key}_{f:02d}.npz',p=p,tri=src['tri'],c=src['c'])
 assert abs(frames[12]['primary_angle_deg']-t['degrees'])<1.e-4
 rec={'action':label,'requested_midpoint_deg':t['degrees'],'frames':frames,'pass_frames':sum(x['skin_self_pairs']+x['body_clothing_pairs']+x['principal_cloth_self_pairs']==0 for x in frames)}
 report.append(rec);(o/'motion_frame_contacts.json').write_text(json.dumps(report,indent=2))
 print(label,rec['pass_frames'],'/25',flush=True)
 arm.animation_data.action=None
for pb in arm.pose.bones:pb.rotation_euler=(0,0,0)
bpy.context.scene.frame_set(1);bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(o/(role+'_motion_study.blend')),compress=True)
