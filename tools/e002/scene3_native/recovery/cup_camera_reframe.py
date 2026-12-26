import bpy as b
from mathutils import Vector
from pathlib import Path
r=Path(__file__).resolve().parent;s=b.context.scene;O=b.data.objects
c=O['S3_03 Krishna waits without sip'];c.location=(-.9,-1.7,1.15);c.rotation_euler=(Vector((-.23,-.23,.99))-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=44
s.frame_set(1);b.context.view_layer.update();b.ops.wm.save_as_mainfile(filepath=str(r/'E002_S3_Opening_Stove_V6_Camera_Candidate.blend'))
s.frame_set(220);s.render.filepath=str(r/'S3_Stove_V6_F0220.png');b.ops.render.render(write_still=True)
