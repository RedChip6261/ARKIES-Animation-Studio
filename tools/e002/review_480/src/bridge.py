"""Blend homologous posed body surfaces. Rigid ceramics follow independent paths.
All coordinates in metres. Preserve the donor's finger weights through contact.
"""
from arm import *
JUG='Pouring pitcher'
POT=[JUG,'Pitcher lip','Pitcher handle']
def pose(n,f):
 s=model(n);ground(s);p=s.array(f);seated(s,p,f);return s,p,s.poseat(f)[1]
@lru_cache(maxsize=9)
def frozen(n,f):return pose(n,f)
def blend(dst,x,src,y,u,include=None):
 if u<=0:return
 for k in (include or src.ids):
  if k not in dst.ids or k not in src.ids:continue
  if include is None and k not in src.live and k not in dst.live:continue
  if k in POT+[MILK,CUP,'Actual buttermilk from pitcher spout']:continue
  a=x[dst[k]];b=y[src[k]]
  if a.shape==b.shape and np.max(b[:,2])>-50 and np.max(a[:,2])>-50:a+=u*(b-a)
def shift_torso(s,p,offset):
 for k,r in s.ids.items():
  if k==K or k not in s.live:continue
  if not(k.startswith('Lakshmi') or 'bangle' in k or k in (L,BLOUSE,SARI) or 'silver' in k or 'bun' in k or 'iris' in k or 'pupil' in k or 'eye' in k or 'stud' in k or 'Earring' in k or 'fold' in k or 'ear' in k or 'chin' in k or 'bindi' in k or 'grey' in k or 'lip' in k or 'crease' in k or 'nose' in k or 'scalp' in k):continue
  v=p[r]
  if k in [L,BLOUSE,SARI]:
   w=np.clip((v[:,2]-.60)/.445,0,1);w=w*w*(3-2*w)
   if k!=SARI:w=np.maximum(w,wt[k].sum(1).clip(0,1))
   v+=w[:,None]*offset
  else:v+=offset
def rigid(held,rest,u):
 h=held.mean(0);r=rest.mean(0);a,_,b=np.linalg.svd((held-h).T@(rest-r))
 rr=Rotation.from_matrix((a@b).T)
 return Rotation.from_rotvec(u*rr.as_rotvec()).as_matrix(),h,r
def lift(src,sf,other,of,approach,movement,cup_move=None):
 # approach and movement run from rest to the final locked pose, or in reverse.
 s,x,b=frozen(src,sf);p=x.copy();t,q,end=frozen(other,of)
 take=src=='cup';arm=approach;u=movement;v=u if cup_move is None else cup_move
 # Lean into the reach, then recover as the vessels rise.
 lean=np.array([.121,-.255,-.131] if not take else [.007,-.081,-.040])*arm*(1-u)
 if not take:
  R,h,r=rigid(x[s[JUG]],q[t[JUG]],1-u)
  center=lerp(r,h,u)+np.array([0.,-.060,.182])*math.sin(math.pi*u)
  for k in POT:p[s[k]][:]=(x[s[k]]-h)@R.T+center
  goal=R@(b[7]-h)+center
  goal[2]+=.034*(1-u)
  reach(s,p,False,b[7],goal-lean,1,R,[-.10,-.31,.90],[-.074,-.105,.94])
 hc=x[s[CUP]].mean(0);rc=q[t[CUP]].mean(0)
 centre=lerp(rc,hc,v)+np.array([-.029,-.015,.054])*math.sin(math.pi*v)
 for k in [CUP,MILK]:
  if k not in s.ids:continue
  g=p[s[k]]
  if g[:,2].max()<-10:continue
  g[:]=x[s[k]]+centre-hc
 # Lift from the side of the rim. Transfer the support under its base only after leaving the stool.
 off=b[6]-hc
 grip=lerp(np.array([.107,-.040,.016]),off,smooth(v*3.4))
 goal=centre+grip
 B=[.119,-.46,.911] if take else [.17271,-.49587,.91538]
 reach(s,p,True,b[6],goal-lean,1,np.eye(3),[.282,-.411,.885],B)
 shift_torso(s,p,lean)
 blend(s,p,t,q,1-arm)
 # Bring Krishna's hands into the exchange later than Lakshmi's.
 w=smooth(.24*arm+.76*v)
 if K in s.ids:p[s[K]]=lerp(q[t[K]],x[s[K]],w)
 return s,p
def handoff(f):
 if f<1098:
  s,p=lift('cup',18,'portrait',1060,smooth((f-1061)/17),smooth((f-1078)/20))
 elif f<=1169:s,p,_=pose('cup',f-1080)
 else:
  s,p,_=pose('longcup',89+48*(f-1169)/31)
  other,q,_=frozen('cup',89)
  for k in POT:p[s[k]]=q[other[k]]
 return s,prep(s,p)
