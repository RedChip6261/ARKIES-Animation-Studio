from pathlib import Path
import json,subprocess,hashlib
mapping={'opening':('Opening',1,216),'pour':('Pour',1,96),'thread':('Thread',25,120),'cup':('Cup',18,89)}
def h(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def scan(k):
 name,a,b=mapping[k];p=Path('source',k+'.blend')
 if not p.exists():p=next(Path('source').glob('E002_'+name+'*.blend'))
 f=Path('cfg',k+'_assets.json')
 if not f.exists() or json.loads(f.read_text())['hash']!=h(p):
  subprocess.run(['blender','-b','--factory-startup','--disable-autoexec',str(p),'-t','2','--python-exit-code','1','-P','codezero_v6/inspect_scene.py','--',str(f)],check=True,stdout=subprocess.DEVNULL)
 r=json.loads(f.read_text());assert r['hash']==h(p)
 entry='codezero_v6/'+('render_corrected_'+k+'_benchmark.py' if k in ['pour','thread'] else 'render_native_opening_or_cup.py')
 cfg=dict(id=k,source=str(p),entry=entry,seed=r['seed'],blender=r['blender'],size=[180,320],samples=4,threads=8)
 if k=='opening':
  cfg.update(timing='cfg/timing.json',authored_onsets=[35200,260800],authored_pcm={'source/E002_D01.wav': '103d3bd9f4cffece356059dcc5832b483df20887decd689acf25aae0d98c653a', 'source/E002_D02.wav': '79517efe0d567ecc5e9b647724710321b8343a1929a52a2dafa501e509b676d6'})
 Path('cfg',k+'.json').write_text(json.dumps(cfg,indent=2))
 print(k, r['blender'],r['rig'],r['frame_range'],r['files'],r['unresolved'],r['weak_append_only'],flush=True)
 return cfg,r
if __name__=='__main__':
 for k in mapping:scan(k)
