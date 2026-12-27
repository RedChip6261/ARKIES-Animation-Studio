from organic_cast import *
from PIL import ImageDraw,ImageFont
import subprocess
role=sys.argv[1];o=OUT/role;temp=ROOT/'work'/('motionframes_'+role);q=np.load(o/'native_eval.npz')
M=Mesh();M.p=q['p'];M.t=q['tri'];M.c=q['c']
r=json.load(open(o/'native.json'));d=r['design'];frames=sorted(temp.glob('*.npy'))
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
rep=json.load(open(o/'motion_frame_contacts.json'));acts=[a for a in rep if a['pass_frames']==25]
assert len(frames)==25*len(acts)
for i,fp in enumerate(frames):
 p=np.load(fp);im=view(M,-27,target=[0,0,d['height']*.5],h=d['height']*1.15,w=360,H=640,dist=3.8,p=p)
 dr=ImageDraw.Draw(im);dr.rectangle((0,0,360,45),fill='#19242D');a=acts[i//25]
 dr.text((10,6),role.title()+' | '+a['action'].replace('Motion ',''),font=font,fill='white')
 dr.text((10,25),'Actual native frame '+str(i%25+1)+' /25 • zero tested contacts',font=font,fill='#D6CAB9')
 im.save(temp/f'{i:04d}.jpg',quality=89)
subprocess.run(['ffmpeg','-v','error','-y','-framerate','24','-i',str(temp/'%04d.jpg'),'-c:v','libx264','-preset','medium','-crf','21','-pix_fmt','yuv420p','-movflags','+faststart',str(o/'native_motion_diagnostic.mp4')],check=True)
print('rendered actual frames',len(frames))
