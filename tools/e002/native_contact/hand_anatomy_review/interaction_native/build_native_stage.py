import bpy,sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from native_krishna import bind_existing_krishna
from hand_anatomy_targeted import apply_anatomy
s=bpy.context.scene;s.frame_set(1);bpy.context.view_layer.update();elder=next(o for o in s.objects if o.type=='ARMATURE');body=next(o for o in s.objects if o.name.startswith('Lakshmi unique'));proxy=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));hero=next(o for o in s.objects if o.name.endswith('animated geometry'))
r=apply_anatomy(body,elder,proxy);print('APPROVED_ANATOMY',r['changed_vertices'],r['changed_binding_vertices'],flush=True);assert r['changed_vertices']==3538 and r['changed_binding_vertices']==1526
rig,comp,receipt=bind_existing_krishna(hero,s);print('NATIVE_HERO',receipt,flush=True);Path('native_stage_receipt.json').write_text(json.dumps(receipt,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(Path('native_two_actor_stage.blend').resolve()),compress=True)
