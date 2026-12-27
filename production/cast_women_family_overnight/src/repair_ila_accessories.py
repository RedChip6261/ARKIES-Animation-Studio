"""Fit actual bangle radial clearance to independent Ila wrist anatomy and
reconstruct the canonical hip scroll case as one lathed native surface."""
import numpy as np,json,pathlib,sys,hashlib,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=pathlib.Path(__file__).resolve().parents[1];o=R/'output/ila';D=np.load(o/'geometry.npz');P=D['p'].copy();T=D['tri'];C=D['c'];rec=json.load(open(o/'native.json'));F=rec['polygons'];parts={s[0]:(s[1],s[2])for s in rec['sections']};p0=P.copy()
def fs(off,n):return [[k-off for k in f]for f in F if off<=f[0]<off+n and min(f)>=off and max(f)<off+n]
def bvh(k):
 a,n=parts[k];return BVHTree.FromPolygons(P[a:a+n].tolist(),fs(a,n),all_triangles=False,epsilon=0)
body=next(k for k in parts if 'integrated CC0' in k);skin=bvh(body);bangle=next(k for k in parts if 'bangles' in k);a,n=parts[bangle]
jn=rec['joints'];report=[]
for si,side in enumerate(['l','r']):
 hand=np.array(jn['joint-'+side+'-hand']);el=np.array(jn['joint-'+side+'-elbow']);axis=(el-hand)/np.linalg.norm(el-hand)
 for k in range(2):
  off=a+(si*2+k)*288;q=P[off:off+288].astype(float);center=q.mean(0);d=q-center;ax=(d@axis);r=d-ax[:,None]*axis;rr=np.linalg.norm(r,axis=1)
  rad=[]
  for v in r[::8]:
   v=v/np.linalg.norm(v);hit,_,__,dist=skin.ray_cast(Vector(tuple(center)),Vector(tuple(v)),.09)
   if hit is not None:rad.append(dist)
  p=P[parts[body][0]:parts[body][0]+parts[body][1]];delta=p-center;ad=delta@axis;rp=np.linalg.norm(delta-ad[:,None]*axis,axis=1);near=(abs(ad)<.0045)&(rp<.065)
  support=max(rad+[float(rp[near].max())if np.any(near)else 0]);old=float(np.median(rr));new=max(old,support+.0042);scale=new/old;q=center+ax[:,None]*axis+r*scale;P[off:off+288]=q.astype('f');report.append({'side':side,'ring':k,'old_radius_m':old,'measured_skin_radius_m':support,'fitted_radius_m':new})
# Replace the cylinder + intersecting decorative hoops with a single lathed
# profile (bands integral to the surface), preserving orientation and scale.
case=next(k for k in parts if 'scroll case' in k);co,cn=parts[case];old=P[co:co+cn];center=old.mean(0);zlo=float(old[:,2].min());zhi=float(old[:,2].max());rad=.020;K=32
coll={k:bvh(k)for k in parts if ('Wardrobe' in k or 'integrated CC0' in k) and k!=case}
# Choose a physically clear side-hip anchor using actual full garment contact
# tests. It must remain close to the waist belt, not floating near the hand.
profile=np.array([[0,.005],[.008,.014],[.032,.019],[.068,.0204],[.105,.0186],[.84,.0186],[.88,.0204],[.925,.019],[.97,.014],[1,.005]])
u=np.linspace(0,1,36);rr=np.interp(u,profile[:,0],profile[:,1]);ang=np.arange(K)*2*math.pi/K
f=[]
for i in range(len(u)-1):
 for j in range(K):f.append([i*K+j,i*K+(j+1)%K,(i+1)*K+(j+1)%K,(i+1)*K+j])
f0=len(u)*K;f1=f0+1
for j in range(K):f.append([f0,(j+1)%K,j]);f.append([f1,(len(u)-1)*K+j,(len(u)-1)*K+(j+1)%K])
colors=np.tile(np.array([.32,.23,.15],dtype='f'),(len(u),K,1));bands=(u<.10)|(u>.86);colors[bands]=[.69,.61,.39];colors=np.vstack([colors.reshape(-1,3),[[.40,.30,.18],[.40,.30,.18]]]).astype('f')
best=None
for dx in np.linspace(0,.065,14):
 for dy in np.linspace(-.015,.045,9):
  c=center+[dx,dy,0];q=np.stack(np.broadcast_arrays(c[0]+rr[:,None]*np.cos(ang),c[1]+rr[:,None]*np.sin(ang),zlo+(zhi-zlo)*u[:,None]),axis=-1).reshape(-1,3);q=np.vstack([q,[c[0],c[1],zlo],[c[0],c[1],zhi]])
  tree=BVHTree.FromPolygons(q.tolist(),f,all_triangles=False,epsilon=0);cross={k:len(tree.overlap(t))for k,t in coll.items()};score=sum(cross.values())*1e3+np.hypot(dx,dy)
  if best is None or score<best[0]:best=score,q,cross,c
  if sum(cross.values())==0 and dx==0:break
 _,q,cross,c=best
# rebuild exact packet with unchanged other source sections and polygon topology.
newP=[];newC=[];newF=[];newT=[];newS=[];nvert=0;ntri=0
for s in rec['sections']:
 k,start,n,*_=s
 if k==case:pp=q.astype('f');ppcolors=colors;ff=f;tt=np.array([[face[0],face[j],face[j+1]]for face in ff for j in range(1,len(face)-1)],dtype='i');tri=np.zeros((len(tt),7),'i');tri[:,:3]=tt;tri[:,3]=1
 else:
  pp=P[start:start+n];ppcolors=C[start:start+n];ff=fs(start,n);tri=T[s[3]:s[3]+s[4]].copy();tri[:,:3]-=start
 newS.append([k,nvert,len(pp),ntri,len(tri),s[-1]]);newP.append(pp);newC.append(ppcolors);newF.extend([[v+nvert for v in face]for face in ff]);tri[:,:3]+=nvert;newT.append(tri);nvert+=len(pp);ntri+=len(tri)
P=np.concatenate(newP).astype('f');C=np.concatenate(newC).astype('f');T=np.concatenate(newT).astype('i');np.savez_compressed(o/'geometry.npz',p=P,tri=T,c=C);rec['sections']=newS;rec['polygons']=newF;rec['counts']={'vertices':len(P),'triangles':len(T),'nativePolygons':len(newF),'quads':sum(len(f)==4 for f in newF)};rec['geometrySHA']=hashlib.sha256(P.tobytes()+T.tobytes()).hexdigest();json.dump(rec,open(o/'native.json','w'),indent=1)
result={'role':'ila','bangles':report,'scroll_case_center_m':c.tolist(),'scroll_case_cross_pairs':cross,'note':'Integrated scroll-case bands and single lathed native mesh, case chosen as nearest clear hip position; final garment attachment and dynamics remain unapproved','geometry_sha':rec['geometrySHA']};json.dump(result,open(o/'accessory_repair_QA.json','w'),indent=2);print(result,flush=True)
