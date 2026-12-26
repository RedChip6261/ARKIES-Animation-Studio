"""Scope: three actual static diagnostic views, no motion and no quality approval.
Proceed only because all external and pre-thickness gates passed; remaining full shell self quantified."""
import bpy,math,json
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent;q=json.loads((P/'seated_outward_safe_qa.json').read_text());assert not any(q['final'][k]for k in ['skin','layer','seat','legs','floor'])and not any(q['prethick'].values())and not q['blouse_skin']and not q['blouse_self']
s=bpy.context.scene;s.frame_set(32);bpy.context.view_layer.update();r=bpy.data.objects['Lakshmi armature'];F=Vector((-.858,-.514,0)).normalized();L=Vector((0,0,1)).cross(F);U=Vector((0,0,1));pp=r.pose.bones['pelvis'].head.copy()
s.cycles.samples=6;s.cycles.use_denoising=False;s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100;s.render.use_sequencer=False;s.render.image_settings.file_format='PNG'
for a,name in [(28,'threequarter'),(86,'side'),(155,'rear')]:
 c=s.camera;c.animation_data_clear();d=F*math.cos(math.radians(a))+L*math.sin(math.radians(a));t=pp.copy();t.z=.63;t+=F*.08;c.location=t+d*2.6+U*.2;c.rotation_mode='QUATERNION';c.rotation_quaternion=(t-c.location).to_track_quat('-Z','Y');c.data.lens=40;s.render.filepath=str(P/f'Seated_OutwardSafe_{name}.png');bpy.ops.render.render(write_still=True)
