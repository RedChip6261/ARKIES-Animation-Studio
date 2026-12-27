from model import *
from scipy.spatial.transform import Rotation,Slerp
def blendrot(R,u):return Rotation.from_rotvec(Rotation.from_matrix(R).as_rotvec()*u).as_matrix()
def basis(a,b):
 x=unit(np.array(a));z=unit(np.cross(x,b));return np.stack([x,np.cross(z,x),z],axis=1)
def arms(M):
 R=M.rig
 def at(n):return np.array(R['r-'+n][0])
 def tip(n):return np.array(R['r-'+n][1])
 a=at('upper_arm');b=at('forearm');c=at('hand')
 wrist=unit(tip('finger-3-3')-c);thumb=unit(tip('finger-1-3')-tip('finger-5-3'))
 f0=c-b
 S=rotation(b-a,[-.076,-.087,-.192])
 B=a+S@(b-a)
 F=rotation(S@f0,[.136,-.093,.119])@S
 C1=B+F@f0
 H=basis([.118,.053,.097],[-.89,.01,.52])@basis(wrist,thumb).T
 axis=unit(C1-B)
 e=unit(F@thumb-axis*(axis@(F@thumb)));g=unit(H@thumb-axis*(axis@(H@thumb)))
 twist=math.atan2(np.cross(e,g)@axis,e@g)
 F=rotate(axis,twist*.60)@F
 return [S,F,H]
def act(M,alpha=1.,tilt=0,yaw=0,pitch=0):
 p=M.p.copy();R=M.rig
 def at(n):return np.array(R[n][0])
 a=at('r-upper_arm');b=at('r-forearm');c=at('r-hand')
 S,F,H=[blendrot(q,alpha)for q in arms(M)]
 B=a+S@(b-a);C1=B+F@(c-b)
 mats=[(S,a-S@a),(F,B-F@b),(H,C1-H@c)]
 head=Rotation.from_euler('xyz',[pitch,tilt,yaw],degrees=True).as_matrix()
 neck=blendrot(head,.35);n0=at('neck');n1=at('head')
 off1=n0+neck@(n1-n0)-head@n1
 for name,i,count,f,n,bone in M.obj:
  q=p[i:i+count]
  if name in M.weights:
   w=M.weights[name];weights=[w[:,list(R).index('r-upper_arm')],w[:,list(R).index('r-forearm')],w[:,[r.startswith(('r-hand','r-finger')) for r in list(R)[:w.shape[1]]]].sum(1),w[:,list(R).index('neck')],w[:,list(R).index('head')]]
   delta=np.zeros_like(q)
   for g,(rot,t) in zip(weights,mats+[(neck,n0-neck@n0),(head,off1)]):
    sel=g>0
    delta[sel]+=(q[sel]@rot.T+t-q[sel])*g[sel,None]
   q+=delta
  elif bone=='r-forearm':q[:]=q@F.T+C1-F@c
  elif bone in ['head','drop.L','drop.R']:q[:]=q@head.T+off1
 return p
if __name__=='__main__':
 M=make(1.0)
 for i,(a,u) in enumerate([(0,1),(32,1),(-75,1),(-22,.54)]):
  p=act(M,u,-6,-12,-3)
  view(M,a,z=1.185,h=.904,w=510,H=664,s=1,vert=.011,p=p).save('work/act%d.jpg'%i,quality=96)
