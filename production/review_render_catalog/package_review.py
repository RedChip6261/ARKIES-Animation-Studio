import json,hashlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
src=Path('../native_drafts');dest=Path('../delivery')
rows=json.load(open(src/'manifest.json'));names=[r['id'] for r in rows]+['chinni']
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',24);small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17)
for i in range(0,len(names),7):
 group=names[i:i+7]
 out=Image.new('RGB',(1540,920),'#202A31');dr=ImageDraw.Draw(out)
 dr.text((18,15),f'ARKIES | RED UNAPPROVED CONSTRUCTION RENDERS {i+1}–{i+len(group)} / 35',font=font,fill='#FFD1B7')
 dr.text((18,48),'Actual native Blender meshes, three C++ camera views per actor. This is defect evidence, not approved art.',font=small,fill='#D2DCDD')
 for j,id in enumerate(group):
  im=Image.open(dest/'drafts'/f'{id}.jpg').convert('RGB')
  # 3 stacked views, each cropped from the genuine output sheet.
  for k in range(3):
   q=im.crop((k*400,85,(k+1)*400,615));q.thumbnail((215,253),Image.Resampling.LANCZOS)
   out.paste(q,(j*220+(220-q.width)//2,92+k*264))
  dr.text((j*220+5,75),id.replace('_',' ').title(),font=small,fill='#FFFFFF')
 out.save(dest/f'Native_Draft_QA_{i//7+1:02}.jpg',quality=93)
# verify decoded images, source-level unique identity counts, exact full roster closure
qa=json.load(open(src/'blender_geometry_qa.json'));assert qa['unique_hashes']==35
for id in names:
 im=Image.open(dest/'drafts'/f'{id}.jpg');im.verify()
manifest=dict(state='RED visual construction diagnostics, 3 approved designs in separate source sheets',visible_role_records=35,locked_design_renders=['krishna','shiva','lakshmi'],pending_role_records=32,draft_physical_meshes=35,full_scene_or_animation_approval=False,nonvisible_roles=6,construction_geometry_hashes=qa['unique_hashes'],individual_sheet_count=35,individual_draft_view_count=105,design_basis='11 exact prior anatomy records and 23 previously authored independent role/family numerical designs; additional Chinni built as nonhuman spirit-cub construction',red_reasons=['Primitive anatomy/body segmentation and seams; many facial features occluded or too generic','Garment intersections and rigid or unfinished drapes','No production rig or cloth/skin/contact deformation verification','Ammamma isolated design visually better, current episode contacts rejected'],entries=qa['records'])
(dest/'Cast_Render_Catalog_QA.json').write_text(json.dumps(manifest,indent=2))
