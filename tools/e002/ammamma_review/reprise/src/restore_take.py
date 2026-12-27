"""Restore only the private review layer. Must run in a sibling directory of prod and studio."""
from pathlib import Path as P
import sys,os,subprocess as sub,hashlib,json,shutil
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONPATH='src')
def run(*argv,cwd='.'):sub.run(argv,cwd=cwd,check=True)
def link(dst,src):
 if dst.is_symlink():assert dst.resolve()==src.resolve();return
 if dst.exists():
  assert dst.is_file() and dst.read_bytes()==src.read_bytes();return
 dst.parent.mkdir(exist_ok=True,parents=True)
 dst.symlink_to(os.path.relpath(src,dst.parent))
def start():
 base=P('../prod')
 for row in P('parent.sha256').read_text().splitlines():
  h,n=row.split('  ')
  assert hashlib.sha256(P('..',n).read_bytes()).hexdigest()==h,n
 for i in ('qa','build','frames'):P(i).mkdir(exist_ok=True)
 for src in (base/'src').glob('*.py'):
  if not P('src',src.name).exists():link(P('src',src.name),src)
 for name in ['assets/voice.npy','assets/title.ass','assets/connected_weights.npy','assets/unique_weights.npy','assets/father.png','assets/fonts/NotoSansTelugu-Regular.ttf','qa/voices.json','build/locked.json','review_spec.json','meta','geo']:link(P(name),base/name)
 run('g++','-O3','-march=native','-ffast-math','-fPIC','-shared','-std=c++17','src/paint.cpp','-o','build/paint.so')
 if '--native'in sys.argv:
  run('blender','-b','--disable-autoexec',sys.argv[sys.argv.index('--native')+1],'-t','3','--python-exit-code','1','-P','src/approved.py')
 run(sys.executable,'-c','import recover;recover.configure()',cwd=base)
 if '--verify-only'in sys.argv:return
 run(sys.executable,'../studio/codezero_v6/arkies.py','review_spec.json','--target','mix','--target','captions','--workers','2',cwd=base)
 for n in ('dry.wav','mix.wav','te.srt'):shutil.copyfile(base/'build'/n,P('build')/n)
 run(sys.executable,'-c','import recover;recover.sample()',cwd=base)
 run(sys.executable,'src/edition.py')
 run(sys.executable,'src/verify.py','source','picture','audio')
 run(sys.executable,'src/contacts.py')
if __name__=='__main__':start()
