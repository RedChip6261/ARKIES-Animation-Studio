"""Independent final file readback: exact native neutral and all saved
expression pose vertex packet comparisons. For Karthik verify every frame of
persisted motion actions against the prior geometrically validated packets."""
import bpy,sys,json,numpy as np
from pathlib import Path
role=sys.argv[sys.argv.index('--')+1];root=Path(__file__).resolve().parents[1];o=root/'output'/role
r=json.load(open(o/'native.json'));src=np.load(o/'native_eval.npz');eq=json.load(open(o/'expression_qa.json'));arm=next(x for x in bpy.data.objects if x.type=='ARMATURE')
def clear():
 if arm.animation_data:arm.animation_data.action=None
 for pb in arm.pose.bones:pb.rotation_mode='XYZ';pb.rotation_euler=(0,0,0)
 for ob in bpy.data.objects:
  if ob.type=='MESH' and ob.data.shape_keys:
   for k in ob.data.shape_keys.key_blocks:
    if k.name!='Basis':k.value=0
 bpy.context.view_layer.update()
def evaluated():
 dg=bpy.context.evaluated_depsgraph_get();P=src['p'].copy()
 for n,a,v,*_ in r['sections']:
  m=bpy.data.objects[n].evaluated_get(dg).data;q=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',q);P[a:a+v]=q.reshape(-1,3)
 return P
clear();neutral=float(np.abs(evaluated()-src['p']).max());proof={'role':role,'native_neutral_max_error_m':neutral,'actions':[x.name for x in bpy.data.actions],'expressions':[],'motion_frames':[]}
for t in eq['tests']:
 clear()
 for ob in bpy.data.objects:
  if ob.type=='MESH' and ob.data.shape_keys and t['expression'] in ob.data.shape_keys.key_blocks:ob.data.shape_keys.key_blocks[t['expression']].value=1
 bpy.context.view_layer.update();P=evaluated();Q=np.load(o/t['packet'])['p']
 error=float(np.abs(P-Q).max());proof['expressions'].append({'expression':t['expression'],'max_readback_error_m':error,'pass':error<1.e-7})
clear()
if role=='karthik':
 f=0
 for a in json.load(open(o/'motion_frame_contacts.json')):
  if a['pass_frames']!=25:continue
  arm.animation_data.action=bpy.data.actions[a['action']]
  for i in range(1,26):
   bpy.context.scene.frame_set(i);bpy.context.view_layer.update();P=evaluated();Q=np.load(root/'work'/('motionframes_'+role)/f'{f:04d}.npy')
   e=float(np.abs(P-Q).max());proof['motion_frames'].append({'action':a['action'],'frame':i,'max_readback_error_m':e,'pass':e<1.e-7});f+=1
clear();proof['passed']=neutral<1.e-7 and all(x['pass'] for x in proof['expressions']+proof['motion_frames'])
(o/'integrated_readback.json').write_text(json.dumps(proof,indent=2))
print(role,'INTEGRATED READBACK',proof['passed'], 'expressions',sum(x['pass']for x in proof['expressions']),len(proof['expressions']),'motion',sum(x['pass']for x in proof['motion_frames']),len(proof['motion_frames']),flush=True)
assert proof['passed']
