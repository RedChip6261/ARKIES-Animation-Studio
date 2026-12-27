"""Side-parted silver hair, individual swept sections, tied knot, ears and heirloom gold."""
from face import *
def ears(M):
 for side in [-1,1]:
  M.section('16 • Pinna '+str(side))
  def at(x,y,d):return point(x*side,y,d)
  a=wheel(44)[None,:];u=lin(15)[:,None]
  x=81+u*(12+1.5*cos(a))*sin(a)+3.6*u*cos(a)
  y=78+u*23.2*cos(a)
  d=-2-5.3*cos(a)*u+2*ga(u,.28,.18)+7*ga(u,.77,.21)-7*(u*sin(a))**2
  M.patch(at(x,y,d),grad('8e4332',SKIN,sm(.41,.73,u)+0*x),1,True,side<0)
  M.ball(at(80.2,77,-6),[.0098,.0089,.022],SKIN,1,n=29,m=23)
  M.ball(at(82.3,60,-1),[.008,.008,.0096],SKIN,1)
  for path,r,c in [
   ([(75,91,5),(80,98,3),(89,98,0),(93,89,-1),(91,78,-1),(84,64,3)],2.2,'cc8050'),
   ([(77.2,82,2),(82,90,1),(87,90,1),(85,80,4),(82,77,4),(82,70,4)],1.77,'df8b55'),
   ([(77,85,5),(81,85,4),(82,81,4),(79,76,3)],.91,'773728')]:
   q=spline(path,37);M.tube(at(*q.T),.001*r*(sin(pi*lin(37))**.46+.05),c,1,9)
  M.section('17 • Sunflower studs '+str(side))
  # A shallow gold rosette and a small bell with a garnet bead.
  axis=unit(np.array([.51*side,-1.,0]));b=unit(np.cross([0.,0.,1.],axis));z=np.array([0.,0.,1.]);center=at(83,61.8,7)
  M.ball(center,[.007,.0031,.007],'ca761d',2,rotate([0,0,1],.49*side))
  ring(M,center+axis*.0028,axis,.0059,.00082)
  for j in range(9):
   u=2*pi*j/9;M.ball(center+axis*.0037+.00477*(b*cos(u)+z*sin(u)),[.00137]*3,'ffd777',2,n=10,m=7)
  M.ball(center+axis*.0046,[.00334]*3,'a71c26',1)
  M.ball(center+axis*.0074+z*.0012-b*.00056,[.00086]*3,'fff3a0',3,n=9,m=7)
  M.section('18 • Bell '+str(side),'drop.L' if side>0 else 'drop.R')
  q=center+axis*.0021-.011*z;ring(M,q,axis,.00365,.00115,'df8832',2,n=22)
  c=q-z*.0061
  a=wheel(36)[None,:];u=lin(9)[:,None];r=.0012+.0065*sin(1.36*u)
  pos=c+(r*(1+.055*cos(a*10)))[:,:,None]*(cos(a)[:,:,None]*b+sin(a)[:,:,None]*axis)-z*u[:,:,None]*.006
  M.patch(pos,'df8a29',2)
  for j in range(9):
   u=2*pi*j/9;M.ball(c+.0078*(b*cos(u)+axis*sin(u))-.0067*z,[.00143]*3,'ffd67c',2,n=11,m=8)
  M.ball(c-[0,0,.0092],[.00278,.00278,.00366],'c33721',1)
  M.ball(c-[0,0,.0124],[.0016]*3,'ffcb6c',2)
profile=PchipInterpolator([44,64,85,104,125,149,172,195,210,223,231,235,237],
 [[58,-18,36,-76],[69,-8,45,-95],[78,-7,77,-104],[84,-5,83,-106],[88,-4,85,-105],[89,-4,86,-101],[86,-5,82,-96],[77,-7,69,-84],[65,-9,55,-72],[48,-11,38,-57],[32,-12,22,-44],[17,-12,6,-31],[.1,-12,-11.9,-12.1]],axis=0)
def scalp(a,y):
 r,o,f,b=np.moveaxis(profile(y),-1,0)
 x=r*sin(a);c=cos(a)
 d=np.where(c>=0,o+(f-o)*np.maximum(0,c)**.84,o+(o-b)*c)
 return point(x,y,d)
def normal(p):return unit((p-point(0,133,-8))/[.084**2,.097**2,.105**2])
def lock(M,p,w,height,bias=0,threads=3,tip=False,over=False):
 n=len(p);t=lin(n);norm=normal(p)
 tangent=unit(np.gradient(p,axis=0))
 b=unit(np.cross(norm,tangent));norm=unit(np.cross(tangent,b))
 s=sin(pi*t).clip(0,1)**.38
 r=.001*w*(.18+.86*s)*(1.-.3*t) if not tip else .001*w*(.48+.63*s)*(1-t**3.5)
 u=lin(13)[:,None]*2-1
 # Shaped convex sections retain ridges and a tapered end even against the light.
 def sweep(u):
  ripple=.19*sin(5.6*u+t[None,:]*2.8+bias)+.08*cos(14*u-t[None,:]*2)
  ht=((1.-u*u).clip(0)**.6*(1+ripple)-.27)*height*.001
  return p[None]+(u*r)[...,None]*b[None]+ht[...,None]*norm[None]*(.15+.85*s[None,:,None])
 q=sweep(u)
 op=.17+.57*(1-u*u)+.17*cos(t[None,:]*8.1+bias)+.065*sin(14*u-3*t)+.16*sm(.226,.237,q[:,:,2]-Z0)
 clr=grad('5f5a63','e1dfd4',sat(op))
 M.patch(q,clr,4,False,True)
 for j in range(threads):
  uu=(-.82+j*1.63/max(1,threads-1))+.056*sin(8.9*t+bias+j)
  line=sweep(uu[None,:])[0]+norm*.00022
  M.tube(line,.00025*(.08+s)*(.86 if j%2 else 1.11),('5f5660' if j%2==0 else 'f0ebdf'),4,5,norm,.68)
def hair(M):
 M.section('20 • Silver foundation')
 a=wheel(132)[None,:];e=np.arccos(cos(a))
 low=PchipInterpolator([0,.21,.52,.79,1.0,1.20,1.27,1.45,1.64,2.05,2.48,3.142],[155,161,158,151,139,111,94,100,103,79,61,56])(e)
 y=low+(237-low)*lin(50)[:,None]
 q=scalp(a,y)
 shade=.16+.41*sm(71,225,y)+.071*sin(23*a+(y-120)*.046)
 M.patch(q,grad('555262','c9c3ba',shade),4)
 # Start at a central part and arc back in overlapping locks.
 paths=[
 [(0,156),(.29,164),(.67,164),(1.03,149),(1.33,119),(1.55,105),(1.94,92),(2.49,75)],
 [(0,162),(.29,171),(.68,170),(1.09,154),(1.49,128),(1.95,106),(2.64,83)],
 [(0,171),(.42,178),(.88,175),(1.35,154),(1.78,131),(2.24,107),(2.77,90)],
 [(0,181),(.51,188),(1.09,180),(1.59,159),(2.08,128),(2.58,103),(2.93,93)],
 [(0,193),(.52,199),(1.24,192),(1.87,161),(2.39,127),(2.83,104)],
 [(0,204),(.61,211),(1.44,202),(2.06,170),(2.61,134),(3,105)],
 [(0,216),(.71,222),(1.57,212),(2.36,178),(2.77,137),(3.04,108)],
 [(0,227),(.83,231),(1.91,223),(2.61,185),(2.94,144),(3.10,110)],
 [(0,234.4),(1.15,236.1),(2.47,227),(2.92,194),(3.08,145),(3.132,111)]]
 for side in [-1,1]:
  M.section('21 • Swept locks '+str(side))
  for j,curve in enumerate(paths):
   a,y=PchipInterpolator(lin(len(curve)),curve)(lin(62)).T
   u=lin(len(a));a=side*a+.031*(1-u)**3
   # Offset the part and stagger groups of locks over the temple.
   y+=min(1,(8-j)*.5)*(1.31*sin(j*4.7+side*2.1)+2.98*sin(5*u+side+j*.8))*sin(np.pi*u)
   a+=.032*sin(u*9+j*.97+side*.7)*sin(pi*u)
   p=scalp(a,y+.76*side*sin(pi*u));p+=normal(p)*(.0016+.0024*sin(np.pi*u))[:,None]
   lock(M,p,12.1+1.0*cos(j*1.6) if j else 10.4,5.8 if j<5 else 4.8,j*2.432,4 if j<4 else 3)
  # Curving temples, grey roots and two loose side curls.
  paths2=[
  ([(3,157,88),(21,165,88),(45,162,77),(66,152,62),(76,139,45),(81,123,34),(80,105,28),(77,93,17)],6.9,3.6),
  ([(62,152,63),(74,143,52),(82,130,31),(83,112,28),(80,99,25),(78,87,16)],5.9,3.3),
  ([(68,145,57),(75,131,53),(73,114,51),(76,101,48),(81,91,43),(80,80,40),(77,74,39)],2.85,1.56),
  ([(81,132,36),(84,110,27),(84,99,24),(80,88,29),(77,78,32)],2.42,1.72),
  ([(81,102,-41),(82,88,-38),(78,72,-39),(67,57,-29),(61,44,-24)],4.05,2.1)]
  for j,(q,width,h) in enumerate(paths2):
   x,y,d=spline(q,43).T;p=point(x*side,y,d)
   lock(M,p,width,h,j+side,2,True)
   if j in (0,2,3):
    u=lin(len(p));offset=.0018*sin(u*pi)
    M.tube(p+v(side*offset,offset*-1.2,-offset*.46),.000385*(.002+sin(u*pi)**.53),'776773',4,5)
 M.section('22 • Coil')
 ctr=point(0,76,-107);axis=np.array([0,.976,.216])
 M.ball(ctr,[.056,.050,.047],'655863',4,n=54,m=29)
 for j in range(11):
  u=lin(45);a=2*pi*j/11+u*1.75;b=pi*(u-.5)
  radial=v(cos(b)*sin(a),sin(b),cos(b)*cos(a))
  p=ctr+radial*[.055,.048,.047]
  M.tube(p,.002+.008*sin(u*pi)**.6,grad('776879','b5afaa',sin(u*pi)**.95+.11*sin(j*3.4)),4,13,radial,.52)
  M.tube(p+radial*(.0014+.0044*sin(u*pi)**.6)[:,None],.00036*sin(pi*u),'d9ccbe',4,5,radial)
 M.ball(ctr+[0,.051,0],[.0135,.0047,.0125],'754e51',1)
 for d,r,col in [(-.031,.042,'a73230'),(-.029,.043,'cc8129'),(-.026,.044,'a73230')]:
  ring(M,ctr+axis*d,axis,r,.0023,col,2 if col[0]=='c' else 1)
