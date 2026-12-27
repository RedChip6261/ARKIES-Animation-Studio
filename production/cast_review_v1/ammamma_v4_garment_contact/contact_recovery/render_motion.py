import os,sys
from pathlib import Path
from PIL import ImageDraw,ImageFont
root=Path(__file__).resolve().parent;P=Path(os.environ['ARKIES_AMMAMMA_STUDIO']).resolve();os.chdir(P);sys.path.insert(0,str(P/'src'))
from form import *
from render import ready
M,seq=ready();a=np.load(root.parent/'quad_trial/render_packet.npz');M.t=a['tri'];M.c=a['tint'];out=root/'motion_frames';out.mkdir(exist_ok=True)
for f in range(261,325):
 p=np.fromfile(root/'motion_eval'/f'{f:04}.bin','f').reshape(-1,3)
 im=Image.new('RGB',(640,400),'#202A31')
 for j,angle in enumerate([0,65]):
  q=view(M,angle,target=(0,-.03,1.13),h=.94,w=320,H=400,dist=2.1,p=p)
  im.paste(q,(320*j,0))
 im.save(out/f'{f:04}.jpg',quality=90)
 if f%16==0:print('motion frame',f,flush=True)
