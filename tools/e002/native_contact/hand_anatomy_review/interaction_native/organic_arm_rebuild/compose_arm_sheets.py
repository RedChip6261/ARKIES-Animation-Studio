from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
F='/usr/share/fonts/truetype/dejavu/DejaVuSans'
bold=ImageFont.truetype(F+'-Bold.ttf',23);small=ImageFont.truetype(F+'.ttf',17);sub=ImageFont.truetype(F+'-Bold.ttf',17)
bg=(16,20,22);white=(240,240,235);gold=(226,196,133);green=(190,225,198)
def sheet(filename,title,subtitle,cols,rows,footer):
 W=742;imageW=360;imageH=500;gap=12
 H=100+len(rows)*(imageH+42)+42
 im=Image.new('RGB',(W,H),bg);d=ImageDraw.Draw(im)
 d.text((13,11),title,font=bold,fill=white);d.text((13,45),subtitle,font=small,fill=(194,211,212))
 d.text((12,76),cols[0],font=sub,fill=gold);d.text((W//2+7,76),cols[1],font=sub,fill=green)
 for j,(label,l,r) in enumerate(rows):
  y=105+j*(imageH+42);d.text((13,y),label,font=sub,fill=white)
  for i,src in enumerate((l,r)):
   im.paste(Image.open(src).convert('RGB'),(7+i*(imageW+gap),y+25))
 d.text((13,H-34),footer,font=small,fill=(190,211,210))
 im.save(filename,quality=96,subsampling=0)
sheet('Ammamma_Arm_Rebuild_Matched_Comparison.jpg','AMMAMMA • COMPLETE ARM REVIEW','Same actual skin scale, camera, lighting and native poses.',['PREVIOUS REJECTED','REBUILT ORGANIC HAND'],[
 ('OPEN / NEUTRAL — dorsal','rejected_neutral_Ammamma_dorsal.png','candidate_neutral_Ammamma_dorsal.png'),
 ('GENTLY FLEXED — three-quarter','rejected_extra_flexed_Ammamma_oblique.png','candidate_extra_flexed_Ammamma_oblique.png')
], 'STATIC MODEL ONLY • No old action or full episode approval.')
sheet('Ammamma_vs_Krishna_Anatomical_Reference.jpg','KRISHNA + AMMAMMA • ANATOMY','Actual native meshes at identical physical camera scale.',['KRISHNA — APPROVED ASSET','AMMAMMA — NEW REVIEW'],[
 ('NATIVE REST / OPEN (different original rest gestures)','candidate_neutral_Krishna_dorsal.png','candidate_neutral_Ammamma_dorsal.png'),
 ('CURVED HANDS — actual held / gentle flex pose','candidate_extra_flexed_Krishna_oblique.png','candidate_extra_flexed_Ammamma_oblique.png')
], 'Skin diagnostic only • separate identities, no hero mesh copied.')
sheet('Ammamma_Organic_Hand_Detail_Sheet.jpg','AMMAMMA • HAND SURFACE DETAIL','Connected original mesh, actual joint deformation and gold bands.',['HAND / SKIN','HAND / SKIN'],[
 ('NEUTRAL HAND — dorsal and palm','candidate_neutral_Ammamma_dorsal_detail.png','candidate_neutral_Ammamma_palmar_detail.png'),
 ('NATURAL CURVE / GOLD BAND FIT','candidate_extra_flexed_Ammamma_oblique_detail.png','candidate_flexed_Ammamma_bangles.png')
], 'Actual Blender renders • static review, not a published episode.')
