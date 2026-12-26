import bpy,math
from pathlib import Path
P=Path(__file__).resolve().parent;s=bpy.context.scene;s.frame_set(198);bpy.context.view_layer.update()
o=bpy.data.objects['Lakshmi connected fitted blouse'];base=o.shape_key_add(name='Basis',from_mix=False);key=o.shape_key_add(name='Underarm tailored connected fold relaxation',from_mix=False)
for i,v in enumerate(o.data.vertices):
 x,y,z=v.co;w=math.exp(-((x+.130)/.023)**2-((y-.010)/.038)**2-((z-1.109)/.045)**2)
 if x>-.075 or w<.05:w=0
 key.data[i].co=v.co+v.normal*(.012*w)
key.value=1.
bpy.context.view_layer.update()
s['REVIEW_SCOPE']='V4 + connected blouse fold static f198; source contact animations not changed; no full-motion certification'
bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_Acting_V4_Cloth_Static_Candidate.blend'),compress=True)
s.render.filepath=str(P/'matched_stills/candidate_v4_aimed_0198_cloth.png');bpy.ops.render.render(write_still=True)
