from pathlib import Path
import numpy as np,ctypes as C,json,math,sys,time,os
from math import pi
from scipy.interpolate import CubicSpline,PchipInterpolator
from scipy.spatial.transform import Rotation
from functools import lru_cache
from PIL import Image
from numpy import sin,cos,sqrt,exp,abs
def sat(t):return np.clip(t,0,1)
def sm(a,b,t):q=sat((t-a)/(b-a));return q*q*(3-2*q)
def mix(a,b,r):return a+(b-a)*r
def ga(x,a,w):return exp(-((x-a)/w)**2)
def unit(x):return x/np.linalg.norm(x,axis=-1,keepdims=True).clip(1.e-9)
def v(*a):return np.stack(np.broadcast_arrays(*a),axis=-1)
def rgb(a):return np.array(bytes.fromhex(a).hex() and list(bytes.fromhex(a)),float)/255. if type(a)==str else np.asarray(a)
def grad(a,b,u):return mix(rgb(a),rgb(b),np.asarray(u)[...,None])
def lin(n):return np.linspace(0,1,n)
def wheel(n):return (2*pi/n)*np.arange(n)
def rotation(a,b):
 a,b=unit(a),unit(b);z=np.cross(a,b);return Rotation.from_rotvec(unit(z)*np.arctan2(np.linalg.norm(z),a@b)).as_matrix()
def rotate(ax,q):return Rotation.from_rotvec(np.array(ax)*q).as_matrix()
def spline(k,n):
 a=np.array(k,dtype=float);return CubicSpline(lin(len(k)),a,bc_type='natural')(lin(n))
@lru_cache(None)
def strips(m,n,wrap=True,back=False,full=False):
 a=np.arange(m*n,dtype='i').reshape(m,n);b=np.roll(a,-1,axis=1);c=np.roll(b,-1,axis=0);d=np.roll(a,-1,axis=0)
 g=np.stack([a,b,d,d,b,c],axis=-1)
 if not wrap:g=g[:,:-1]
 if not full:g=g[:-1]
 q=g.reshape(-1,3)
 return q[:,::-1].copy() if back else q.copy()
class Mesh:
 def __init__(self):
  self.ps=[];self.cs=[];self.ts=[];self.obj=[];self.n=0;self.f=0;self.name='Face';self.bind='head';self.weights={}
 def section(self,name,bind='head'):
  self.name=name;self.bind=bind
 def add(self,q,t,col,kind=0,weight=None):
  q=np.asarray(q).reshape(-1,3);col=np.broadcast_to(rgb(col).reshape(-1,3),q.shape)
  tr=np.zeros((len(t),7),'i');tr[:,:3]=t+self.n;tr[:,3]=kind
  if weight is not None:self.weights[self.name]=weight.astype('f')
  if not self.obj or self.obj[-1][0]!=self.name:self.obj.append([self.name,self.n,0,self.f,0,self.bind])
  self.obj[-1][2]+=len(q);self.obj[-1][4]+=len(tr)
  self.ps.append(q.astype('f'));self.cs.append(col.astype('f'));self.ts.append(tr);self.n+=len(q);self.f+=len(tr)
 def patch(self,q,col,kind=0,wrap=True,back=False,full=False):
  self.add(q,strips(*q.shape[:2],wrap,back,full),col,kind)
 def ball(self,ctr,sizes,col,kind=0,ang=None,n=18,m=12):
  a=wheel(n)[None,:];b=(pi*(lin(m)-.5))[:,None]
  q=v(cos(b)*sin(a),-cos(b)*cos(a),sin(b))*sizes
  if ang is not None:q=q@ang.T
  self.patch(q+np.asarray(ctr),col,kind)
 def tube(self,path,w,col,kind=0,n=7,normal=(0,-1,0),flatten=1.,loop=False):
  p=np.array(path);u=unit(np.roll(p,-1,axis=0)-np.roll(p,1,axis=0))if loop else unit(np.gradient(p,axis=0))
  b=unit(np.cross(u,np.asarray(normal)));a=unit(np.cross(b,u))
  t=wheel(n)[None,:,None];rad=np.array(w).reshape(-1,1,1)
  q=p[:,None]+rad*(b[:,None]*sin(t)+a[:,None]*(cos(t)*np.asarray(flatten).reshape(-1,1,1)))
  c=rgb(col)
  if c.ndim==2:c=np.broadcast_to(c[:,None,:],q.shape)
  self.patch(q,c,kind,True,False,loop)
 def join(self):
  self.p=np.concatenate(self.ps);self.c=np.concatenate(self.cs);self.t=np.concatenate(self.ts);self.ps=[];self.cs=[];self.ts=[]
  assert np.isfinite(self.p).all() and np.isfinite(self.c).all()
  return self
 def part(self,n):
  for name,a,b,*l in self.obj:
   if name==n:return slice(a,a+b)
@lru_cache(None)
def lib():
 d=C.CDLL(str(Path('work/raster.so').resolve())).draw_frame;d.restype=None;d.argtypes=[C.c_int]*4+[C.c_void_p]*5;return d
def view(mesh,a=0,z=1.408,h=.402,w=600,H=650,s=1,bg=0,vert=0,dist=None,target=None,tm=0,p=None):
 a=np.deg2rad(a);dist=dist or max(h*2.05,.75)
 look=np.array(target if target is not None else [0,-.044 if z>1.2 else 0,z]);eye=look+dist*unit(v(sin(a),-cos(a),vert))
 cam=np.array([*eye,*look,h,a,tm,bg],'f')
 data=[mesh.p if p is None else p,mesh.c,mesh.t,cam]
 assert all(v.flags.c_contiguous and v.itemsize==4 for v in data)
 out=np.empty((H*s,w*s,3),'u1');lib()(w*s,H*s,len(data[0]),len(data[2]),*[v.ctypes.data for v in data+[out]])
 im=Image.fromarray(out)
 return im if s==1 else im.resize((w,H),Image.Resampling.LANCZOS)
SKIN='c67e52';GOLD='f5bd58';INK='341c28'
def ring(M,c,axis,r,w,color=GOLD,kind=2,n=56,k=9):
 axis=unit(axis);a=unit(np.cross(axis,[0,1,0] if abs(axis[1])<.86 else [1,0,0]));b=np.cross(axis,a)
 t=wheel(n)[:,None];M.tube(c+r*(cos(t)*a+sin(t)*b),w,color,kind,k,axis,loop=True)
