import os,sys
from pathlib import Path
from PIL import ImageDraw,ImageFont
root=Path(__file__).resolve().parent
P=Path(os.environ['ARKIES_AMMAMMA_STUDIO']).resolve()
os.chdir(P);sys.path.insert(0,str(P/'src'))
from form import *
from render import ready
M,seq=ready()
a=np.fromfile('work/eval/0136.bin','f').reshape(-1,3)
b=np.fromfile(root/'quad_trial/eval/0136.bin','f').reshape(-1,3)
zmin,zmax=a[:,2].min(),a[:,2].max()
w,H=480,700
out=Image.new('RGB',(w*4,H*2+180),'#202A31');d=ImageDraw.Draw(out)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',28)
small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
d.text((20,8),'ARKIES | AMMAMMA — source-grid quad drape reconstruction',font=font,fill='white')
d2=np.load(root/'quad_trial/render_packet.npz'); oldT=M.t; oldC=M.c
for r,q in enumerate((a,b)):
 M.t=oldT if r==0 else d2['tri'];M.c=oldC if r==0 else d2['tint']
 y=72+r*(H+50)
 d.text((20,y-25),['SOURCE (unchanged)','QUAD LOFT REVIEW (same camera, pose, lighting)'][r],font=small,fill='#C6D4D6')
 for k,angle in enumerate((0,45,90,180)):
  im=view(M,angle,z=(zmin+zmax)/2,h=(zmax-zmin)*1.13,w=w,H=H,dist=4,p=q);out.paste(im,(k*w,y))
  d.text((k*w+16,y+H+2),['FRONT','THREE-QUARTER','PROFILE','BACK'][k],font=small,fill='white')
out.save(root/'quad_trial/Ammamma_Quad_Before_After.jpg',quality=94)
