from pose import *
controls=['Smile','Worry','Blink','Speak','Look left','Look up']
def init(s=0,w=0,blink=0,jaw=0):
 m=Mesh();head(m,s,w,blink,jaw);return m.join()
def setup():
 m=make(0)
 f=init()
 first=m.part('10 • Sculpt').start;end=first+len(f.p)
 delta=[]
 assert np.array_equal(m.p[first:end],f.p)
 for val in [(1.38,0,0,0),(0,1,0,0),(0,0,1,0),(0,0,0,1)]:delta.append(init(*val).p-f.p)
 for s in range(2):
  d=np.zeros_like(f.p)
  for side in [-1,1]:
   sec=f.part('13 • Gaze '+str(side))
   q=f.p[sec].copy().reshape(47,103,3)
   u=lin(103);y=lin(47)[:,None]
   ux=np.broadcast_to(u,(47,103));uy=np.broadcast_to(y,(47,103))
   if s==0:ux=u-.144*side*sin(u*pi)**1.36
   else:uy=y+.177*sin(y*pi)**1.5
   from scipy.ndimage import map_coordinates
   su,sv=np.broadcast_arrays(ux,uy)
   coords=np.stack([sv*46,su*102])
   q2=v(*[map_coordinates(a,coords,order=1,mode='nearest')for a in np.moveaxis(q,-1,0)])
   d[sec]=q2.reshape(-1,3)-f.p[sec]
  delta.append(d)
 m.slice=slice(first,end);m.delta=np.stack(delta)
 return m
def evaluate(m,val,hand=0,tilt=0,yaw=0,pitch=0):
 val=np.array(val,'f');val[4:]*=1.-val[2]
 p=act(m,hand,tilt,yaw,pitch)
 rot=Rotation.from_euler('xyz',[pitch,tilt,yaw],degrees=True).as_matrix()
 # Keys are defined locally, then rotated by the head control.
 p[m.slice]+=np.einsum('i,ijk->jk',val,m.delta)@rot.T
 return p
def pair(m):
 from krishna import add
 p=evaluate(m,[.67,.17,0,0,1,.65],1,5,-36,-7.5)
 N=Mesh();add(N,[-.464,-.007,0],27);N.join()
 Q=Mesh();Q.add(p,m.t[:,:3],m.c,m.t[:,3]);Q.add(N.p,N.t[:,:3],N.c,N.t[:,3]);Q.join()
 return Q
if __name__=='__main__':
 m=setup()
 samples=[[.01,.08,0,0,0,0],[.85,0,0,0,.22,.13],[0,1,0,0,.9,.74],[.85,0,1,0,0,0],[.19,.57,.48,0,0,0],[.3,0,0,.94,.52,.37]]
 for i,r in enumerate(samples):
  view(m,23,z=1.424,h=.341,w=386,H=420,s=1,p=evaluate(m,r)).save(f'work/em{i}.jpg',quality=95)
 P=pair(m);view(P,0,1.31,.945,1400,1038,1,target=(-.221,-.012,1.36),dist=2.10).save('work/duo.jpg',quality=96)
