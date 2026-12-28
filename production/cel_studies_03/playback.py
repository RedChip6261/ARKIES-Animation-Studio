import subprocess as sp, numpy as np,json,os,hashlib
from PIL import Image
names='lakshmi ila tata karthik'.split()
def read(k):
 p='r3/'+k+'.mp4'
 a=sp.check_output(['ffmpeg','-v','error','-threads','1','-i',p,'-pix_fmt','rgb24','-f','rawvideo','-'])
 v=np.frombuffer(a,np.uint8).reshape(-1,384,216,3);assert len(v)==120
 return v
data={};frames=[]
for k in names:
 v=read(k);frames.append(v)
 delta=np.abs(v[1:].astype(np.int16)-v[:-1]).mean((1,2,3))
 q=json.load(open('r3/'+k+'.json'))
 data[k]={'frames':len(v),'unique_frames':len({hashlib.sha256(a).digest() for a in v}),'min_mean_rgb_delta':float(delta.min()),'max_mean_rgb_delta':float(delta.max()),'max_intersection_pairs':{n:max(f[n] for f in q.values()) for n in q['1']},'sha256':{ext:hashlib.sha256(open('r3/'+k+'.'+ext,'rb').read()).hexdigest() for ext in ['blend','jpg','mp4','json']}}
pic=np.concatenate(frames,axis=2)
for i in range(4):
 a=Image.new('RGB',(1200,4*216))
 for j,n in enumerate([0,20,26,30,37,51,60,72,94,119]):
  a.paste(Image.fromarray(frames[i][n]).resize((120,216)),(120*j,0))
 a.crop((0,0,1200,216)).save('/tmp/strip'+str(i)+'.jpg',quality=91)
with open('results.json','w') as f:json.dump(data,f,indent=2)
for rate in [24,12]:
 sp.run(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','864x384','-r',str(rate),'-i','-','-r','24','-threads','2','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart','r3/play'+str(rate)+'.mp4'],input=pic.tobytes(),check=True)
