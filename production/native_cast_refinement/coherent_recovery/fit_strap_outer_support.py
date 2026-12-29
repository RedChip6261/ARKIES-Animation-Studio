"""Move the strap over the actual outer-most choli/sari surface, with
small longitudinal smooth correction, preserving case geometry."""
import bpy,numpy as np,sys,pathlib,json
from mathutils import Vector
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from contact_helpers import geom,tree,lapfun
args=sys.argv[sys.argv.index('--')+1:];folder=pathlib.Path(args[0]);out=pathlib.Path(args[1]);out.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene;body=next(o for o in s.objects if 'integrated cc0 body'in o.name.lower());choli=next(o for o in s.objects if 'fitted choli/tunic'in o.name.lower());sari=next(o for o in s.objects if 'connected native woven'in o.name.lower());strap=next(o for o in s.objects if 'hip scroll case strap'in o.name.lower());case=next(o for o in s.objects if 'hip scroll case'in o.name.lower()and 'strap' not in o.name.lower())
rows=[]
for fr in range(1,50):
 s.frame_set(fr);bpy.context.view_layer.update();B,BF,_=geom(body);_,UF,_=geom(choli);_,SF,_=geom(sari);_,AF,AE=geom(strap);_,CF,_=geom(case)
 p=list(folder.rglob(f'*_f{fr:03}.npz'))[0];d=np.load(p);U,S,A,C=[d[k].astype(float)for k in ('choli','sari','strap','case')]
 st,ut,bt,ct=[tree(v,f)for v,f in [(S,SF),(U,UF),(B,BF),(C,CF)]]
 at=tree(A,AF);old=len(at.overlap(ut));lo=A[:,2].min();hi=A[:,2].max();t=(A[:,2]-lo)/max(hi-lo,.001)
 def count(v):
  T=tree(v,AF);return [len(T.overlap(q))for q in (st,ut,bt)]
 def gaps(v,T):
  ds=[T.find_nearest(Vector(x))[3]for x in v];return float(min(x for x in ds if x is not None)*1000)
 def outer(p):
  hits=[]
  for T in (st,ut):
   h,_,_,_=T.ray_cast(Vector((p[0]+.6,p[1],p[2])),Vector((-1,0,0)),1.2)
   if h is not None and h.x>0:hits.append(h.x)
  return max(hits)if hits else None
 A1=A.copy();best=(sum(count(A)),A.copy(),count(A))
 # Keep connected lower strap fixed against rigid case and propagate smooth
 # outer support along actual strap length. Each iteration uses current geometry.
 for it in range(8):
  needed=np.array([max(0,outer(x)+.0012-x[0]) if outer(x) is not None else 0. for x in A1],dtype=float)
  needed*=np.clip(t/ .15,0,1)
  # z-dependent ring shift avoids making the woven strap thin or twisted.
  zcent=np.linspace(lo,hi,16);shift=[]
  for zz in zcent:
   sel=abs(A1[:,2]-zz)<(hi-lo)/12;shift.append(np.max(needed[sel])if np.any(sel)else 0.)
  shift=np.array(shift);shift[0]=0
  for _ in range(2):shift[1:-1]=.75*shift[1:-1]+.125*shift[:-2]+.125*shift[2:]
  A1[:,0]+=np.maximum(needed*.75,np.interp(A1[:,2],zcent,shift))*.9
  c=count(A1)
  # No new cloth/body crossing; allow only reduced intersection count.
  if sum(c)<best[0]:best=(sum(c),A1.copy(),c)
  if sum(c)==0:break
 X=best[1];top=X[t>.85];bottom=X[t<.15]
 topgap=min(gaps(top,st),gaps(top,ut));bottomgap=gaps(bottom,ct)
 row={'frame':fr,'before_strap_choli':old,'after_sari_choli_body_pairs':best[2],'max_move_mm':float(np.linalg.norm(X-A,axis=1).max()*1000),'top_support_mm':topgap,'bottom_case_mm':bottomgap}
 rows.append(row);print(row,flush=True)
 np.savez_compressed(out/p.name,choli=d['choli'],sari=d['sari'],case=d['case'],strap=X.astype('f'))
(out/'strap_support.json').write_text(json.dumps(rows,indent=2))
