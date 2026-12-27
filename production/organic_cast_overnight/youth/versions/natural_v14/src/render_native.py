"""Actual C++ camera rendering of the neutral and finger-pose packets extracted
from the saved native Blender model. Corrected native surfaces are never hidden."""
import sys,json
from pathlib import Path
from types import SimpleNamespace
from organic_cast import *
role=sys.argv[1];o=OUT/role;r=json.load(open(o/'native.json'));d=r['design'];q=np.load(o/'native_eval.npz')
M=Mesh();M.p=q['p'];M.t=q['tri'];M.c=q['c']
face=SimpleNamespace(cy=r['joints']['joint-neck'][1]-.010,z0=r['neck_plane'],h=d['height']-r['neck_plane'])
render_sheets(role,M,d,face,o)
# native actual hand and finger-pose review: same camera, no crop concealment.
j=r['joints'];left=np.array(j['joint-l-hand-2']);right=np.array(j['joint-r-hand-2'])
from PIL import ImageDraw,ImageFont
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',25);small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18)
img=Image.new('RGB',(1440,775),'#1b2630');dr=ImageDraw.Draw(img);dr.text((18,18),d['label']+' | genuine native hand geometry and test poses',font=font,fill='#F8D5AD')
target=right.copy();target[2]-=.035
for i,(a,pos,lab) in enumerate([(0,target,'RIGHT HAND / NEUTRAL'),(-45,target,'RIGHT HAND / 3Q'),(0,left-[0,0,.035],'LEFT HAND / NEUTRAL')]):
 z=view(M,a,target=pos,h=.25*d['height']/1.7,w=480,H=340,dist=.65,bg=1);img.paste(z,(i*480,60));dr.text((i*480+12,401),lab,font=small,fill='white')
if (o/'finger_pose_eval.npz').exists():
 pose=np.load(o/'finger_pose_eval.npz')['p']
 for i,a in enumerate([0,-45,-90]):
  z=view(M,a,target=target,h=.25*d['height']/1.7,w=480,H=335,dist=.65,bg=1,p=pose);img.paste(z,(i*480,430));dr.text((i*480+12,747),'RIGHT INDEX 23° / NATIVE DEFORMATION',font=small,fill='white')
img.save(o/'hand_views.jpg',quality=93)
