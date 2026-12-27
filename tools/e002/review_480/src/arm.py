"""Two-link solve in world space, using the live character's original skin weights."""
from correct import *
from scipy.spatial.transform import Rotation
wt={L:np.load('assets/unique_weights.npy'),BLOUSE:np.load('assets/connected_weights.npy')}
def matrix(a,b):
 a,b=unit(a),unit(b);ax=np.cross(a,b);n=np.linalg.norm(ax);ang=math.atan2(n,np.dot(a,b))
 return Rotation.from_rotvec(ax*ang/max(n,1e-9)).as_matrix()
def turn(axis,ang):return Rotation.from_rotvec(np.array(axis)*ang).as_matrix()
def wave(f,a,b,c,d):return smooth((f-a)/(b-a))*(1-smooth((f-c)/(d-c)))
def reach(s,p,left,wrist,goal,alpha,twist=None,pole=None,elbow=None):
 if alpha<=0:return
 if left:
  A=np.array([.15416,-.42358,1.11076]);B=np.array([.222,-.4981,.9275]);side=0;letter='l'
  if pole is None:pole=[.29,-.6,.885]
 else:
  A=np.array([-.01362,-.15394,1.13404]);B=np.array([-.067,-.0935,.941]);side=3;letter='r'
  if pole is None:pole=[-.15,-.045,1.03]
 if elbow is not None:B=np.array(elbow)
 C=np.array(wrist);d=lerp(C,np.array(goal),alpha)
 # Arc away from the chest during the reach.
 d[1]-=(.030 if left else .016)*math.sin(math.pi*alpha)
 l1=np.linalg.norm(A-B);l2=np.linalg.norm(C-B);axis=unit(d-A);dist=np.clip(np.linalg.norm(d-A),abs(l1-l2)+.01,l1+l2-.001);d=A+axis*dist
 a=(l1*l1-l2*l2+dist*dist)/(2*dist);h=np.sqrt(max(0.,l1*l1-a*a))
 elbow=lerp(B,np.array(pole),alpha);j=elbow-A
 bend=unit(j-axis*np.dot(j,axis));b=A+axis*a+bend*h
 first=matrix(B-A,b-A);second=matrix(C-B,d-b)
 if twist is None:third=second
 else:third=Rotation.from_rotvec(Rotation.from_matrix(twist).as_rotvec()*alpha).as_matrix()
 for name,weights in wt.items():
  v=p[s[name]];w=weights[:,side:side+3]
  assert len(v)==len(w)
  change=np.zeros_like(v)
  for i,(src,dst,mat) in enumerate(((A,A,first),(B,b,second),(C,d,third))):
   ids=np.nonzero(w[:,i]>0)[0];q=v[ids];change[ids]+=((q-src)@mat.T+dst-q)*w[ids,i,None]
  v+=change
 for name in s.ids:
  if name.startswith(letter+' aged brass bangle'):
   q=p[s[name]];q[:]=(q-B)@second.T+b
def hair(s,p,b,f):
 t=wave(f,754,817,855,914)
 if t<=0:return
 goal=np.array([-.171,-.189,1.376])+.012*np.sin((f-817)*.09)*np.array([0.,1.,-.15])
 reach(s,p,False,b[7],goal,t,matrix([0,-.038,-.099],[-.125,.02,-.023]),[-.071,-.067,1.282])
def picture(s,p,b,f):
 approach=wave(f,728,774,800,848)
 u=smooth((f-775)/20)
 pivot=np.array([.535,-.48,.645]);R=turn([-.866,-.50,0],-.096*(1-u))
 for key in framebits():
  if key in s.ids:
   pp=p[s[key]];pp[:]=(pp-pivot)@R.T+pivot
 edge=p[s['Scene2 teak frame vertical']];goal=edge.mean(0)+[-.143,-.049,.107]
 reach(s,p,True,b[6],goal,approach,turn([0,0,1],-2.91),[.185,-.598,.97])
 flame=p[s['Scene2 small wick flame']];flame[:,0]+=(.002*math.sin(f*.181)+.001*math.sin(f*.52))*np.clip((flame[:,2]-.67)/.035,0,1)
@lru_cache(maxsize=1)
def framebits():
 return [n for n,v in load('meta/portrait.json')['objects'].items()if v[4]=='Scene2 father shrine frame pivot']
