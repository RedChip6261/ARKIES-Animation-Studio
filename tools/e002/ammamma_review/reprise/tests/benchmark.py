from pathlib import Path as P
from PIL import Image
import numpy as np,json,subprocess,hashlib
def benchmark():
 sample='../sources/E002_Ammamma_20s.mp4'
 assert hashlib.sha256(P(sample).read_bytes()).hexdigest()=='cb30e9a8de0bc7ba7d2d07c4d7dd0258e6c1d7fbb49ae09fca16c2a4dc3e5126'
 samples=[(i,j) for st,et,d in [(42,234,0),(417,489,192),(558,654,264),(867,987,360)]for i,j in zip(range(d+8,d+et-st,24),range(st+8,et,24))]
 files={f:P('frames')/k/f'{f:04d}.png'for k,a,b in json.load(open('build/locked.json')) for f in range(a,b+1)}
 expr='+'.join('eq(n\\,'+str(x[0])+')' for x in samples)
 a=subprocess.check_output(['ffmpeg','-v','error','-threads','1','-i',sample,'-vf','select='+expr+',crop=480:590:0:0,format=rgb24','-frames:v','20','-fps_mode','passthrough','-an','-f','rawvideo','-'])
 images=np.frombuffer(a,'uint8').reshape(20,590,480,3);rows=[]
 for (i,j),im in zip(samples,images):
  y=np.array(Image.open(files[j+1]))[:590].astype(float)
  rows.append([i+1,j+1,round(float(np.corrcoef(im.ravel(),y.ravel())[0,1]),6),round(float(abs(y-im).mean()),5)])
 print(len(rows),'points',min(x[2] for x in rows),max(x[3] for x in rows))
 P('qa/benchmark_source.json').write_text(json.dumps({'columns':['preview_frame','episode_frame','RGB_correlation','MAE_0_255'],'rows':rows,'region':'upper 590 rows, excludes captions'},indent=1))
 subprocess.run(['montage','-limit','thread','1',*[str(files[j+1]) for i,j in samples],'-tile','5x4','-geometry','108x192+1+1','-quality','92','qa/rebuilt.jpg'],check=True)
if __name__=='__main__':benchmark()
