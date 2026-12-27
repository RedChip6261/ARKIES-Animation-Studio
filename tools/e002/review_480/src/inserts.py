"""Shot-level changes after the first full decode. Preserve the other frame caches."""
from bridge import *
import first,third
def make(f):
 if 928<=f<=985:
  s,p,c=first.make(f);t=(f-928)/57
  # Match the reach through the donor's seated arms. Hold the question, then let go.
  k=p[s[K]]
  ref=397+143*smooth(t/.61)
  r,n,_=pose('portrait',ref)
  count=wave(t,-.05,.393,.625,1.04)
  donor=n[r[K]]
  k[21861:29703]=lerp(k[21861:29703],donor[21861:29703],count)
  spot=k[YARN].mean(0)
  c=aim(spot+[.039,.007,.015],[.143+.134*t,-.338,.871],.571-.201*wave(t,0,.43,.67,1.2))
  return s,p,c
 s,p,c=third.make(f)
 if 273<=f<=316:
  b=s.poseat(f)[1];u=wave(f,273,290,299,316)
  knob=p[s['S3 lid turned lifting knob']].mean(0)
  height=.033*math.sin(math.pi*u)
  target=knob+[.108,.052,.055+height]
  reach(s,p,True,b[6],target,u,matrix([-.084,.047,.008],[-.101,-.038,-.017]),[.32,-.50,.968],[.216,-.495,.929])
  c=aim([.105,-.695,.872],[.102+.17*(f-273)/43,-.72,.628],.64-.055*u)
 elif f>=1101:
  # Warm contact illumination confined to the band. Cut during the final heartbeat.
  k=p[s[K]][YARN];ctr=k.mean(0);front=unit(c[:3]-ctr)
  depth=(k-ctr)@front;patch=k[depth>=np.quantile(depth,.91)]
  c[9:12]=patch.mean(0)
  off=np.array([-.024,.0,-.011])*smooth((f-1101)/71)
  c[:3]+=off;c[3:6]+=off
  g=math.exp(-((f-1199)/5.1)**2)
  c[7]=1.92*c[7]+.375*g
  k[:]=ctr+(k-ctr)*(1-.016*g)
 return s,p,c
