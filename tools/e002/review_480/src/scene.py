"""Camera-space lighting and 3D point-cache evaluation for a low-cost motion review."""
import ctypes as ct, numpy as np,json,sys,os,math,bisect,time
from functools import lru_cache
from pathlib import Path
from PIL import Image
lib=ct.CDLL(str(Path('build/paint.so').resolve()))
render=lib.paint; render.restype=None;render.argtypes=[ct.c_int]*4+[ct.c_void_p]*6+[ct.c_int]*2+[ct.c_void_p]
painting=np.array(Image.open('assets/father.png').convert('RGB'),np.uint8,order='C');ph,pw=painting.shape[:2]
K='E002 / 008 • animated geometry'; L='Lakshmi unique elderly female body';CUP='Buttermilk cup';MILK='Buttermilk inside cup'
def load(p):return json.loads(Path(p).read_text())
def lerp(x,y,w):return x+(y-x)*w
def unit(x):return x/np.linalg.norm(x)
def bound(t):return min(1,max(0,t))
def smooth(t):t=bound(t);return t*t*(3-2*t)
def cam(eye,target,lens=36,sensor=36,pulse=0,warm=0,spot=(0,0,0)):
 return np.array([*eye,*target,lens/sensor,pulse,warm,*spot],dtype=np.float32)
def aim(t,d,h,**kw):
 t=np.array(t);return cam(t+np.array(d),t,np.linalg.norm(d),h,**kw)
class Model:
 def __init__(self,name):
  self.name=name; self.root=Path('geo')/name
  data,mats=load(self.root/'top.json');self.data=data
  self.pose=load(self.root/'poses.json');self.frames=[a[0]for a in self.pose]
  meta=load(f'meta/{name}.json')
  top=np.load(self.root/'top.npz');self.base=top['base'];self.col=top['col'];indices=top['indices']
  self.tri=t=np.zeros((len(indices),7),np.int32);t[:,:3]=indices;mi=top['mat']
  palette=np.array([meta['mats'].get(n,[[.25,.25,.25]])[0][:3] for n in mats],np.float32)
  modes=np.zeros(len(mats),np.int32)
  for i,title in enumerate(mats):
   x=title.lower()
   if any(w in x for w in ['flame','ember','glowing']):modes[i]|=4
   if any(w in x for w in ['gold','copper','brass','metal','tear','bead','bangle']):modes[i]|=8
   if any(w in x for w in ['plaster','sandstone','mortar','timber','wood','stone','earth','wall','limewash','roof tile','floor','steps']):modes[i]|=16
   if any(w in x for w in ['silver','groom','scalp']):modes[i]|=32
   if 'contact' in x: palette[i]=[.085,.040,.022]
   if 'buttermilk' in x: palette[i]=[.98,.91,.78]
   if 'pupil' in x:palette[i]=[.007,.003,.003]
  t[:,3]=modes[mi];t[:,4:]=palette[mi].view('i4')
  self.ids={};self.live={};off=0
  for nm,s,n,k,count,dyn,kind in data:
   self.ids[nm]=slice(s,s+n)
   if dyn:self.live[nm]=slice(off,off+n);off+=n
   fl=t[k:k+count,3]
   if nm in (K,L):fl|=1
   if 'portrait painting' in nm:fl[:]=2
   if 'milk' in nm.lower() and nm not in ('Buttermilk work stool','Buttermilk cup') and 'brass' not in nm and 'churn' not in nm.lower():fl|=64
   if n<=64 and kind=='MESH' and not nm.startswith('Lakshmi'):fl|=128
   if 'flame' in nm.lower():fl|=4
  self.off=off;self.ready=0
 def __getitem__(self,key):return self.ids[key]
 def seg(self,f):
  idx=min(len(self.frames)-2,max(0,bisect.bisect_right(self.frames,f)-1));a,b=self.frames[idx:idx+2];u=bound((f-a)/(b-a));return a,b,u,idx
 def poseat(self,f):
  a,b,u,i=self.seg(f);v,w=self.pose[i:i+2]
  if v[1]!=w[1]:u=float(f>=b)
  eye,dr,lens,bones=[lerp(np.array(v[j]),np.array(w[j]),u) for j in (2,3,4,7)]
  return cam(eye,eye+dr,lens,v[5]),bones
 def array(self,f):
  a,b,u,idx=self.seg(f);P=self.base.copy()
  m=sample(self.name,a,self.off)
  if u>0:
   q=sample(self.name,b,self.off)
   if self.name=='pour' and (a<=26 or b>=62):
    tmp=(q[:,2]<-100)|(m[:,2]<-100);pts=lerp(m,q,u)
    if tmp.any():pts[tmp]=(m if u<.5 else q)[tmp]
    m=pts
   else:m=lerp(m,q,u)
  for key,src in self.live.items():P[self.ids[key]]=m[src]
  return P
 def image(self,p,c,w=480,h=854):
  img=np.empty((h,w,3),np.uint8);vs=[p,self.col,self.tri,c,painting]
  assert all(x.flags.c_contiguous for x in vs) and c.dtype==np.float32 and p.dtype==np.float32
  render(w,h,len(p),len(self.tri),p.ctypes.data,self.col.ctypes.data,self.tri.ctypes.data,c.ctypes.data,painting.ctypes.data,pw,ph,img.ctypes.data)
  return img
render.argtypes=[ct.c_int]*4+[ct.c_void_p]*5+[ct.c_int]*2+[ct.c_void_p]
@lru_cache(maxsize=9)
def sample(n,f,size):
 a=np.fromfile(f'geo/{n}/{f}.bin',np.float32).reshape(size,3);return a
@lru_cache(maxsize=3)
def model(name):return Model(name)
if __name__=='__main__':
 for a in sys.argv[1:]:
  name,num=a.split(':');f=int(num);s=model(name);p=s.array(f);c,b=s.poseat(f);start=time.time();img=s.image(p,c)
  Image.fromarray(img).save(f'diagnostics/{name}_{num}.png',compress_level=2)
  print(name,f,round(time.time()-start,3),c[:7].round(2),flush=True)
