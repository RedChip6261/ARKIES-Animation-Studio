"""Seat, answer, pour, knot and warning. Global frames are one-based at 24 fps."""
from bridge import *
ranges=[(1,36),(37,123),(124,164),(165,227),(228,252),(253,318),(319,352),(353,413),(414,436),(437,478),(479,509),(510,564),(565,601),(602,640),(641,681),(682,762),(763,835),(836,927),(928,985),(986,1074),(1075,1147),(1148,1200)]
def dependencies(a):
 if a==1:return ['arrival']
 if a<=252:return ['opening']
 if a<=413:return ['opening','pour']
 if a<=509:return ['pour']
 if a<=564:return ['pour','thread']
 if a<=640:return ['thread']
 return ['response','thread']
KFACE=np.array([-.302,-.138,1.186]);LFACE=np.array([.048,-.345,1.254])
def vessels(src,sf,other,of,approach,movement,cup_move=None):
 # approach and movement run from rest to the final locked pose, or in reverse.
 s,x,b=frozen(src,sf);p=x.copy();t,q,end=frozen(other,of)
 take=False;arm=approach;u=movement;v=u if cup_move is None else cup_move
 # Lean into the reach, then recover as the vessels rise.
 lean=np.array([.121,-.255,-.131] if not take else [.007,-.081,-.040])*arm*(1-u)
 if not take:
  R,h,r=rigid(x[s[JUG]],q[t[JUG]],1-u)
  center=lerp(r,h,u)+np.array([0.,-.060,.182])*math.sin(math.pi*u)
  for k in POT:p[s[k]][:]=(x[s[k]]-h)@R.T+center
  goal=R@(b[7]-h)+center
  goal[2]+=.046*(1-u)
  goal[0]-=.026*(1-u);goal[1]-=.009*(1-u)
  reach(s,p,False,b[7],goal-lean,1,R,[-.22,-.393,.88],[-.074,-.105,.94])
 hc=x[s[CUP]].mean(0);rc=q[t[CUP]].mean(0)
 centre=lerp(rc,hc,v)+np.array([-.029,-.015,.089])*math.sin(math.pi*v)
 for k in [CUP,MILK]:
  if k not in s.ids:continue
  g=p[s[k]]
  if g[:,2].max()<-10:continue
  g[:]=x[s[k]]+centre-hc
 # Lift from the side of the rim. Transfer the support under its base only after leaving the stool.
 off=b[6]-hc
 grip=lerp(np.array([.146,-.090,.019]),off,smooth((v-.036)*2.9))
 goal=centre+grip
 # Stagger the two reaches. Keep the cup hand away from the pitcher and upper rim.
 delay=smooth((u-.16)/.273) if sf==1 else smooth((u-.082)/.13)
 goal=lerp(np.array([.302,-.507,.957]),goal,delay)
 goal[0]+=.037*math.sin(math.pi*delay)
 goal[2]+=.033*math.sin(math.pi*delay)
 B=[.119,-.46,.911] if take else [.17271,-.49587,.91538]
 reach(s,p,True,b[6],goal-lean,1,np.eye(3),[.375,-.424,.873],B)
 shift_torso(s,p,lean)
 blend(s,p,t,q,1-arm)
 # Bring Krishna's hands into the exchange later than Lakshmi's.
 w=smooth(.24*arm+.76*v)
 if K in s.ids:p[s[K]]=lerp(q[t[K]],x[s[K]],w)
 return s,p
def make(f):
 a,z=next(q for q in ranges if q[0]<=f<=q[1]);t=(f-a)/(z-a);u=smooth(t)
 if f<=252:
  s,p,c,b=shot('arrival',f) if f<=36 else shot('opening',f-36)
  seated(s,p,f);c[6]*=1.+.022*t
  return s,p,c
 if f<=413:
  s,p=vessels('pour',1,'opening',216,smooth((f-253)/69),smooth((f-322)/75),smooth((f-355)/58))
  prep(s,p)
  if a==253:c=aim(KFACE+[.026,-.01,-.01-.034*u],[.145-.124*t,-1.29,.162],.827-.085*t)
  if a==319:c=aim([.15-.037*u,-.523,.739+.089*u],[-.93-.183*t,-.975,.473],.931+.103*u)
  if a==353:c=aim([.027-.121*u,-.434,.844+.19*u],[-.36-.268*u,-1.64,.555-.209*u],1.237+.21*u)
 elif f<=509:
  s,p,b=pose('pour',f-413);prep(s,p)
  if a==437:c=aim([-.126,-.356,.975],[-.45+.113*t,-1.30,.36],.795-.061*u)
  else:c=aim([-.08,-.29,1.015],[-.76-.14*t,-1.95,.46],1.441-.037*u)
 elif f<=564:
  s,p=vessels('pour',96,'thread',25,1-smooth((f-543)/22),1-smooth((f-510)/33),1-smooth((f-510)/24));prep(s,p)
  c=aim([-.088+.188*u,-.346-.072*u,.986-.17*u],[-.49+.301*t,-1.59,.642],1.025+.212*t)
 elif f<=660:
  s,p,b=pose('thread',f-540);prep(s,p)
 else:
  s,x,b=frozen('thread',120);p=x.copy()
  other,q,_=pose('response',f)
  blend(s,p,other,q,smooth((f-661)/106))
  prep(s,p)
 if f>=565:
  if a==565:c=aim([-.08,-.305,.925],[-.52-.06*t,-.66,.35],.575-.076*u)
  elif a==602:c=aim([-.15,-.319,.827],[-.45,.15-.08*t,.40],.288-.042*u)
  elif a==641:c=aim([-.113,-.269,.938],[-.53+.107*t,-.75,.424],.659+.221*u)
  elif a==682:c=aim([-.135,-.238,1.017+.058*u],[-.488+.173*t,-1.833,.417],1.297+.055*u)
  elif a in (763,986):c=aim(KFACE+[.034,0,-.032+.02*u],[.274+.14*t,-1.308,.11+.04*t],(.805 if a==763 else .75)-.089*u)
  elif a in (836,1075):c=aim(LFACE+[.005,0,-.015-.009*u],[-.774+.127*t,-1.134,.106-.04*u],(.755 if a==836 else .644)-.065*u)
  elif a==928:c=aim([-.119,-.21,1.059],[-.279-.135*t,-1.84,.28],1.34-.106*u)
  elif a==1148:
   m=p[s[K]][YARN].mean(0);c=aim(m+[.016,-.017,.042],[-.567-.079*t,-.51,.271],.487-.076*t)
 return s,p,c
