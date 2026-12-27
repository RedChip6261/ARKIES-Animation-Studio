"""Measure actual independent wrist skin surface and fit rigid bangle rings.
All non-bangle source geometry, indices, and vertex colors remain unchanged."""
import numpy as np,json,pathlib,sys,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
role=sys.argv[sys.argv.index('--')+1];R=pathlib.Path(__file__).resolve().parents[1];o=R/'output'/role;D=np.load(o/'geometry.npz');P=D['p'].copy();T=D['tri'];C=D['c'];rec=json.load(open(o/'native.json'));F=rec['polygons'];parts={s[0]:(s[1],s[2])for s in rec['sections']};key=next((k for k in parts if 'bangles' in k),None)
if key is None:print('No bangles',role);raise SystemExit
body=next(k for k in parts if 'integrated CC0' in k)
def fs(a,n):return [[k-a for k in f]for f in F if a<=f[0]<a+n and min(f)>=a and max(f)<a+n]
bo,bn=parts[body];skin=BVHTree.FromPolygons(P[bo:bo+bn].tolist(),fs(bo,bn),all_triangles=False,epsilon=0);a,n=parts[key];f=fs(a,n);assert n==1152,n
before=len(skin.overlap(BVHTree.FromPolygons(P[a:a+n].tolist(),f,all_triangles=False,epsilon=0)));jn=rec['joints'];report=[]
for si,side in enumerate(['l','r']):
 hand=np.array(jn['joint-'+side+'-hand']);el=np.array(jn['joint-'+side+'-elbow']);axis=(el-hand)/np.linalg.norm(el-hand)
 for k in range(2):
  off=a+(si*2+k)*288;q=P[off:off+288].astype(float);center=q.mean(0);d=q-center;ax=d@axis;r=d-ax[:,None]*axis;rr=np.linalg.norm(r,axis=1);rad=[]
  for v in r[::8]:
   v=v/np.linalg.norm(v);hit,_,__,dist=skin.ray_cast(Vector(tuple(center)),Vector(tuple(v)),.09)
   if hit is not None:rad.append(dist)
  delta=P[bo:bo+bn]-center;ad=delta@axis;rp=np.linalg.norm(delta-ad[:,None]*axis,axis=1);near=(abs(ad)<.0045)&(rp<.065);support=max(rad+[float(rp[near].max())if np.any(near)else 0]);old=float(np.median(rr));new=max(old,support+.0042);q=center+ax[:,None]*axis+r*(new/old);P[off:off+288]=q.astype('f');report.append({'side':side,'ring':k,'old_radius_m':old,'measured_skin_radius_m':support,'fitted_radius_m':new})
after=len(skin.overlap(BVHTree.FromPolygons(P[a:a+n].tolist(),f,all_triangles=False,epsilon=0)));assert after<=before,(before,after);np.savez_compressed(o/'geometry.npz',p=P,tri=T,c=C);rec['geometrySHA']=hashlib.sha256(P.tobytes()+T.tobytes()).hexdigest();json.dump(rec,open(o/'native.json','w'),indent=1)
rep={'role':role,'before_skin_pairs':before,'after_skin_pairs':after,'bangles':report,'geometry_sha':rec['geometrySHA']};json.dump(rep,open(o/'bangle_fit_QA.json','w'),indent=2);print(rep,flush=True)
