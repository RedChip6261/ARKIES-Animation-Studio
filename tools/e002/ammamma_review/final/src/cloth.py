from form import *
from scipy.ndimage import map_coordinates
# Work in the coordinates of the authored ribbon so every line of trim bends with the cloth.
@lru_cache(None)
def raw():return np.load('work/ribbon.npy').reshape(241,41,3).astype('f8')
def fabric(t,u,front=True):
 t,u=np.broadcast_arrays(t,u)
 idx=np.stack([t.ravel()-(157 if front else 0),u.ravel()*40])
 p=np.column_stack([map_coordinates(q,idx,mode='nearest',order=3) for q in (raw()[157:] if front else raw()[:157]).transpose(2,0,1)]).reshape(t.shape+(3,))
 x,y,z=p.T if t.ndim==1 else np.moveaxis(p,-1,0)
 if not front:
  # Narrow compressed hip, slightly asymmetrical weight, accordioned left-front folds.
  a=(t-88.2)*2*pi/156;r=1.-.083*ga(u,.45,.29)
  pleat=ga(t,91-1.8*u,9.1);phase=2*pi*(t*.255+.28*u+.048*sin(9*u)+.0013*(t-90)**2)
  amp=.0065+.0139*pleat
  h=(amp*(sin(phase)+.28*sin(2.*phase))+.005*cos(t*.83-3*u))*sm(1.,.80,u)
  e=1+.045*sin(5*a+2*u)*sm(.89,.1,u)
  x=x*r*e+.005*sin(2*pi*u)+sin(a)*h
  y=y-cos(a)*h-.004*pleat-.019*ga(t,91,11)*sm(1,.93,u)
  x+=.012*ga(u,.49,.25)*ga(t,113,15)
  z+=.014*ga(u,.5,.23)*sin(3*a)+.009*ga(u,.09,.21)*sin(6*a)
  # Ease back panel over the hips and round the top of the tucked skirt.
  y+=.021*sm(.091,.169,y)*ga(z,.797,.137)
  y+=.009*ga(t,134,11)*ga(z,.777,.13)
  x=x*(1.-.12*sm(.80,.99,z)*sm(.08,.17,abs(x)))
  y+=.008*sm(.855,.95,z)*sm(-.03,-.13,y)
  y+=.012*sm(.88,.966,z)*sm(.05,.145,y)
  x+=.006*np.sign(x)*sm(.877,.97,z)*sm(.082,.13,abs(x))
  z-=sm(.85,.97,z)*(.008+.012*sm(-.04,.172,x))
  # Extra ease on the left hip and the back of the waistband.
  x+=.0145*sm(.098,.158,x)*ga(z,.749,.084)
  x+=.007*np.sign(x)*sm(.075,.155,abs(x))*sm(-.014,.051,y)*sm(.83,.949,z)
  y+=.006*sm(.01,.086,y)*sm(.83,.949,z)
  return v(x,y,z)
 # Pin the fall against the acromion, then pass it across the bust and over the back.
 z=z-(.006+.014*sm(.043,.145,x)+.010*sm(.115,.16,x)+.017*ga(y,-.066,.036)+.005*ga(y,.068,.046))*sm(1.225,1.306,z)
 apex=sm(1.195,1.312,z)
 h=sin(2*pi*(4.61*u+.04*sin(t*.36)+.006*(t-180)))
 micro=.0042*sin(53*u+.13*t)
 y+=sm(163,177,t)*sm(-.014,-.076,y)*(.028+.01*sm(.054,.133,x)+.009*ga(z,1.009,.13)-.009*ga(z,1.117,.043)+.003*h+micro)
 y-=.013*sm(166,173,t)*ga(t,178,8.2)*sm(.98,.85,z)
 x+=.017*ga(t,173,7.9)
 y-=sm(208,217,t)*(.022+.018*ga(z,1.07,.11)+.009*ga(z,1.21,.06))*sm(.88,1.105,z)
 y+=sm(215,232,t)*(.0291+.009*sin(26*u+.46)+.027*ga(z,.8,.154))
 # Clearance over the collarbone, bust and shoulder blade.
 y-=.0177*ga(t,187.7,3.5)*ga(x,.081,.078)+.016*ga(t,195,3.5)*ga(x,.107,.082)
 y-=.010*ga(t,181,5.)*ga(x,.002,.089)
 y+=.037*ga(t,217.8,5.36)+.016*ga(t,220.3,7.1)
 z+=.006*ga(t,207,6)+.008*ga(t,214,3.5)
 x-=sm(216,234,t)*(.042+.013*sin(z*8.))
 y-=sm(213,219,t)*(.018*ga(z,1.14,.119)+.019*ga(z,.926,.14)+.012*ga(z,.80,.153))
 y-=.04*ga(t,158,3.8)*sm(.04,.14,y)
 z-=.027*ga(t,158,4.)*sm(.04,.14,y)
 z+=.0027*apex*h+sm(221,240,t)*(.008*sin(18*u)-.009*u)
 # Blend the trailing corner into the waist tuck under the reverse wrap.
 z-=.083*sm(171.,160.,t)*sm(-.031,.06,y)*sm(.12,.97,u)
 # Keep the loose end outside the hip even at the crest of a pleat.
 y+=.041*ga(t,230.,3.62)*sm(.217,.125,x)
 x-=.012*ga(t,164.,2.8)*sm(.72,.3,u)
 # Lift the lower front edge over the pleat crests, including the brocade applique.
 y-=.026*sm(173.5,177.8,t)*sm(186.,181.,t)*sm(.24,.092,u)
 return v(x,y,z)
def weave(M,fall):
 if fall:rows=np.linspace(157,240,301);cols=np.unique(np.r_[lin(91),0,.013,.021,.027,.073,.078,.087,.91,.935,.959,.996])
 else:rows=np.linspace(0,156,420);cols=np.unique(np.r_[lin(66),.005,.012,.017,.023,.031,.066,.077,.083,.090])
 t,u=np.meshgrid(rows,cols,indexing='ij')
 p=fabric(t,u,fall);x,y,z=p.transpose(2,0,1)
 if fall:
  # Soft shadow under each successive folded edge.
  co=.58+.118*cos(u*2*pi*4.61+.037*t)+.088*cos(6.1*u+z*2.7)
  border=np.minimum(u,(1-u)*1.37)
 else:
  co=.55+.135*sin(.92*t+.74*u)+.075*sin(t*.27+3*u)-.14*ga(u,.83,.23)
  border=u
 base=grad('0c493e','268160',co)
 sel=np.zeros(u.shape,dtype=int)
 def lay(indices,col,mode=0):
  base[indices]=rgb(col);sel[indices]=mode
 lay(border<.095,'783e28')
 lay(border<.086,'ffcf67',2)
 lay(border<.076,'174b41')
 lay(border<.069,'d49537',2)
 lay(border<.024,'6f3022')
 lay(border<.016,'fcbd55',2)
 lay(border<.006,'7d4125')
 if fall:
  lay(t>236.56,'944f25')
  lay(t>236.8,'efb049',2)
  lay((t>237.2)&(t<237.59),'1a493e')
  lay(t>239.65,'762c24')
  lay(t>239.9,'e9aa52',2)
 tri=strips(*t.shape,False)
 kind=sel.ravel()[tri][:,0]
 M.section('031 • Pallu' if fall else '032 • Wrapped pleats','spine-1' if fall else 'pelvis')
 M.add(p,tri,base,kind)
 # Handloom pattern on the narrow border. A diamond inside a framed flower.
 M.section('033 • Mango weave' if fall else '034 • Hem weave','spine-1' if fall else 'pelvis')
 def applique(t,u,scale,across,color,back=False):
  a=wheel(12);q=cos(a)*(.89+.11*cos(4*a));r=sin(a)*(.89+.11*cos(4*a))
  tt=t[:,None]+scale[:,None]*q[None,:];uu=u[:,None]+across*r[None,:]
  pts=fabric(tt,uu,fall)
  dd=fabric(tt+.032,uu,fall)-pts;ds=fabric(tt,uu+.00045,fall)-pts
  norm=unit(np.cross(dd,ds));orient=np.where(fall,np.where(tt>204,1.,-1.),-1.)
  if fall:axis=unit(v(.18,orient,sm(1.18,1.31,pts[...,2])*1.9))
  else:axis=unit(v(pts[...,0],pts[...,1]-.035,0))
  norm*=np.where((norm*axis).sum(-1)>0,1.,-1.)[...,None]
  pts+=norm*.00092
  m=len(pts);ii=np.arange(1,11)
  tri=np.stack([0*ii,ii,ii+1],axis=1)[None]+(np.arange(m)*12)[:,None,None]
  M.add(pts,tri.reshape(-1,3),color,2)
 if fall:
  f=np.arange(169.,197,.96)
  applique(f,f*0+.046,f*0+.235,.0135,'894214')
  for k in range(3):
   f=np.arange(178.5+k*1.39,194.,3.05)
   u=f*0+.215+k*.234
   applique(f,u,.33+0*f,.024,'ffcf66')
   applique(f+.334,u,.095+0*f,.009,'ffdf74')
   applique(f-.334,u,.095+0*f,.009,'ffdf74')
  for k in range(4):
   f=np.arange(220.+(k%2)*.91,236.,2.69)
   applique(f,f*0+.159+k*.216,f*0+.24,.018,'ebac52')
  for k in range(25):
   j=lin(12);u=k/24.
   b=fabric(np.array([239.95]),np.array([u]),True)[0]
   path=b+v(.002*sin(pi*j),.003*j,-.017*j-.009*j*abs(.5-u))
   M.tube(path,.00087+.00051*j,'ad6635' if k%2==0 else 'eca44a',1,5)
   M.ball(path[-1],[.00176,.00176,.0034],'f2b95c',2,n=8,m=6)
 else:
  f=np.arange(.7,155.3,1.83)
  applique(f,f*0+.046,f*0+.60,.0159,'894215')
  for j in range(5):
   f=np.arange(4+(j%2)*2.83,153,5.76)
   u=f*0+.154+j*.158
   applique(f,u,.359+f*0,.0064,'d89d52')
