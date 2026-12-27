"""Assemble the four native blocks into the delivery graph. Do not change source timing."""
import json,sys,copy
from pathlib import Path
def picture():
 spec={'shots':[]}
 for tag in ('first','second','handoff','third'):
  group=json.loads(Path(tag+'_spec.json').read_text())
  if 'renderer_identity' in spec:assert spec['renderer_identity']==group['renderer_identity']
  spec['renderer_identity']=group['renderer_identity']
  for q in group['shots']:
   if q['id']=='third12':
    q['inputs'].append('src/tear.py');q['id']='tear';q['outputs']=['frames/tear'];q['argv'][2]='tear'
   spec['shots'].append(q)
 assert [f for q in spec['shots']for f in q['frames']]==list(range(1,3601))
 Path('build/edit.json').write_text(json.dumps([[q['id'],q['frames'][0],q['frames'][-1]]for q in spec['shots']],indent=1))
 return spec
def delivery():
 spec=picture()
 shots=spec['shots']
 deps=[s['id']for s in shots]
 def task(name,output,inputs,command,after=()):
  shots.append(dict(id=name,outputs=['build/'+output],deps=list(after),inputs=inputs,argv=[sys.executable,'src/'+command+'.py',name,'{out}'],timeout=1100))
 task('dialogue','dry.wav',['build/speech.wav','qa/voices.json','src/finish.py'],'finish')
 task('captions','te.srt',['build/E002.te.srt','qa/voices.json','src/finish.py'],'finish')
 task('foley','courtyard.wav',['src/foley.py'],'foley')
 task('mix','mix.wav',['src/foley.py'],'foley',['dialogue','foley'])
 task('encode','E002_480p_Review.mp4',['src/finish.py','build/edit.json','assets/fonts/NotoSansTelugu-Regular.ttf'],'finish',deps+['captions','mix'])
 Path('episode_spec.json').write_text(json.dumps(spec,indent=1))
if __name__=='__main__':
 if sys.argv[1:]==['tear']:Path('picture_spec.json').write_text(json.dumps(picture(),indent=1))
 else:delivery()
