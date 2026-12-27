"""Ammamma portrait • hand-laid meridians measured in millimetres.
Local axes are across the face, height from chin, distance forward of the skull.
"""
from form import *
Z0=1.329;Y0=-.043
skull=np.array([
[-2,.25,48,49,47],[0,14,46,63,33],[4,24,40,73,16],[10,37,30,78,-1],[17,47,22,78,-13],[25,56,14,78,-28],[36,66,7,78,-43],[49,75,1,78,-60],[61,80,-1,78,-76],[76,82,-2,78,-87],[92,81,-2,78,-93],[105,81,-2,78,-96],[120,82,-2,82,-98],[136,83,-2,82,-97],[153,82,-3,80,-94],[171,78,-4,74,-89],[189,69,-6,63,-78],[204,56,-7,47,-66],[216,37,-9,29,-49],[222,21,-10,11,-31],[224.4,.3,-10,-9.7,-10.3]])
section=PchipInterpolator(skull[:,0],skull[:,1:],axis=0)
def point(x,y,d):return v(.001*x,Y0-.001*d,Z0+.001*y)
def dome(x,y,smile=0):
 a=abs(x);r,o,f,b=np.moveaxis(section(y),-1,0)
 D=o+(f-o)*(1-(x/r)**2).clip(0,1)**(.377+.123*sm(139,203,y))
 D+=5.2*ga(a,39,24)*ga(y,71+4*smile,17)+2.*ga(a,19,16)*ga(y,46,16)
 D+=3.5*ga(a,29,22)*ga(y,119,10)-4.4*ga(a,36,22)*ga(y,99,13)
 D-=2.0*ga(a,58,13)*ga(y,110,23)
 D-=1.3*ga(a,39,13)*ga(y,45,15)
 D-=1.13*ga(a,19+(61-y)*.284,2.5)*ga(y,46,14)
 D+=3.3*ga(a,0,22)*ga(y,36,10)+1.35*ga(a,0,12)*ga(y,14,7)
 D+=11.1*ga(a,0,9.5)*ga(y,93,24)+17.1*ga(a,0,11.6)*ga(y,71.5,10.8)
 D+=6.0*ga(a,12.85,5.6)*ga(y,65,5.5)+3.6*ga(a,0,4.6)*ga(y,61,6)
 D-=1.4*ga(a,0,2.5)*ga(y,52,6)
 return D
def patchcolor(A,shade,w):
 b=rgb(shade);return A+(b-A)*np.asarray(w)[...,None]
def spot(x,y,z=0,smile=0):return point(x,y,dome(x,y,smile)+z)
def rail(M,x,y,w,c,kind=3,z=.5,smile=0,n=6):
 M.tube(spot(x,y,z,smile),np.maximum(.009,w)*.001,c,kind,n)
def shaped(M,x,upper,lower,c,dep,smile=0,mode=3,rows=5):
 a=lin(rows)[:,None];y=lower*(1-a)+upper*a;d=dep(a)if callable(dep)else dep
 q=spot(x,y,d,smile);M.patch(q,c,mode,False)
def head(M,s=0,worry=0,blink=0,jaw=0):
 M.section('10 • Sculpt')
 A=wheel(208)[None,:];y=np.linspace(-2,224.4,181)[:,None]
 r,o,f,b=np.moveaxis(section(y),-1,0);x=r*sin(A);fr=cos(A);a=abs(x)
 D=np.where(fr>0,dome(x,y,s),o+(o-b)*fr)
 q=point(x,y-jaw*6*sm(42,5,y)*sm(-.65,.8,fr),D)
 base=grad('b16844',SKIN,sm(-.45,.81,fr)+x*0)
 for col,h in [
 ('e08b58',.43*ga(a,18,32)*ga(y,110,77)),('c55942',.48*ga(a,46,22)*ga(y,74+4*s,14)),
 ('944337',.19*ga(a,42,22)*ga(y,86,6)),('934634',.52*ga(a,36,23)*ga(y,103,11)),
 ('a64b38',.34*ga(a,10,12)*ga(y,62,5)),('c55341',.52*ga(a,0,10)*ga(y,70,7)),
 ('f4ae70',.36*ga(a,0,5.6)*ga(y,91,20)),('f2a26a',.32*ga(a,0,13)*ga(y,14,7)),
 ('783530',.33*ga(a,0,12)*ga(y,31,4)),('9c4a36',.36*ga(a,19+(61-y)*.284,2.75)*ga(y,46,13)),
 ('eca070',.31*ga(a,47,17)*ga(y,72,6)),('864433',.28*sm(135,169,y))]:
  base=patchcolor(base,col,h*sm(.02,.55,fr))
 M.patch(q,base,1)
 t=lin(42);h=sin(t*pi)**.58
 # Three subtle swept forehead expression creases.
 M.section('11 • Age and expression')
 for j in range(3):
  x=(2*t-1)*[27,38,30][j]
  y=136+6*j+.0033*x*x+.55*sin(t*9+j)-.9*worry
  rail(M,x,y,h*(.28 if j!=1 else .36),'9d543f',1,.32)
  rail(M,x,y+.67,h*.26,'e09464',1,.28)
 for sign in [-1,1]:
  x=sign*(12+6*t);y=121+5.6*t+2*worry
  rail(M,x,y,h*.45,'97513c',1,.4)
  x=sign*(16.5+11*t+1.9*sin(pi*t)+s*2*t);y=62-30*t+3*s*t
  rail(M,x,y,h*(.55+.21*s),'914936',1,.40,s)
  rail(M,x+sign*1.15,y+.34,h*.41,'e39061',1,.30,s)
  x=sign*(25+7*t);y=34-11*t
  rail(M,x,y,h*.37,'a0523c',1,.37,s)
  # Small triangular alae and the reflected edge of the nose.
  x=sign*(4.7+9*t);y=62+2.08*sin(pi*t)+.31*t
  rail(M,x,y,h*.96,'58262a',3,.62,s)
  x=sign*(14.35+2.8*sin(t*pi*.83));y=70-8*t
  rail(M,x,y,h*.48,'9a4431',1,.46,s)
  x=sign*(6.5+4.1*t);y=59.75-.68*t
  rail(M,x,y,h*.32,'ed9764',1,.35,s)
 rail(M,-1.5+3*t,70.4+.64*sin(t*pi),h*.68,'ffd391',3,.79,s)
 M.section('12 • Lips')
 t=lin(72);a=2*t-1;f=sin(pi*t).clip(0,1)**.61
 x=(20.8+3.1*s-2.9*jaw)*a;u=40.65+(.74+5.25*s-2.31*worry)*a*a+.72*sin(t*pi)+.48*a*s
 upper=u+.08+f*(2.26+1.4*ga(abs(a),.26,.218));lower=u-f*(3.85+7*jaw)
 shaped(M,x,upper,u,'903e37',lambda b:.54+1.62*sin(b*pi*.81)*f,s,1)
 shaped(M,x,u-7*jaw*f,lower,'c35b4b',lambda b:.56+2.6*sin(b*pi*.96)*f,s,1)
 shaped(M,x,u+.59*f,u-(.61+7*jaw)*f,'491e26',2.0*f+.85,s)
 rail(M,x,u-.6*f,.36*f,'63292b',3,2.99*f+1,s)
 rail(M,x*.34,38.63+.48*a*a-jaw*6.95,.37*f,'ec906a',3,3.46,s)
 for sign in [-1,1]:
  b=sign*(20.6+3.2*s-2.9*jaw+2*t);y=41.2+4.95*s-2.32*worry+.52*s*sign+.92*(t-.5)
  rail(M,b,y,.81*f,'75302c',3,.84,s)
 for sign in [-1,1]:eye(M,sign,s,worry,blink)
 M.section('15 • Kumkum and nose pin')
 y=128.4;ctr=spot(.18,y,1.04)
 M.ball(ctr,[.005,.00152,.0052],'892021',1,n=32,m=16)
 M.ball(ctr+[0,-.00078,.00069],[.00428,.00144,.00434],'ce291c',1,n=32,m=14)
 M.ball(spot(13.4,67.2,1.07),[.00215]*3,GOLD,2)
 M.ball(spot(13.22,67.6,2.67),[.0011]*3,'fff3cc',3)
def eye(M,side,s,worry,blink):
 M.section('13 • Gaze '+str(side))
 # A convex corneal patch sits in the socket. Lid arcs share its endpoints.
 def coord(t,gaze=True):
  h=sin(pi*t).clip(0,1);x=side*(16.1+39.3*t)
  under=96.7-1.25*t-4.7*h**.86+s*(1.4*h+.93*t)
  upper=96.7-1.25*t+(11.44-1.3*s+worry)*h**.82+1.16*sin(2*pi*t)-worry*(t-.5)*h*3.
  close=96.8-1.25*t-3.23*h+.86*s
  lo=mix(under,close,blink);hi=mix(upper,close+.015*h,blink)
  return x,lo,hi
 t=lin(103);b=lin(47)[:,None];x,lo,hi=coord(t);y=lo*(1-b)+hi*b
 h=sin(t*pi).clip(0,1)
 dep=.79+1.7*h+3.45*sin(b*pi)**.94*h*(1.-blink)
 q=spot(x,y,dep,s)
 eyeX=34.47+.42*side
 dx=abs(x)-eyeX;dz=lo*(1-b)+hi*b-99.56+s*.71
 e=np.hypot(dx,dz)
 white=grad('e0bfaa','fff0da',sm(.95,.56,b)+0*x)
 iris=grad('381b25','ad5830',sm(3.8,-7.4,dz))
 iris=patchcolor(iris,'28151e',sm(7.5,8.55,e))
 iris=patchcolor(iris,'211521',sm(5.32,4.6,e))
 iris=patchcolor(iris,'e19840',ga(e,6.63,.66)*sm(1,-7,dz)*.86)
 c=white+(iris-white)*sm(9.42,8.7,e)[...,None]
 c=patchcolor(c,'512430',.24*sm(.70,1,b));c=patchcolor(c,'fffaf2',sm(2.33,1.59,np.hypot(dx*side+2.91,dz-2.6)))
 c=patchcolor(c,'ffe1aa',sm(1.34,.76,np.hypot(dx*side-3.51,dz+3.92)))
 M.patch(q,c,3,False,side<0)
 M.section('14 • Lids and brows '+str(side))
 # Sculpted upper eyelid hood with a dark lash edge and narrowing tips.
 taper=h**.53
 shaped(M,x,hi+(4.1+1.1*blink)*taper,hi-.09,'ad5c42',lambda u:.82+(1-u)*h*2.68,s,1,7)
 shaped(M,x,hi+(.18+1.9*taper+.8*t)*taper**.38,hi-taper*.99,INK,lambda u:1.22+4*h,s)
 rail(M,x,lo+.12,h**.44*(.49+.30*t),'57282a',3,1.09+2.31*h,s)
 rail(M,x,lo-1.19,h**.61*(.82+.27*t),'ef9a73',1,.78+1.79*h,s)
 rail(M,x,hi+4.63*taper+.65, .62*taper,'783b34',3,1.+.47*h,s)
 # Puff of the cheek, crow's feet, bags and a fine reflected crease.
 x2=side*(17.6+t*37.65);y2=92-.55*t-6.57*h**.80+s*1.26
 rail(M,x2,y2,.67*taper,'8f473b',1,.53,s)
 rail(M,x2,y2+1.1,.42*taper,'ea9465',1,.5,s)
 rail(M,x2+side*6,y2-2.61+4*t**3,.42*taper,'9a503b',1,.49,s)
 for i in range(3):
  x3=side*(53.1+(9.8+i*.91)*t)
  y3=95.58-i*1.38+t*(2.3-i*3.37)+s
  rail(M,x3,y3,.48*taper,('56252b' if i==0 else '904939'),1,.63,s)
 for j in range(3):
  x3=side*(51+j*1.55+(4.6-j*.28)*t)
  y3=99-j*.86+t*(3.45-j*.45)-sin(t*pi)*.76+s*.26
  rail(M,x3,y3,.52*(1-t)+.065,INK,3,.77,s)
 x=side*(14+t*46.7);y=115.9+.83*cos(t*pi)+4.95*sin(pi*t)-3.45*t*t+worry*(7.-10.*t)-1.6*s
 wide=(2.55+1.64*sin(pi*t)**.68-1.93*t)*sm(1,.77,t)**.56*sm(0,.10,t)**.48
 shaped(M,x,y+wide,y-wide,'594345',.82,s,1)
 shaped(M,x,y+wide*.95,y-.1*wide,'887272',1.02,s,1)
 for j in range(4):
  rail(M,x,y+wide*(.63-j*.42)+.17*sin(t*23+j),.205*taper,'b4a49c' if j<2 else '4d3c40',1,1.17,s)
