"""Repair a residual pallu-root connector intersection without deleting
topology: test small local, neighbor-tapered displacement candidates."""
import bpy,numpy as np,sys,pathlib,json
from mathutils import Vector
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from contact_helpers import geom,tree,selfpairs,lapfun
a=sys.argv[sys.argv.index('--')+1:];inp=pathlib.Path(a[0]);out=pathlib.Path(a[1]);fr=int(a[2]);s=bpy.context.scene;s.frame_set(fr);bpy.context.view_layer.update()
body=next(o for o in s.objects if 'integrated cc0 body'in o.name.lower())
shirt=next(o for o in s.objects if 'fitted choli/tunic'in o.name.lower());sari=next(o for o in s.objects if 'connected native woven'in o.name.lower())
B,BF,_=geom(body);U,UF,_=geom(shirt);V,F,E=geom(sari);data=np.load(inp);Q=data['sari'].astype(float);U=data['choli'].astype(float)
bt=tree(B,BF);ut=tree(U,UF);sets=[set(f)for f in F];lap=lapfun(E,len(Q))
def counts(q):
 t=tree(q,F)
 return len(t.overlap(bt)),len(t.overlap(ut)),len(selfpairs(t,sets))
pairs=selfpairs(tree(Q,F),sets);assert len(pairs)==1,pairs
i,j=next(iter(pairs));A=np.array(F[i]);B0=np.array(F[j]);assert not set(A)&set(B0)
assert max(np.linalg.norm(Q[A]-Q[A].mean(0),axis=1))<.02
def normal(ids):
 p=Q[ids];n=np.cross(p[1]-p[0],p[2]-p[0]);return n/max(np.linalg.norm(n),1e-10)
best=None;attempts=0
for ids in [A,B0,np.array([i for i in B0 if i>=14688]),np.array([i for i in A if i>=14688])]:
 if not len(ids):continue
 w=np.zeros(len(Q));w[ids]=1
 for _ in range(2):w=np.maximum(w,.35*lap(np.column_stack((w,w,w)))[:,0])
 for n in [normal(A),normal(B0),np.array([0,-1.,0]),np.array([0,0,1.])]:
  for d in [-.003,-.002,-.0015,-.001,-.0005,.0005,.001,.0015,.002,.003]:
   Q1=Q+w[:,None]*n*d;attempts+=1
   if best and abs(d)>best[0]+1e-10:continue
   c=counts(Q1)
   if sum(c)==0:
    rms=float(np.linalg.norm(Q1-Q,axis=1).sum());rank=(abs(d),rms)
    if best is None or rank<best[:2]:best=(abs(d),rms,Q1,c)
assert best is not None,'no clear small seam alteration'
np.savez_compressed(out,sari=best[2].astype('f'),choli=U.astype('f'))
report={'before':counts(Q),'after':counts(best[2]),'frame':fr,'max_move_mm':best[0]*1000,'affected':int(np.sum(np.linalg.norm(best[2]-Q,axis=1)>1e-8)),'original_topology_vertices':len(Q),'attempts':attempts,'faces':list(map(int,(i,j)))}
out.with_suffix('.json').write_text(json.dumps(report,indent=2));print(report,flush=True)
