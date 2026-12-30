"""Stream the evaluated performance to the C++ worker, one actor at a time."""
import sys,bpy,time,os,subprocess,json
from pathlib import Path
home=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(home/'src'))
from cache import export_scene
a=sys.argv[sys.argv.index('--')+1:]
worker,folder=Path(a[0]).absolute(),Path(a[1]).absolute()
n=int(a[2]);w=int(a[3]);h=int(a[4]);ss=int(a[5])
folder.mkdir(exist_ok=True,parents=True)
for role in a[6:]:
 start=time.monotonic();prefix=folder/(role+'_')
 if role in ['krishna','shiva']:
  ifile=home/'cache'/(role+'.poses')
  subprocess.run([str(worker),str(ifile),str(prefix),'move',str(w),str(h),'-18',str(ss)],check=True)
 else:
  bpy.ops.wm.open_mainfile(filepath=str(home/'models'/(role+'.blend')),load_ui=False)
  fifo=folder/(role+'.pipe')
  fifo.unlink(missing_ok=True);os.mkfifo(fifo)
  proc=subprocess.Popen([str(worker),str(fifo),str(prefix),'move',str(w),str(h),'-18',str(ss)])
  try:
   info=export_scene(role,list(range(12,12+n)),fifo)
   if proc.wait()!=0:raise RuntimeError('cel worker stopped')
  finally:
   if proc.poll() is None:proc.terminate()
   fifo.unlink(missing_ok=True)
 print('ACTOR',role,round(time.monotonic()-start,2),flush=True)
