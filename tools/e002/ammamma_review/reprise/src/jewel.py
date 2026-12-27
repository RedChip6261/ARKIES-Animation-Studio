"""A single contact-following meniscus and drop during Lakshmi's silent reaction."""
import copy
import third
from scene import *
@lru_cache(maxsize=1)
def drop():
 v=np.mgrid[0:11,0:13];t=v[0].reshape(-1)*np.pi/10;ph=v[1].reshape(-1)*2*np.pi/12
 z=np.cos(t);r=np.sin(t)*(1.-.375*z)
 m=np.column_stack([r*np.cos(ph),r*np.sin(ph),z])
 a=np.arange(len(z)).reshape(11,13)[:-1,:-1].reshape(-1)
 ix=np.vstack([np.array([a,a+1,a+14]).T,np.array([a,a+14,a+13]).T])
 return m,ix
def tear(s,p,c,first,a,f):
 f-=2400;s=copy.copy(s)
 u=smooth((f-868)/50);g=.12+.88*smooth((f-862)/19)
 if f>916:g*=1-.62*smooth((f-916)/8)
 z=np.array([0,0,1.]);d=unit(c[:3]-c[3:6]);h=unit(np.cross(z,d))
 surf=a[94636:132284].reshape(181,208,3)
 m,ix=drop()
 pp=[];tt=[];count=len(p)
 def bead(pos,axes,color,mode=8):
  nonlocal count
  new=pos+(m*np.array(axes)*g)@np.stack([h,d,z])
  arr=np.zeros((len(ix),7),np.int32);arr[:,:3]=ix+count
  arr[:,3]=mode;arr[:,4:]=np.array(color,'f').view('i4')
  tt.append(arr);pp.append(new.astype('f'));count+=len(new)
 def position(v):
  row=(91.-34*v+2)*180/226.4;col=15.8+2.2*v
  i=int(row);j=int(col);row-=i;col-=j
  return (1-row)*((1-col)*surf[i,j]+col*surf[i,j+1])+row*((1-col)*surf[i+1,j]+col*surf[i+1,j+1])+.00085*d
 pos=position(u)
 bead(pos,[.00203,.00155,.00348],[.53,.292,.183])
 bead(pos+g*(d*.00144+h*.00058-z*.00114),[.00074,.00062,.0012],[1.14,.989,.863])
 bead(pos+g*(d*.00127-h*.00079+z*.00085),[.00047,.00038,.00084],[.896,.825,.761])
 for i in range(1,10):
  v=u-.021*i
  if v>0:
   bead(position(v),[.00065-i*.000035,.00051,.00092],[.417,.194,.114])
 s.tri=np.vstack([s.tri]+tt);q=np.vstack([p]+pp);s.col=np.vstack([s.col,np.zeros((len(q)-len(p),3),'f')])
 return s,q
