"""Small matched-camera proof only; no full production render."""
import bpy,json
from pathlib import Path
P=Path(__file__).resolve().parent;s=bpy.context.scene
s.render.use_sequencer=False;s.render.resolution_x=180;s.render.resolution_y=320;s.render.resolution_percentage=100;s.cycles.samples=4;s.cycles.use_denoising=False;s.render.use_persistent_data=True;s.render.image_settings.file_format='PNG'
s.frame_set(15);bpy.context.view_layer.update();cm=s.camera.matrix_world.copy();lens=s.camera.data.lens;s.camera.animation_data_clear();s.camera.data.animation_data_clear()
s.camera.matrix_world=cm;s.camera.data.lens=lens
# Evaluate exact native mesh collision at every frame of this proof.
exec((P/'audit_body_v2.py').read_text().split('\nrows=[]')[0])
d=P/'v2_motion_frames';d.mkdir(exist_ok=True);E=bpy.data.objects['Lakshmi armature'];H=bpy.data.objects['Krishna actual source native rig'];rows=[]
for f in range(49,109):
 s.frame_set(f);bpy.context.view_layer.update()
 gap=(E.pose.bones['head'].head-E.pose.bones['neck'].tail).length*1000
 assert gap<.002,('neck',f,gap)
 ps={r.name:{n: list(r.pose.bones[n].head) for n in names} for r,names in [(E,['l-hand','r-hand','l-forearm','r-forearm','head','spine-1','l-foot','r-foot']),(H,['NearHand','FarHand','NearForearm','FarForearm','Head','Chest','NearFoot','FarFoot'])]}
 a=audit();rows.append({'frame':f,'gap_mm':gap,'points':ps,'collision':a})
 if any(a[k] for k in ('full_actor','elder_interhands','skin_saree','skin_blouse','saree_vs_krishna','blouse_vs_krishna')) or any(a['elder_self'].values()) or any(a['elder_hand_to_torso'].values()):
  (P/'motion_v2_pose_replay_FAILED.json').write_text(json.dumps(rows,indent=2));raise RuntimeError(('collision',f,a))
 s.render.filepath=str(d/f'{f:04d}.png');bpy.ops.render.render(write_still=True);print('NATIVE24_BODY',f,flush=True)
(P/'motion_v2_pose_replay.json').write_text(json.dumps(rows,indent=2))
