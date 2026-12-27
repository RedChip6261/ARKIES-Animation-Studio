from bridge import *
ranges=[(1061,1097),(1098,1135),(1136,1200)]
def dependencies(a):return ['portrait','cup'] if a<1136 else ['cup','longcup']
def make(f):
 s,p=handoff(f)
 if f<1098:
  v=smooth((f-1061)/36)
  c=aim([-.137,-.177,1.184-.045*v],[.024-.11*v,-1.83,.219],1.036+.084*v)
 elif f<1136:
  u=(f-1098)/37;c=aim([-.135,-.302,.853],[-.59+.162*u,-.85,.824],.695+.026*u)
 else:
  u=(f-1136)/64;c=aim([-.13,-.20,1.057],[-.365+.151*u,-1.93,.508],1.245+.092*u)
 return s,p,c
