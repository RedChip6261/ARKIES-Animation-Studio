"""Independent actual articulated finger target test on final integrated native
asset, including true body skin self-intersections (not only body/cloth).
Two authored controls at exact requested angles. Not arbitrary grip certification."""
import bpy,sys,math,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
role=sys.argv[sys.argv.index('--')+1];o=Path(__file__).resolve().parents[1]/'output'/role
sys.path.insert(0,str(Path(__file__).parent));from layer_motion_gate import upper_drape_cross,belt_and_tunic_crosses
waist=json.load(open(o/'native.json'))['garment']['waist']
arm=next(x for x in bpy.data.objects if x.type=='ARMATURE')
body=next(x for x in bpy.data.objects if x.type=='MESH' and x.name.startswith('Anatomy'))
ward=[x for x in bpy.data.objects if x.type=='MESH' and x.name.startswith(('Wardrobe','Royal','Envoy','Athlete'))]
def evalmesh(obj):
 m=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;m.calc_loop_triangles()
 q=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',q);q=q.reshape(-1,3)
 f=[tuple(t.vertices)for t in m.loop_triangles]
 T=BVHTree.FromPolygons([Vector(v)for v in q],f,all_triangles=True,epsilon=0)
 return q,f,T
def nonadj(T,f):
 sets=[set(x)for x in f]
 return int(sum(i<j and not sets[i].intersection(sets[j])for i,j in T.overlap(T)))
def clear():
 if arm.animation_data:arm.animation_data.action=None
 for pb in arm.pose.bones:pb.rotation_mode='XYZ';pb.rotation_euler=(0,0,0)
 for ob in bpy.data.objects:
  if ob.type=='MESH' and ob.data.shape_keys:
   for k in ob.data.shape_keys.key_blocks:
    if k.name!='Basis':k.value=0
 bpy.context.view_layer.update()
clear();rest,rf,rt=evalmesh(body)
bc={};bs={}
for ob in ward:
 _,cf,ct=evalmesh(ob);bc[ob.name]=len(rt.overlap(ct))
 if ob.name.startswith(('Wardrobe • physically separated leg fabric','Wardrobe • smoothly tailored collar and sleeves','Wardrobe • flared continuous woven tunic')):bs[ob.name]=nonadj(ct,cf)
layern,layerupper,layerraw=upper_drape_cross(waist,True);belt,coat,beltparts=belt_and_tunic_crosses(True)
report={'native_neutral_belt_layer_pairs':belt,'native_neutral_outer_tunic_layer_pairs':coat,'native_neutral_belt_layer_by_part':beltparts,'native_neutral_upper_drape_layer_pairs':layern,'native_neutral_upper_drape_by_part':layerupper,'native_neutral_raw_drape_layer_pairs':layerraw,'role':role,'native_neutral_skin_self_triangle_pairs':nonadj(rt,rf),'native_neutral_body_clothing_triangle_pairs':sum(bc.values()),'native_neutral_principal_cloth_self_triangle_pairs':sum(bs.values()),'native_neutral_body_cloth_by_part':bc,'native_neutral_cloth_self_by_part':bs,'targets':[]}
for name,ang in [('RFinger2_2',23),('LFinger3_2',22)]:
 clear();arm.pose.bones[name].rotation_euler.x=math.radians(ang);bpy.context.view_layer.update()
 p,f,T=evalmesh(body);ss=nonadj(T,f);cc={};cs={}
 for ob in ward:
  q,cf,ct=evalmesh(ob);cc[ob.name]=len(T.overlap(ct))
  if ob.name.startswith(('Wardrobe • physically separated leg fabric','Wardrobe • smoothly tailored collar and sleeves','Wardrobe • flared continuous woven tunic')):cs[ob.name]=nonadj(ct,cf)
 d=np.linalg.norm(p-rest,axis=1)
 layern,layerupper,layerraw=upper_drape_cross(waist,True);belt,coat,beltparts=belt_and_tunic_crosses(True)
 rec={'belt_layer_pairs':belt,'outer_tunic_layer_pairs':coat,'belt_layer_by_part':beltparts,'upper_drape_layer_pairs':layern,'upper_drape_by_part':layerupper,'raw_drape_layer_pairs':layerraw,'bone':name,'exact_angle_deg':math.degrees(arm.pose.bones[name].rotation_euler.x),'moved_vertices':int(np.sum(d>.00005)),'max_mm':float(d.max()*1000),'skin_self_triangle_pairs':ss,'body_clothing_triangle_pairs':sum(cc.values()),'principal_cloth_self_triangle_pairs':sum(cs.values()),'by_part':cc,'pass':not(ss+sum(cc.values())+sum(cs.values())+layern+belt+coat)}
 report['targets'].append(rec)
clear();report['neutral_restore_error_m']=float(np.abs(evalmesh(body)[0]-rest).max());(o/'finger_contact_qa.json').write_text(json.dumps(report,indent=2))
print(role,'FINGER TEST',[(x['bone'],x['pass'],x['skin_self_triangle_pairs'],x['body_clothing_triangle_pairs'],x['principal_cloth_self_triangle_pairs'])for x in report['targets']],flush=True)
