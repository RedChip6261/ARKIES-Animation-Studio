import bpy,json,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent
files={
'opening':P.parent/'motion/conversation_native/garment_constraint_rebuild/E002_Coherent_LiveSurface_Refined_Review.blend',
'pour':P.parent/'motion/pour_contact/E002_Native_Pour_Final_Review.blend',
'thread':P.parent/'motion/organic_contact/E002_Organic_Arm_Contact_Final_Review.blend',
'cup':P.parent/'motion/pour_contact/E002_Cup_Handoff_Sip_Final_Review.blend'}
out={}
for k,p in files.items():
 bpy.ops.wm.open_mainfile(filepath=str(p))
 out[k]={'name':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'size_bytes':p.stat().st_size,
 'scene_frames':[bpy.context.scene.frame_start,bpy.context.scene.frame_end],'fps':bpy.context.scene.render.fps,
 'libraries':[{'name':x.name,'filepath':x.filepath}for x in bpy.data.libraries],
 'images':[{'name':x.name,'source':x.source,'filepath':x.filepath,'packed':bool(x.packed_file)}for x in bpy.data.images if x.source=='FILE'],
 'sounds':[{'name':x.name,'filepath':x.filepath,'packed':bool(x.packed_file)}for x in bpy.data.sounds],
 'fonts':[{'name':x.name,'filepath':x.filepath,'packed':bool(x.packed_file)}for x in bpy.data.fonts if not x.name=='Bfont']}
 print('SOURCE',k,out[k],flush=True)
(P/'source_dependencies.json').write_text(json.dumps(out,indent=2))
