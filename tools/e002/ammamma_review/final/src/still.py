from render import ready
from form import *
M,seq=ready()
def native(n):return np.fromfile(f'work/eval/{n:04}.bin','f').reshape(-1,3)
cfg=[(299,13,1.309,.638),(308,-22,1.375,.477),(309,6,1.303,.65),(48,-23,1.395,.441),(308,-11,1.30,.674),(304,24,1.318,.666)]
for j,(n,a,z,h) in enumerate(cfg):
 if len(sys.argv)>1 and j!=int(sys.argv[1]):continue
 dst='art/Ammamma_Portrait.png' if len(sys.argv)>1 else f'work/still{j}.jpg'
 hq=dst.endswith('png')
 im=view(M,a,z,h,w=1600 if hq else 320,H=2000 if hq else 400,s=2 if hq else 1,dist=1.55,vert=.016,p=native(n))
 im.save(dst,quality=95)
