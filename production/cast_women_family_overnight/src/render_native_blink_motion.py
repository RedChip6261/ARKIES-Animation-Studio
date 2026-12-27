"""Actual native evaluated blink target frame sequence, not icon/slideshow."""
from organic_cast import *
from wardrobe_v11 import SeniorFace
from PIL import ImageDraw,ImageFont
import subprocess
role=sys.argv[1];o=OUT/role;r=json.load(open(o/'native.json'));d=r['design'];g=np.load(o/'geometry.npz');m=NativeMesh();m.p=g['p'];m.c=g['c'];m.t=g['tri'];m.obj=r['sections'];m.poly=r['polygons'];frames=np.load(o/'native_blink_motion_frames.npz')['p'];assert len(frames)==12;P,F,j,morphs=read_body(d);cut=j['joint-neck'][2]+d['height']*.005;bp,bf,bids,aa,ctr=clip_body(P,F,cut);f=(SeniorFace if d['stage']=='elder'else Face)(d,r['neck_plane'],ctr[1]);f.h=d['height']-r['neck_plane']
if role=='chinni':
 from chinni_v5 import NativeMonkeyFace
 raw=np.load(ROOT/'work/chinni_body_quad_repaired.npz')['p'];off=float(raw[:,2].min());f=NativeMonkeyFace(d,.222-off,-.003,m.p[:len(raw)],json.load(open(ROOT/'work/chinni_body_faces.json')))
if role.startswith('tata'):f.z0-=.021;f.cy-=.064
W,H=360,422;font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',16);out=o/'native_blink_motion_frames';out.mkdir(exist_ok=True);pick=[]
for i,q in enumerate(frames):
 im=Image.new('RGB',(W*2,H+40),'#1b2630');draw=ImageDraw.Draw(im);draw.text((12,10),f'{role.upper()} • actual native blink {i+1}/12',font=font,fill='#ffddae')
 for j,a in enumerate([0,42]):
  p=np.ascontiguousarray(q,dtype='f');im.paste(view(m,a,h=f.h*(1.68 if role=='chinni' else 1.38),w=W,H=H,target=[0,f.cy,f.z0+f.h*.49],dist=f.h*(3.8 if role=='chinni' else 3),bg=1,p=p),(W*j,40))
 im.save(out/f'{i+1:04}.png');
 if i in [0,2,3,4,6,9]:pick.append(im)
contact=Image.new('RGB',(W*2*3,(H+40)*2),'#1b2630')
for i,im in enumerate(pick):contact.paste(im,((i%3)*W*2,(i//3)*(H+40)))
contact.save(o/'native_blink_motion_contact.jpg',quality=92,subsampling=0)
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-framerate','24','-i',str(out/'%04d.png'),'-c:v','libx264','-pix_fmt','yuv420p','-crf','19','-movflags','+faststart',str(o/'native_blink_motion_preview.mp4')],check=True)
print(role,'actual frames',len(frames),flush=True)
