"""Build the rig packet and animation curves. No flattened artwork or painted plates."""
from perform import *
import hashlib
def performance(f):
 r=float(f)
 def swell(start,end):return float(sm(start,end,r))
 def event(center,span):return float(ga(r,center,span))
 def close(ctr):return swell(ctr-3.,ctr)* (1-swell(ctr+.43,ctr+4.))
 blink=max(close(c) for c in (24,75,122,189,237,279,321))
 turn=swell(20,53);w=swell(246,282);h=swell(259,293)
 glance=.74*swell(16,22)-.56*swell(57,67)+.45*swell(242,250)-.45*swell(312,322)
 up=-.74+.88*swell(18,27)+.47*event(48,12)+.42*w-.46*event(281,8)
 smile=.15+.49*swell(33,62)-.41*swell(80,102)+.19*swell(178,206)+.54*swell(274,312)-.17*swell(329,348)
 worry=.47-.37*swell(25,56)+.24*event(247,23)-.08*swell(285,320)
 controls=[smile,worry,blink,.071*event(260,8)+.08*event(307,7),glance*(1-blink),up*(1-blink)]
 hand=.021+.011*sin(f*.059)+.941*h+.036*event(294,11)
 tilt=-2.5+5.8*turn+.72*sin(f*.052)+.57*event(49,9)+1.8*w-2.35*event(303,13)
 yaw=8-18.6*turn+7*swell(59,83)+4.1*sin(.039*f+.19)-6*w+4*event(308,16)
 pitch=8.4-12.8*turn+3.9*event(51,7)+4.*swell(73,92)+1.88*sin(f*.054)+5.8*event(281,8)-3.2*event(301,9)+3.0*event(328,10)
 if f<=84:
  t=(f-1)/83;a=36-29*(.35*t+.65*sm(0,1,t))
  z=1.396+.015*t;height=.476-.074*sm(0,1,t);dist=1.28;offset=[0,-.042,z];vert=.005-.025*t
 elif f<=244:
  t=(f-85)/159;a=7+360*(.78*t+.22*sm(0,1,t))
  height=1.855+.034*sin(t*pi)**2;dist=4.72;offset=[0,.014,.786];vert=.023
 else:
  t=(f-245)/103;a=18-29*t;z=1.175+.065*sm(.02,.97,t)
  height=1.085-.25*sm(.05,1,t);dist=2.39;offset=[-.021,-.04,z];vert=.025
 look=np.array(offset);eye=look+dist*unit(v(sin(np.deg2rad(a)),-cos(np.deg2rad(a)),vert))
 S,F,H=arms(M);head=Rotation.from_euler('xyz',[pitch,tilt,yaw],degrees=True).as_matrix()
 rots={n:r.tolist()for n,r in [('head',head),('neck',blendrot(head,.35)),('r-upper_arm',blendrot(S,hand)),('r-forearm',blendrot(F,hand)),('r-hand',blendrot(H,hand))]}
 # Breathing and a tiny shift toward the listener. Keep the stance planted.
 pulse=sin(.058*f-.3+.2*sin(.021*f))
 chest=Rotation.from_euler('xyz',[.55*pulse+.8*event(288,18),-.43+.48*sin(.041*f)-.7*w,1.9*sin(.022*f)-1.26*w],degrees=True).as_matrix()
 rots['spine-1']=chest.tolist()
 for side,prefix in [(1,'l-'),(-1,'r-')]:
  # Asymmetric arm hang, thumb adduction and finger curl releasing toward contact.
  q=1.-sm(.02,.83,hand) if side<0 else 1.
  def offset(name):return np.subtract(*M.rig[prefix+name][1::-1])
  target=[side*(.062 if side==1 else .067),-.025+.004*pulse,-.197]
  shoulder=rotation(offset('upper_arm'),target)
  target=[side*(.022 if side==1 else .019),(-.098 if side==1 else -.123)+.006*sin(.064*f+side),-.181]
  fore=rotation(shoulder@offset('forearm'),target)@shoulder
  palm=rotation(fore@offset('hand'),[-side*.006,-.024+.005*pulse,-.088])@fore
  palm=rotate(unit(palm@offset('hand')),side*.173)@palm
  for k,rel in [('upper_arm',shoulder),('forearm',fore),('hand',palm)]:
   n=prefix+k
   rots[n]=(chest@np.array(rots.get(n,np.eye(3)))@blendrot(rel,q)).tolist()
  for finger in range(1,6):
   rel=np.array(rots[prefix+'hand'])
   flex=q*(1+.093*sin(.14*f+.8*finger))+.29*event(281+finger,6)
   for joint in range(1,4):
    name=prefix+'finger-%d-%d'%(finger,joint)
    if finger==1:
     bend=rotate([1,0,0],(.21 if joint==1 else .035)*flex)@rotate([0,1,0],-side*(.243 if joint==1 else .062)*flex)
    else:
     bend=rotate([0,1,0],side*flex*(.093 if joint==1 else .158 if joint==2 else .076)*(.66+.128* (finger-2)))
    rel=rel@bend
    rots[name]=rel.tolist()
 for side,key in [(1,'drop.L'),(-1,'drop.R')]:
  rots[key]=Rotation.from_euler('xyz',[pitch*.19+sin(f*.307)*(.47+3.*event(46,12)+1.78*event(293,12)),.12*tilt+side*1.5*sin(f*.23),yaw*.64],degrees=True).as_matrix().tolist()
 return dict(controls=list(map(float,controls)),hand=float(hand),angles=[float(tilt),float(yaw),float(pitch)],rots=rots,camera=[*eye,*look,float(height),float(np.deg2rad(a)),f/24,0.])
def store(M):
 # Store per-section topology, data ranges and facial deformations.
 for n,a,c,t,nf,b in M.obj:
  if n.startswith('18'):
   u=M.p[a:a+c];center=u.mean(0);center[2]=u[:,2].max()
   M.rig[b]=[center.tolist(),(center-[0,0,.022]).tolist(),'head',[0.,-1.,0.]]
 metadata=dict(sections=M.obj,rig=M.rig,keys=controls,face=[M.slice.start,M.slice.stop],weightnames=list(M.weights),duration=348)
 Path('work/parts.json').write_text(json.dumps(metadata,ensure_ascii=False))
 seq=[performance(i) for i in range(1,349)]
 Path('work/acting.json').write_text(json.dumps(seq))
 np.savez('work/actor.npz',xyz=M.p,tint=M.c,tri=M.t,shapes=M.delta,**{'weights'+str(i):w for i,w in enumerate(M.weights.values())})
 print('vertices',len(M.p),'triangles',len(M.t),'parts',len(M.obj),'bones',len(M.rig),'keys',len(controls),flush=True)
 return seq
if __name__=='__main__':
 M=setup();seq=store(M)
 for f in [1,24,44,64,86,125,162,208,244,245,266,278,294,311,321,348]:
  cfg=seq[f-1];cam=cfg['camera'];pos=evaluate(M,cfg['controls'],cfg['hand'],*cfg['angles'])
  im=view(M,a=np.rad2deg(cam[7]),target=cam[3:6],dist=np.linalg.norm(np.array(cam[:3])-cam[3:6]),h=cam[6],w=225,H=400,s=2,p=pos)
  im.save('work/take%03d.jpg'%f,quality=93)
 Q=pair(M);view(Q,0,h=.88,w=2000,H=1400,s=2,target=(-.223,-.017,1.366),dist=2.1).save('art/Krishna_and_Ammamma.jpg',quality=97,subsampling=0)
