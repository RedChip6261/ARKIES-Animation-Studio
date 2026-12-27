"""Native action to V6 verified picture blocks and a silent 1080p edit."""
import json,os,sys,subprocess,tempfile,time,hashlib
from pathlib import Path
blocks=[(1,42),(43,84),(85,124),(125,164),(165,204),(205,244),(245,278),(279,312),(313,348)]
def encode(dst):
 with tempfile.TemporaryDirectory(dir='work')as tmp:
  for a,b in blocks:
   for i in range(a,b+1):
    p=Path('frames',str(a),f'{i:04}.png')
    (Path(tmp)/p.name).symlink_to(p.resolve(strict=True))
  subprocess.run(['ffmpeg','-loglevel','error','-threads','4','-framerate','24','-start_number','1','-i',tmp+'/%04d.png','-an','-vcodec','libx264','-crf','15','-preset','fast','-threads','7','-pix_fmt','yuv420p','-movflags','+faststart','-metadata','title=ARKIES | Ammamma Lakshmi • character study',dst],check=True)
  d=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',dst]))['streams'][0]
  assert d['nb_frames']=='348' and float(d['duration'])==14.5 and d['width']==1080 and d['height']==1920
def build():
 sys.path.insert(0,str(Path('../studio/codezero_v6').resolve()))
 from runtime import Runtime
 tasks={}
 for a,b in blocks:
  nums=list(range(a,b+1));proof=Path('work',f'block{a:03}.json')
  receipts=[]
  for i in nums:
   p=Path(f'work/eval/{i:04}.bin')
   d=json.loads(p.with_suffix('.json').read_text());assert d['sha256']==hashlib.sha256(p.read_bytes()).hexdigest()
   receipts.append(d)
  proof.write_text(json.dumps(receipts))
  tasks['pose'+str(a)]=dict(frames=nums,size=[1080,1920],quality=['1440x2560','lanczos','1080x1920'],inputs=['src/render.py','src/form.py','work/raster.so','work/actor.npz','work/acting.json',str(proof)],outputs=['frames/'+str(a)],threads=2,argv=[sys.executable,'src/render.py'],deps=[],timeout=1500)
 tasks['movie']=dict(inputs=['src/movie.py'],outputs=['art/Ammamma_Motion.mp4'],deps=list(tasks),timeout=450,argv=[sys.executable,'src/movie.py','encode','{out}'])
 manifest={'tasks':tasks,'environment':'ARKIES • Lakshmi / silver / 24 fps'}
 Path('work/tasks.json').write_text(json.dumps(manifest,indent=1))
 runtime=Runtime('.codezero-runtime.sqlite')
 for trial in ('run','repeat'):
  result=runtime.execute(manifest,Path.cwd(),workers=4,targets=['movie'])
  Path('work/'+trial+'.json').write_text(json.dumps(result,indent=1))
  print(trial,result['executed'],result['hits'],result['seconds'],flush=True)
if __name__=='__main__':
 if len(sys.argv)==3:encode(sys.argv[2])
 else:build()
