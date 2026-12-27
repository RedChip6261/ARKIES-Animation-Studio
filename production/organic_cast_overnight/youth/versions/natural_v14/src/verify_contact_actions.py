"""Reopen persisted native action library and independently evaluate each
contact-corrected animation pose at its keyframe, save exact C++ packet."""
import bpy,sys,math,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
role=sys.argv[sys.argv.index('--')+1];o=Path(__file__).resolve().parents[1]/'output'/role
R=json.load(open(o/'native.json'));sys.path.insert(0,str(Path(__file__).parent));from layer_motion_gate import upper_drape_cross,belt_and_tunic_crosses;waist=R['garment']['waist'];source=np.load(o/'native_eval.npz')
report=json.load(open(o/'contact_solver.json'))
arm=next(x for x in bpy.data.objects if x.type=='ARMATURE')
body=next(x for x in bpy.data.objects if x.type=='MESH' and x.name.startswith('Anatomy'))
def evalpts(obj):
 m=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
 q=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',q)
 return q.reshape(-1,3)
def tri_faces_eval(obj):
 m=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;m.calc_loop_triangles()
 return [tuple(x.vertices)for x in m.loop_triangles]
def principal_self(obj):
 m=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;m.calc_loop_triangles();q=evalpts(obj)
 faces=[tuple(x.vertices)for x in m.loop_triangles];ss=[set(x)for x in faces]
 T=BVHTree.FromPolygons([Vector(v)for v in q],faces,all_triangles=True,epsilon=0)
 return int(sum(i<j and not ss[i].intersection(ss[j])for i,j in T.overlap(T)))
proof=[]
for i,t in enumerate(report['tests']):
 if not t['pass']:continue
 act='Contact-safe '+t['primary']+' '+str(t['degrees'])+' deg'
 if act not in bpy.data.actions:raise RuntimeError('Missing persisted action '+act)
 arm.animation_data.action=bpy.data.actions[act];bpy.context.scene.frame_set(1);bpy.context.view_layer.update()
 angle=math.degrees(arm.pose.bones[t['primary']].rotation_euler[t['axis']])
 assert abs(angle-t['degrees'])<1.e-4,(angle,t['degrees'])
 P=source['p'].copy()
 for sec in R['sections']:
  n,a,b,*_=sec
  obj=bpy.data.objects[n]
  P[a:a+b]=evalpts(obj)
 bf=tri_faces_eval(body);fsets=[set(x)for x in bf];tree=BVHTree.FromPolygons([Vector(v)for v in evalpts(body)],bf,all_triangles=True,epsilon=0)
 sp=sum(i<j and not fsets[i].intersection(fsets[j])for i,j in tree.overlap(tree))
 cloth={};cs={}
 for ob in bpy.data.objects:
  if ob.type!='MESH' or not ob.name.startswith(('Wardrobe','Royal','Envoy','Athlete')):continue
  q=evalpts(ob);f=tri_faces_eval(ob)
  cloth[ob.name]=len(tree.overlap(BVHTree.FromPolygons([Vector(v)for v in q],f,all_triangles=True,epsilon=0)))
  if ob.name.startswith(('Wardrobe • physically separated leg fabric','Wardrobe • smoothly tailored collar and sleeves','Wardrobe • flared continuous woven tunic')):cs[ob.name]=principal_self(ob)
 np.savez_compressed(o/f'contact_action_{i}.npz',p=P,tri=source['tri'],c=source['c'])
 layern,layerupper,layerraw=upper_drape_cross(waist,True);belt,coat,beltparts=belt_and_tunic_crosses(True)
 proof.append({'belt_layer_pairs':belt,'outer_tunic_layer_pairs':coat,'belt_layer_by_part':beltparts,'upper_drape_layer_pairs':layern,'upper_drape_by_part':layerupper,'raw_drape_layer_pairs_by_part':layerraw,'action':act,'primary_angle_deg':angle,'body_self_pairs':int(sp),'body_clothing_pairs':sum(cloth.values()),'principal_cloth_self_pairs':sum(cs.values()),'cloth_self_by_part':cs,'by_part':cloth,'packet':f'contact_action_{i}.npz','pass':not(sp+sum(cloth.values())+sum(cs.values())+layern+belt+coat)})
(o/'contact_action_readback.json').write_text(json.dumps(proof,indent=2))
print(proof,flush=True)
