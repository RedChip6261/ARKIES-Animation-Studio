"""Stream native point caches through the existing Code_Zero V6 task executor."""
import sys,json,hashlib,os,time,importlib,subprocess
from pathlib import Path
sys.path.insert(0,str(Path('../studio/codezero_v6').resolve()))
from runtime import Runtime
from engine import filehash
from arkies import compile_shots
def generate(tag):
 m=importlib.import_module(tag)
 offset={'first':0,'second':1200,'handoff':1200,'third':2400}[tag]
 shots=[]
 for i,(a,b) in enumerate(m.ranges):
  names=m.dependencies(a) if hasattr(m,'dependencies') else ['portrait']
  files=['src/'+tag+'.py','src/arm.py','src/scene.py','src/correct.py','src/seated.py','src/draw.py','build/paint.so','assets/father.png','assets/connected_weights.npy','assets/unique_weights.npy']
  for n in dict.fromkeys(['portrait','opening']+names):
   files += ['meta/'+n+'.json']+['geo/'+n+'/'+q for q in ['top.npz','top.json','poses.json','valid.json','hashes.json']]
  if tag in ('first','handoff'):files+=['src/bridge.py']
  if tag=='first':files+=['assets/voice.npy']
  id=tag+f'{i+1:02}';jobs=list(range(a+offset,b+1+offset))
  shots.append(dict(id=id,frames=jobs,size=[480,854],threads=1,quality=['480x854','native3d',24],inputs=files,outputs=['frames/'+id],argv=[sys.executable,'src/draw.py',tag,str(offset)],timeout=1800))
 return shots
def seal(name):
 p=Path('geo')/name;j=json.loads((p/'valid.json').read_text())
 hashes=p/'hashes.json'
 if hashes.exists():
  saved=json.loads(hashes.read_text())
  if saved.get('source')==j['key'] and all((p/f'{i}.bin').stat().st_size==j['size'] and (p/f'{i}.bin').stat().st_mtime_ns==saved['samples'][str(i)][0] for i in j['frames']):return
 assert not j['changes'],j['changes']
 a={}
 for f in j['frames']:
  path=p/f'{f}.bin';assert path.stat().st_size==j['size']
  a[str(f)]=[path.stat().st_mtime_ns,filehash(path)]
 hashes.write_text(json.dumps(dict(source=j['key'],samples=a)))
if __name__=='__main__':
 tag=sys.argv[1];workers=int(sys.argv[2]);shots=generate(tag)
 for name in sorted({f.split('/')[1]for x in shots for f in x['inputs']if f.startswith('geo/')}):seal(name)
 spec=dict(shots=shots,renderer_identity='ARKIES CPU 480x854 24 fps v6.1')
 Path(tag+'_spec.json').write_text(json.dumps(spec,indent=1))
 r=Runtime('.codezero-runtime.sqlite')
 targets=sys.argv[3:] or None
 print('start',tag,len(shots),time.ctime(),flush=True)
 result=r.execute(compile_shots(spec),Path.cwd(),workers=workers,targets=targets)
 Path('qa/'+tag+'_run.json').write_text(json.dumps(result,indent=1))
 print('done',tag,result['executed'],result['hits'],result['seconds'],flush=True)
