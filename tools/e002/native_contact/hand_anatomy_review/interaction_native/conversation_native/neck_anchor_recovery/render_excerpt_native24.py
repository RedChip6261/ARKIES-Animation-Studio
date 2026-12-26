"""Only short source frames 88..216. Native 24fps, no interpolation, no full episode."""
import bpy,json,math
from pathlib import Path
P=Path(__file__).resolve().parent;s=bpy.context.scene;s.render.resolution_x=180;s.render.resolution_y=320;s.render.resolution_percentage=100;s.cycles.samples=5;s.cycles.use_denoising=False;s.render.use_persistent_data=True;s.render.use_sequencer=False;s.render.image_settings.file_format='PNG'
out=P/'excerpt_frames_native24';out.mkdir(exist_ok=True);er=bpy.data.objects['Lakshmi armature'];hr=bpy.data.objects['Krishna actual source native rig']
rows=[]
for f in range(88,217):
 s.frame_set(f);bpy.context.view_layer.update()
 gap=(er.pose.bones['head'].head-er.pose.bones['neck'].tail).length*1000;assert gap<.002,('head disconnected',f,gap)
 # Save exact hand/finger world-space endpoint positions (nonhead chain) for per-frame continuity.
 hands={}
 for name,r in [('elder',er),('hero',hr)]:
  hands[name]={b.name:[tuple(r.matrix_world@b.head),tuple(r.matrix_world@b.tail)]for b in r.pose.bones if any(x in b.name.lower()for x in ('hand','finger','wrist','forearm'))}
 rows.append({'source_frame':f,'head_gap_mm':gap,'hands':hands})
 path=out/f'{f:04d}.png'
 if path.exists() and path.read_bytes().endswith(b'IEND\xaeB`\x82'):continue
 s.render.filepath=str(path);bpy.ops.render.render(write_still=True);print('NATIVE24_FRAME_DONE',f,flush=True)
(P/'excerpt_native24_pose_replay.json').write_text(json.dumps(rows,indent=2))
