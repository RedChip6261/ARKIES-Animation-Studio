"""Composition adapter for the approved Lakshmi, evaluated in Episode 02 world space."""
import numpy as np,math,ctypes as ct,importlib,functools,copy
from scipy.spatial.transform import Rotation
from scene import K,L,lib,load,smooth
from correct import SARI,BLOUSE
from arm import wave
lift=lib.lift;lift.argtypes=[ct.c_void_p]*4+[ct.c_int];lift.restype=None
meta=load('assets/parts.json');a=np.load('assets/actor.npz');bind=dict(np.load('assets/bind.npz'))
native=np.load('assets/native.npz');X=native['xyz'];delta=native['shapes'].reshape(6,-1)
T=a['tri'];tint=a['tint'];RIG=meta['rig'];body=np.load('assets/body.npz')['p']
refs=np.load('assets/ribbon.npy');voice=np.load('assets/voice.npy')
def rigid(src,dst):
 src0=src.mean(0);dst0=dst.mean(0)
 u,_,vt=np.linalg.svd((src-src0).T@(dst-dst0))
 r=u@vt
 if np.linalg.det(r)<0:u[:,-1]*=-1;r=u@vt
 return r,dst0-src0@r
def pulse(f,t,w):return math.exp(-((f-t)/w)**2) if abs(f-t)<4*w else 0.
def motion(f):
 sin=math.sin
 g=lambda t,w:pulse(f,t,w)
 sw=lambda a,b,c,d:wave(f,a,b,c,d)
 fold=max((g(t,2.10)for t in (43,119,209,324,498,662,775,890,999,1106,1212,1319,1421,1532,1607,1699,1772,1879,1991,2072,2129,2238,2301,2409,2516,2586,2656,2797,2895,2958,3111,3196,3271,3346,3444,3546)),default=0.)
 speech=voice[max(0,f-2):min(3600,f+1),1]
 jaw=min(.92,.69*float(speech[len(speech)//2])+.34*float(speech.mean()))
 worry=.16+.13*sin(.022*f+.36)**2+.29*sw(104,161,304,363)+.35*sw(911,973,1087,1187)+.42*sw(1281,1336,1642,1714)+.55*sw(2111,2191,2254,2301)+.43*sw(2491,2650,2806,2897)+.70*sw(3022,3158,3290,3353)
 smile=.145+.36*g(78,57)+.34*g(875,49)+.34*g(1750,65)+.36*g(2046,67)+.31*g(2881,66)+.28*g(3309,28)
 glance=sw(213,263,655,738)+sw(1104,1142,1214,1268)+sw(1834,1912,1989,2041)+sw(2248,2290,2378,2414)+sw(2539,2641,2729,2796)+sw(3206,3238,3307,3334)
 h=-.57+.64*glance-.092*sin(.062*f)+.44*g(1734,15)+.27*g(2890,17)
 v=-.42-.46*glance+.19*sin(.059*f)+.40*g(881,41)+.64*g(3156,49)-.35*g(3289,32)
 if 1900<=f<=2010:h+=.61*g(1962,35)
 ctrl=np.array([smile,min(1,worry),fold,jaw,h*(1-fold),max(-1,v)*(1-fold)],'f')
 pitch=-3.+1.09*sin(.051*f)+2.8*g(73,6)+3.2*g(910,11)+2.2*g(1789,10)+3.6*g(2064,14)+4.9*g(3284,12)-3.4*g(3183,29)
 yaw=30.-18.5*glance+1.9*sin(.047*f)+6*g(3299,24)
 tilt=2.25*sin(.026*f+.9)+2.5*g(98,32)-2.7*g(876,48)+3.8*g(3286,29)
 return ctrl,Rotation.from_euler('xyz',[pitch,tilt,yaw],degrees=True).as_matrix().T.astype('f')
def actor(s,p,f):
 result=np.empty_like(X);q=p[s[L]]
 ids=bind['skull'];r,t=rigid(body[ids],q[ids])
 ctrl,rot=motion(f)
 pivot=np.array(RIG['head'][0],'f')
 H=rot@r;off=t+pivot@r-pivot@H
 j,k=meta['face']
 result[j:k]=(X[j:k]+(ctrl@delta).reshape(-1,3))@H+off
 result[k:]=X[k:]@H+off
 for i,side in [(18,-1),(21,1)]:
  _,st,n,_,_,bone=meta['sections'][i]
  pin=np.array(RIG[bone][0],'f')
  ang=Rotation.from_euler('xyz',[.013*math.sin(f*.234+side),.055*math.cos(f*.147+side),.022*side*math.sin(f*.115)]).as_matrix().T
  result[st:st+n]=(X[st:st+n]-pin)@ang@H+pin@H+off
 cut=len(bind['skin']);result[:cut]=q[bind['skin']]
 lo=result[bind['neck']];hi=X[9615-48:9615]@H+off
 result[cut:9615]=(lo[None]+np.linspace(.125,1.,8,dtype='f')[:,None,None]*(hi-lo)[None]).reshape(-1,3)
 result[9615:22199]=p[s[BLOUSE]]
 cloth=p[s[SARI]][:len(refs)]
 for name,start,end,ix in [('fall',22199,56524,slice(157*41,None)),('skirt',56524,90604,slice(None,157*41))]:
  base=bind[name+'_src'];target=cloth[ix]
  R,D=rigid(base[::7],target[::7])
  result[start:end]=X[start:end]@R+D
  displacement=np.ascontiguousarray(cloth-(refs@R+D),dtype='f')
  lift(result[start:end].ctypes.data,displacement.ctypes.data,bind[name+'_ids'].ctypes.data,bind[name+'_wt'].ctypes.data,end-start)
 R,D=rigid(body[bind['chest']],q[bind['chest']])
 def sm(a,b,v):
  x=np.clip((v-a)/(b-a),0.,1.);return x*x*(3.-2.*x)
 y=X[22199:56524,1];z=X[22199:56524,2]
 reach=sm(.875,1.04,z)*sm(1.33,1.235,z)*sm(.018,-.048,y)
 result[22199:56524]+=-.041*reach[:,None]*R[1]+.013*sm(1.17,1.305,z)[:,None]*R[2]
 for name,start in [('l',90604),('r',92620)]:
  sel=bind[name];ref=X[:cut][np.isin(bind['skin'],sel)]
  R,D=rigid(ref,q[sel]);result[start:start+2016]=X[start:start+2016]@R+D
 return result
@functools.lru_cache(maxsize=3)
def stage(s):
 start=s['smooth swept silver scalp'].start
 ix=next(n[3] for n in s.data if n[0]=='smooth swept silver scalp')
 end=s[SARI].stop
 tri=T.copy();tri[:,:3]+=start;tri[:,3]=1+256+(tri[:,3]<<10)
 base=s.tri[:ix].copy();C=s.col[:start].copy()
 k=s[K];C[k]=np.maximum(C[k],0)**(1/2.2)
 base[:s.data[0][4],3]|=(256+1024)
 more=s.tri[s.tri[:,0]>=end].copy();more[:,:3]+=start+len(X)-end
 model=copy.copy(s)
 model.tri=np.vstack([base,tri,more]);model.col=np.vstack([C,tint,s.col[end:]])
 assert len(model.col)>model.tri[:,:3].max()
 return model,start,end
def compose(tag,f,local):
 if tag=='tear':tag='third'
 s,p,c=importlib.import_module(tag).make(local)
 z,first,last=stage(s)
 a=actor(s,p,f)
 P=np.vstack([p[:first],a,p[last:]])
 if 3262<=f<=3324:
  import jewel
  z,P=jewel.tear(z,P,c,first,a,f)
 return z,P,c
