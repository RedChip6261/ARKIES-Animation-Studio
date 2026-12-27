"""Actual C++ camera render of every evaluated native motion frame, two close
views and one full figure view so fingers and limb motion remain visible."""
from organic_cast import *
from PIL import ImageDraw,ImageFont
import subprocess
role=sys.argv[1];tag=sys.argv[2];o=OUT/role;rec=json.load(open(o/'native.json'));g=np.load(o/'geometry.npz');frames=np.load(o/(tag+'_frames.npz'))['p'];qa=json.load(open(o/(tag+'_QA.json')));assert len(frames)==qa['frame_count']==24;m=NativeMesh();m.p=g['p'];m.c=g['c'];m.t=g['tri'];m.obj=rec['sections'];m.poly=rec['polygons'];P=m.p
lo,hi=P.min(0),P.max(0);center=(lo+hi)/2;h=float(max(hi-lo))*1.22
if role=='chinni':target=np.array([-.095,-.080,.042]);handh=.135
else:target=(np.array(rec['joints']['joint-r-hand'])+np.array(rec['joints']['joint-r-finger-3-3']))/2;handh=.235
work=o/(tag+'_frames');work.mkdir(exist_ok=True);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',13);small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12);pick=[]
for i,q in enumerate(frames):
 q=np.ascontiguousarray(q,dtype='f');im=Image.new('RGB',(360,640),'#18232a');draw=ImageDraw.Draw(im);draw.text((12,10),f'{role.upper()} | NATIVE HAND ARTICULATION',font=font,fill='#ffdaae');draw.text((12,30),f'Actual evaluated frame {i+1:02}/24 • scope {qa["verdict"]}',font=small,fill='#cfdddd')
 full=view(m,24,target=center,h=h,w=360,H=338,s=1,dist=h*2.9,p=q);im.paste(full,(0,48));draw.text((12,390),'PAW / HAND FRONT',font=small,fill='white');draw.text((192,390),'SECOND ANGLE',font=small,fill='white');
 for k,angle in enumerate([-10,65]):
  close=view(m,angle,target=target,h=handh,w=180,H=220,s=1,dist=handh*3.5,bg=1,p=q);im.paste(close,(180*k,414))
 im.save(work/f'{i+1:04}.png');
 if i in [0,5,11,17,23]:pick.append(im.copy())
contact=Image.new('RGB',(360*len(pick),640),'#18232a')
for i,im in enumerate(pick):contact.paste(im,(360*i,0))
contact.save(o/(tag+'_contact.jpg'),quality=92,subsampling=0)
video=o/(tag+'_preview.mp4');subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-framerate','24','-i',str(work/'%04d.png'),'-c:v','libx264','-pix_fmt','yuv420p','-crf','19','-movflags','+faststart',str(video)],check=True)
print('motion video',video,video.stat().st_size,flush=True)
