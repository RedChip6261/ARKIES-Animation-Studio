import os,sys
from pathlib import Path
from PIL import ImageDraw,ImageFont
root=Path(__file__).resolve().parent;P=Path(os.environ.get('ARKIES_AMMAMMA_STUDIO','/workspace/scratch/06e52428a14f/cast_latest/Ammamma_Studio'));sys.path.insert(0,str(root));from refine_adapter import apply
os.chdir(P);sys.path.insert(0,str(P/'src'))
from form import *
from render import ready
M,seq=ready();d=np.load(root.parent/'quad_trial/render_packet.npz');T=d['tri'];C=d['tint'];a=np.load('work/actor.npz');m=json.load(open('work/parts.json'));w=a['weights0'];names=list(m['rig'])
ids=[i for i,n in enumerate(names)if n.startswith(('l-hand','l-finger'))and i<w.shape[1]];mask=w[:,ids].sum(1)>.32
out=Image.new('RGB',(960,840),'#202A31');dd=ImageDraw.Draw(out);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',24);small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18)
dd.text((15,10),'Frame 282 • native left finger local +3° articulation',font=font,fill='white')
q=np.fromfile(root/'motion_eval/0282.bin','f').reshape(-1,3);center=(q[:len(mask)][mask].min(0)+q[:len(mask)][mask].max(0))/2;P2,T2,C2=apply(q,T,C,0)
actual=np.fromfile(root/'finger282_actual_corrected.bin','f').reshape(-1,3);assert len(actual)==19545
P2[:len(mask)]=actual[:len(mask)];P2[len(q):]=actual[len(mask):]
for k,angle in enumerate([0,-55,70]):
 for i,(p,tri,col)in enumerate([(q,T,C),(P2,T2,C2)]):
  M.t=tri;M.c=col;im=view(M,angle,target=center,h=.20,w=320,H=360,dist=.7,p=p);x=320*k;y=48+i*394
  out.paste(im,(x,y));dd.text((x+6,y+362),f'{"Before" if i==0 else "After"} • {angle:+}°',font=small,fill='white')
out.save(root/'Ammamma_F282_Left_Finger_Correction.jpg',quality=95)
