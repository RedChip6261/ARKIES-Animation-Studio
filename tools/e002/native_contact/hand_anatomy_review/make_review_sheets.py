from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json
p=Path.cwd();B='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';R='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bg=(19,31,30);fg=(241,243,237);gold=(235,203,129);mute=(168,190,182);font=lambda path,n:ImageFont.truetype(path,n)
def board(name,title,subtitle,rows,footer):
 gap=22;cw=320;ch=320;W=gap+3*(cw+gap);H=114+2*(ch+64)+91;o=Image.new('RGB',(W,H),bg);d=ImageDraw.Draw(o);d.text((gap,13),'ARKIES / LAKSHMI HAND ANATOMY REVIEW',font=font(B,15),fill=gold);d.text((gap,42),title,font=font(B,26),fill=fg);d.text((gap,78),subtitle,font=font(R,14),fill=mute)
 for j,(tag,imgs)in enumerate(rows):
  y=114+j*(ch+64);d.text((gap,y),tag,font=font(B,16),fill=gold);y+=25
  for k,(f,label)in enumerate(imgs):
   x=gap+k*(cw+gap);i=Image.open(p/f).convert('RGB');assert i.size==(320,320);o.paste(i,(x,y));d.text((x,y+ch+7),label,font=font(B,13),fill=fg)
 d.text((gap,H-65),footer,font=font(R,15),fill=fg);d.text((gap,H-37),'STATIC REVIEW ONLY — no motion, object grip or episode approval.',font=font(B,14),fill=mute);o.save(p/name,quality=93,subsampling=0)
board('Ammamma_Hand_Anatomy_Comparison.jpg','FULLER CONNECTED HAND AND FOREARM','Actual Blender mesh; same native joints, camera, lighting and 20-sample render.',[('BEFORE / ORIGINAL SKIN',[('matched_before_palmar.png','PALM'),('matched_before_dorsal.png','DORSUM'),('matched_before_profile.png','SIDE')]),('AFTER / LOCAL ANATOMY',[('targeted_palmar.png','PALM'),('targeted_dorsal.png','DORSUM'),('targeted_profile.png','SIDE')])],'Actual cross-sections: mid forearm 59.0 × 60.0 → 65.5 × 66.5 mm; palm depth 45.6 → 51.4 mm.')
board('Ammamma_Hand_Pose_Comparison.jpg','NATIVE RELAXED CURVED-HAND POSE','Same finger-chain flexion, no detached geometry, no simulated object grasp.',[('BEFORE / ORIGINAL BINDING',[('before_gentle_oblique.png','PALMAR 3/4'),('before_gentle_dorsal.png','DORSAL 3/4'),('before_gentle_profile.png','SIDE')]),('AFTER / TARGETED BINDING',[('targeted_gentle_oblique.png','PALMAR 3/4'),('targeted_gentle_dorsal.png','DORSAL 3/4'),('targeted_gentle_profile.png','SIDE')])],'Examined actual open and curved skin surfaces: zero nonadjacent triangle crossing pairs.')
