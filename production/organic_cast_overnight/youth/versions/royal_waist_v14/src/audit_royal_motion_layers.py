"""Actual 75 persisted Blender action frame inter-layer audit. Prior exact
motion packet readback measured body/skin/principal self; this separately
verifies true belt/principal and outer coat/leg surface triangles across every
existing 24fps diagnostic frame, not only endpoint poses."""
import bpy,sys,json
from pathlib import Path
root=Path(__file__).resolve().parents[1];o=root/'output'/'karthik'
sys.path.insert(0,str(Path(__file__).parent));from layer_motion_gate import belt_and_tunic_crosses
arm=next(x for x in bpy.data.objects if x.type=='ARMATURE')
for ob in bpy.data.objects:
 if ob.type=='MESH' and ob.data.shape_keys:
  for k in ob.data.shape_keys.key_blocks:
   if k.name!='Basis':k.value=0
frames=[]
for a in json.load(open(o/'motion_frame_contacts.json')):
 assert a['pass_frames']==25
 arm.animation_data.action=bpy.data.actions[a['action']]
 for f in range(1,26):
  bpy.context.scene.frame_set(f);bpy.context.view_layer.update()
  b,t,parts=belt_and_tunic_crosses(True)
  frames.append({'action':a['action'],'frame':f,'belt_principal_triangle_pairs':b,'outer_tunic_leg_triangle_pairs':t,'belt_by_part':parts,'pass':b+t==0})
 print(a['action'],sum(x['pass']for x in frames if x['action']==a['action']),'/25 actual layer states',flush=True)
report={'role':'karthik','frames':frames,'total_frames':len(frames),'pass_frames':sum(x['pass']for x in frames),'scope':'actual 75 saved native motion frames additional belt and outer coat layers; raw waist interior seams and full locomotion not claimed'}
(o/'motion_extra_layer_audit.json').write_text(json.dumps(report,indent=2));assert report['total_frames']==report['pass_frames']==75
