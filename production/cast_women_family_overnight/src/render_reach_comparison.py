"""Actual native 48-frame reach diagnostics rendered with identical C++ cameras.
Both failing and improved candidate displayed; no hidden bad frame."""
from organic_cast import *
from PIL import ImageDraw,ImageFont
import subprocess,json,pathlib
role=sys.argv[1];after=sys.argv[2] if len(sys.argv)>2 else None
a=OUT/role;b=OUT/after if after else None
objs=[]
for o in [a]+([b] if b else []):
 rec=json.load(open(o/'native.json'));g=np.load(o/'geometry.npz');m=NativeMesh();m.p=g['p'];m.c=g['c'];m.t=g['tri'];m.obj=rec['sections'];m.poly=rec['polygons'];q=np.load(o/'reach_diagnostic_frames.npz')['p'];qa=json.load(open(o/'reach_diagnostic_QA.json'));assert len(q)==qa['frame_count']==48;objs.append((m,q,qa))
target=(objs[0][0].p.max(0)+objs[0][0].p.min(0))/2;h=max(objs[0][0].p.max(0)-objs[0][0].p.min(0))*1.24;dist=h*3
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15);small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12)
w=720 if after else 360;out=a/'reach_render_frames';out.mkdir(exist_ok=True);pick=[]
for i in range(48):
 im=Image.new('RGB',(w,640),'#19242b');d=ImageDraw.Draw(im)
 for j,(m,q,qa) in enumerate(objs):
  f=qa['frames'][i];cnt=sum(f['self'].values())+sum(f['cross'].values());d.text((j*360+8,7),f'{"WEIGHT REPAIR" if j else role.upper()}  {i+1:02}/48',font=font,fill='#ffdbc2')
  d.text((j*360+8,27),f'Raw self + cross {cnt} • scope {qa["verdict"]}',font=small,fill='#f39b9b'if cnt else '#afd8c5')
  for k,angle in enumerate([20,96]):
   target2=target.copy();target2[0]-=.075
   p=np.ascontiguousarray(q[i],dtype='f');pix=view(m,angle,h=h,w=360,H=298,s=1,target=target2,dist=dist,p=p)
   im.paste(pix,(j*360,44+k*298))
 im.save(out/f'{i+1:04}.png')
 if i in [0,12,23,35,47]:pick.append(im.copy())
contact=Image.new('RGB',(w*len(pick),640),'#19242b')
for i,im in enumerate(pick):contact.paste(im,(w*i,0))
contact.save(a/'reach_diagnostic_contact.jpg',quality=90,subsampling=0)
video=a/'reach_diagnostic_preview.mp4';subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-framerate','24','-i',str(out/'%04d.png'),'-c:v','libx264','-pix_fmt','yuv420p','-crf','20','-movflags','+faststart',str(video)],check=True)
print(video,video.stat().st_size,flush=True)
