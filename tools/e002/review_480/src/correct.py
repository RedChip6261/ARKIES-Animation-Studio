"""Local geometry corrections. Never overwrite artist inputs."""
import numpy as np
from scene import *
from functools import lru_cache
SARI='Lakshmi continuous woven saree ribbon';BLOUSE='Lakshmi connected fitted blouse'
YARN=slice(26675,27229)
@lru_cache(maxsize=1)
def weave():
 a=model('opening');p=a.array(98);q=p[a[SARI]]
 r=((q-[.114,-.424,1.124])/[.076,.065,.101])**2
 w=np.maximum(0.,1.-r.sum(1))
 return (w**2).astype('f')[:,None]*np.array([-.0042,-.0075,.0018],'f')
def prep(s,p):
 if SARI in s.ids:p[s[SARI]]+=weave()
 # Move the complete churn assembly together. Clear the portrait and the lamp stand.
 for k,i in s.ids.items():
  if 'churn' in k.lower():p[i]+=np.array([.65,.021,0],'f')
 if s.name in ('portrait','stove'):
  for k in ('Scene2 small wick flame',):
   if k in s.ids:
    v=p[s[k]];v[:,2]=.67+(v[:,2]-.67)*1.5
 # Keep liquid horizontal and below the inner rim on all cups, including S3.
 if s.name not in ('pour','cup','thread','portrait') and MILK in s.ids:
  c=p[s[CUP]];mid=(c.max(0)+c.min(0))*.5
  v=p[s[MILK]];v-=v.mean(0)
  v[:,:2]*=.0368/max(.00001,np.linalg.norm(v[:,:2],axis=1).max())
  v[:,2]=.010;v+=mid
 return p
def ground(s):
 # Tessellate the same flat soil surface so camera clipping cannot remove it.
 if getattr(s,'floor',False):return
 x,y=np.meshgrid(np.linspace(-5,5,67),np.linspace(-4.5,4.5,61));n=x.shape[1]
 q=np.stack([x,y,np.zeros_like(x)+.0001],axis=-1).reshape(-1,3).astype('f')
 ix=np.arange(len(q)).reshape(x.shape)[:-1,:-1].reshape(-1)+len(s.base)
 tri=np.zeros((len(ix)*2,7),'i4');tri[::2,:3]=np.array([ix,ix+1,ix+n+1]).T;tri[1::2,:3]=np.array([ix,ix+n+1,ix+n]).T;tri[:,3]=16;tri[:,4:]=np.array([.324,.198,.105],'f').view('i4')
 s.base=np.vstack((s.base,q));s.tri=np.vstack((s.tri,tri));s.col=np.vstack((s.col,np.zeros_like(q)))
 s.floor=True
def shot(name,f):
 s=model(name);ground(s);p=s.array(f);prep(s,p);c,b=s.poseat(f);c[6]*=1.43
 return s,p,c,b
if __name__=='__main__':
 for arg in sys.argv[1:]:
  n,f=arg.split(':');f=int(f);s,p,c,b=shot(n,f)
  if n=='portrait' and f<60:c=aim([.525,-.48,.822],[-.235,-.849,.102],.605)
  t=time.monotonic();im=s.image(p,c,324,576)
  print(arg,'seconds',round(time.monotonic()-t,3),flush=True)
  Image.fromarray(im).save(f'diagnostics/{n}B{f:04}.png',compress_level=2)
from seated import corrected
@lru_cache(maxsize=1)
def seat():
 s=model('portrait');q=s.array(1)[s[K]]
 return corrected(q)-q
def seated(s,p,f):
 if s.name not in ('opening','response'):
  gain=smooth((f-18)/17) if s.name=='arrival' else 1.
  p[s[K]]+=seat()*gain
 return p
