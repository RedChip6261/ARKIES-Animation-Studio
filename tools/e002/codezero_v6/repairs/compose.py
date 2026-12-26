import bpy,sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'cloth'))
import cloth_patch
cloth_patch.apply()
s=bpy.context.scene
for a in bpy.data.sounds:
 if Path(a.filepath).name=='Conversation_D01_D02_Original_PCM.wav':a.filepath='//Conversation_D01_D02_Original_PCM.wav'
s.render.use_sequencer=False;s.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True,relative_remap=False)
