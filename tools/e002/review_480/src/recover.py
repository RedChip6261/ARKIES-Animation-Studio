"""Resume the approved-scope 480p review. Never promote a review to a master."""
import json,sys,os,subprocess,hashlib,shutil
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1'
def call(*cmd):subprocess.run(cmd,check=True)
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def verify_sources():
 for name,info in json.load(open('qa/native.json')).items():
  p=Path(info['file'])
  if not p.is_file() or sha(p)!=info['sha256']:raise ValueError('Restore the matching native source for '+name)
 for p in ('assets/voice.npy','assets/father.png','assets/connected_weights.npy','assets/unique_weights.npy','build/E002.te.srt','build/speech.wav','qa/voices.json','assets/title.ass'):
  assert Path(p).is_file(),p
def configure():
 for p in ('diagnostics','frames','logs','qa','build','geo'):Path(p).mkdir(exist_ok=True)
 verify_sources()
 lib=Path('build/paint.so');key=Path('build/compiler.sha256')
 if not lib.exists() or not key.exists() or key.read_text()!=sha('src/paint.cpp'):
  call('g++','-O3','-march=native','-fno-math-errno','-ffast-math','-fPIC','-std=c++17','-shared','src/paint.cpp','-o','build/newpaint.so')
  os.replace('build/newpaint.so',lib);key.write_text(sha('src/paint.cpp'))
def sample():
 blender=['blender','--background','--factory-startup','--disable-autoexec','-t','4','--python-exit-code','1','--python']
 call(*blender,'src/cache_native.py','--','arrival','opening','pour','thread','portrait','cup','longcup','stove')
 call(*blender,'src/open_response.py')
def graph():
 import build
 for tag in ('first','second','handoff','third'):
  shots=build.generate(tag)
  for name in sorted({f.split('/')[1] for q in shots for f in q['inputs']if f.startswith('geo/')}):build.seal(name)
  cfg=dict(shots=shots,renderer_identity='ARKIES CPU 480x854 24 fps v6.1')
  Path(tag+'_spec.json').write_text(json.dumps(cfg,indent=1))
 import revise
 revise.amend()
def main():
 configure()
 if '--verify-only' in sys.argv:return
 if '--cached' not in sys.argv:sample()
 graph()
 call(sys.executable,'src/ledger.py')
 cmd=[sys.executable,'../studio/codezero_v6/arkies.py','review_spec.json','--target','encode']
 if '--workers' in sys.argv:cmd+=['--workers',str(int(sys.argv[sys.argv.index('--workers')+1]))]
 with open('logs/resume.json','w')as f:subprocess.run(cmd,stdout=f,check=True)
 result=json.load(open('logs/resume.json'));print('Resume',result['hits'],'verified cached tasks,',result['executed'],'built')
 if result['executed'] or '--qa' in sys.argv:
  call(sys.executable,'src/verify.py','source','audio','picture')
  call(sys.executable,'src/contacts.py')
if __name__=='__main__':main()
