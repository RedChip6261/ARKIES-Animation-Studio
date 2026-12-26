import bpy
from pathlib import Path
P=Path(__file__).resolve().parent;o=bpy.data.objects['Lakshmi connected fitted blouse'];o.shape_key_clear()
s=bpy.context.scene;s['REVIEW_SCOPE']='D01 4s connected orbital facial/courtyard candidate; original verified blouse geometry and original arm/body/hand actions preserved; failed local fold trial removed'
bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_Connected_Face_D01_4s_Candidate.blend'),compress=True)
