"""Kitchen staging, the withheld answer and the seal."""
from arm import *
ranges=[(1,42),(43,128),(129,202),(203,272),(273,316),(317,423),(424,516),(517,577),(578,688),(689,761),(762,861),(862,924),(925,966),(967,1028),(1029,1100),(1101,1200)]
def dependencies(a):return ['stove']
def make(f):
 s,p,c,b=shot('stove',f);seated(s,p,f)
 t=wave(f,754,817,855,911)
 if t>0:
  arc=math.sin(math.pi*t)
  goal=np.array([-.15+.124*arc,-.20-.04*arc,1.398+.104*arc])+.007*np.sin((f-817)*.086)*np.array([.4,1.,-.15])
  reach(s,p,False,b[7],goal,t,matrix([0,-.038,-.099],[-.125,.02,-.026]),[-.15,-.059,1.122])
 a,z=next(q for q in ranges if q[0]<=f<=q[1]);t=(f-a)/max(1,z-a);u=smooth(t)
 k=np.array([-.313,-.15,1.187]);l=np.array([.048,-.339,1.263])
 # The camera stays on the same side of the set. Reframe the original stove close-up
 # around its lid, and the wrist shot around the evaluated band rather than a fixed mark.
 y=p[s[K]][YARN]
 ctr=y[:256].mean(0)
 y[:]=(y-ctr)*[1.01,1.235,1.155]+ctr+[.003,-.001,.001]
 mid=y.mean(0)
 heat=(1+.22*math.sin(f*.417)+.115*math.sin(f*.803))
 pot=np.array([.105,-.695,.824])
 if a==1:c=aim(pot+[0,0,.023*u],[.413-.088*t,-.613,.432],.638-.098*u)
 elif a==43:c=aim([-.127,-.28,1.043],[-.47+.16*t,-1.91,.575],1.352-.103*u)
 elif a==129:c=aim(k+[.021,-.06,-.098],[.447-.119*t,-1.367,.473],.967-.093*u)
 elif a==203:c=aim(l+[0,0,-.065],[-.725+.14*t,-1.23,.139],.875-.086*u)
 elif a==273:c=aim(pot+[0,0,.009],[.301-.17*t,-.687,.584],.541+.036*t)
 elif a==317:c=aim(k+[.039,0,-.026],[.09+.147*t,-1.26,.146],.771-.101*u)
 elif a==424:c=aim(l+[0,0,-.019],[-.79+.167*t,-1.245,.079],.693+.073*u)
 elif a==517:c=aim([-.14,-.25,1.061],[-.423-.117*t,-1.74,.48],1.266+.113*u)
 elif a in (578,1101):
  c=aim(mid+[.026,-.021,.026],[.116-.131*t,-.47,.56],(.406-.105*u) if a==578 else (.381-.187*u))
 elif a==689:c=aim(k+[.022,0,-.038],[.293-.092*t,-1.28,.184],.776-.081*t)
 elif a==762:c=aim([-.155,-.178,1.183+.042*u],[-.157+.154*t,-1.671,.252],1.202-.125*u)
 elif a==862:c=aim(l+[0,0,.002],[-.697-.103*t,-.929,.131],.498+.058*u)
 elif a==925:c=aim(k+[.007,-.022,.001],[.238+.091*t,-1.23,.127],.719-.033*u)
 elif a==967:c=aim([.524,-.47,.827],[-.38+.107*t,-.847,.14],.677-.103*u)
 else:c=aim(k+[.038,0,-.041],[.109+.175*t,-1.19,.177],.825-.113*u)
 c[8]=heat*.54
 # Secondary lid movement at the two boils. Keep knob and lid together.
 amp=.0015+.0031*wave(f,265,276,310,327)
 for key in ('S3 fitted trembling brass lid','S3 lid turned lifting knob'):
  lid=p[s[key]]
  lid[:,2]+=amp*(.6+.4*math.sin(1.37*f))*(.8+(lid[:,0]-.105)*4)
 for i in range(5):
  e=p[s['S3 ember '+str(i)]]
  e[:,2]+=.002*math.sin(.39*f+1.2*i)
 # Animate the actual thread and light its neighbours. Keep the contraction small.
 if a in (578,1101):
  gain=(.4 if a==578 else 1.)*wave(t,0,.19,.82,1.)
  g=max(math.exp(-((t-.31)/.085)**2),.75*math.exp(-((t-.49)/.048)**2),.68*math.exp(-((t-.73)/.10)**2))
  y[:]=mid+(y-mid)*(1-.019*g*gain)
  c[7]=gain*(.012+.135*g);c[9:12]=mid+np.array([.004,-.022,.012])
 return s,p,c
