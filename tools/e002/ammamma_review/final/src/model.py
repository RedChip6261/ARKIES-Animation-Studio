from body import *
from groom import *
def make(s=.60,worry=0,blink=0,jaw=0):
 M=Mesh();body(M);head(M,s,worry,blink,jaw);ears(M);hair(M);return M.join()
if __name__=='__main__':
 M=make();print('tri',M.p.shape,M.t.shape,flush=True)
 for a in [0,29,66,92,148,192]:
  view(M,a,z=1.416,h=.387,w=510,H=580,s=2).save('work/hair%d.jpg'%a,quality=95)
