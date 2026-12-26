import bpy
from pathlib import Path
s=bpy.context.scene;s.frame_start=18;s.frame_end=144;s.frame_set(18);s['review_scope']='Native cup handoff, actual grip opening and isolated sip, frames 18–144. Earlier lap-to-reach lead-in outside reviewed scope, not approved. Canonical S2 handoff and S3 wait unchanged.';bpy.ops.wm.save_as_mainfile(filepath=str(Path('E002_Cup_Handoff_Sip_Scoped_Review.blend').resolve()),compress=True)
