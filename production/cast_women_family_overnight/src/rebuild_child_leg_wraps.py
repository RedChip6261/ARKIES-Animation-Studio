"""Replace the unapproved child leggings' duplicated waist/arm skin shell
with two actual body-measured native quad leg wraps under the existing short
modest tunic. Exact ray support and cross-audit, no changed body geometry."""
import numpy as np,json,pathlib,sys,hashlib,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
role=sys.argv[sys.argv.index('--')+1];R=pathlib.Path(__file__).resolve().parents[1];src=R/'output'/role;o=R/'output'/(role+'_leg_trial');o.mkdir(exist_ok=True);D=np.load(src/'geometry.npz');P=D['p'];T=D['tri'];C=D['c'];rec=json.load(open(src/'native.json'));F=rec['polygons'];parts={s[0]:(s[1],s[2])for s in rec['sections']};old=next(k for k in parts if 'modest lower leg cotton' in k);bo,bn=next((a,n)for k,(a,n)in parts.items()if 'integrated CC0' in k);body=P[bo:bo+bn]
def fs(a,n):return [[i-a for i in f]for f in F if a<=f[0]<a+n and min(f)>=a and max(f)<a+n]
skin=BVHTree.FromPolygons(body.tolist(),fs(bo,bn),all_triangles=False,epsilon=0);coll={k:BVHTree.FromPolygons(P[a:a+n].tolist(),fs(a,n),all_triangles=False,epsilon=0)for k,(a,n)in parts.items()if k!=old and ('Wardrobe' in k or 'integrated CC0' in k)}
jn=rec['joints'];N=80;M=68;angles=np.arange(N)*2*math.pi/N;d=np.column_stack([np.sin(angles),-np.cos(angles),np.zeros(N)]);hem=float(rec['garment']['hem']);best=None
for extension in [.012,.022,.036]:
 for margin in [.0045,.006,.008,.011]:
  pp=[];colors=[];ff=[]
  for side,sgn in [('l',1),('r',-1)]:
   hip=np.array(jn['joint-'+side+'-upper-leg']);knee=np.array(jn['joint-'+side+'-knee']);ank=np.array(jn['joint-'+side+'-ankle']);z=np.linspace(ank[2]+.023,hem+extension,M);centers=[];rad=[]
   for zz in z:
    cx=np.interp(zz,[ank[2],knee[2],hip[2]],[ank[0],knee[0],hip[0]]);cy=np.interp(zz,[ank[2],knee[2],hip[2]],[ank[1],knee[1],hip[1]])
    q=body[(abs(body[:,2]-zz)<.016)&(sgn*body[:,0]>.004)&(abs(body[:,0]-cx)<.078)]
    if len(q)<6:q=body[(abs(body[:,2]-zz)<.030)&(sgn*body[:,0]>.004)&(abs(body[:,0]-cx)<.086)]
    if len(q)>3:cx=(q[:,0].min()+q[:,0].max())/2;cy=(q[:,1].min()+q[:,1].max())/2
    c=np.array([cx,cy,zz]);centers.append(c);local=[]
    for v in d:
     hit,_,__,dist=skin.ray_cast(Vector(tuple(c)),Vector(tuple(v)),.085)
     if hit is None:
      if len(q)>3:
       rx=max(.005,float(np.max(abs(q[:,0]-cx))));ry=max(.005,float(np.max(abs(q[:,1]-cy))));dist=1/math.sqrt((v[0]/rx)**2+(v[1]/ry)**2)
      else:dist=.025
     local.append(min(.083,float(dist))+margin)
    rad.append(local)
   centers=np.asarray(centers);rad=np.asarray(rad);baseline=rad.copy()
   # Fabric drape smoothly distributes local support while retaining all actual
   # skin-ray clearance; tiny native woven folds rather than rigid cylinders.
   for _ in range(5):
    ppd=np.pad(rad,((1,1),(0,0)),mode='edge');rad=(ppd[1:-1]*4+ppd[:-2]+ppd[2:]+np.roll(rad,1,axis=1)+np.roll(rad,-1,axis=1))/8
   rad=np.maximum(rad,baseline)+.0012*(.5+.5*np.cos(angles[None]*8+np.linspace(0,2,M)[:,None]))**2
   q=centers[:,None,:]+rad[:,:,None]*d[None];of=len(pp);pp.extend(q.reshape(-1,3));t=np.linspace(0,1,M)[:,None];co=np.broadcast_to(np.array([.35,.43,.31]),q.shape)*(1-.10*(.5+.5*np.cos(angles[None,:,None]*8+t[:,:,None]*2)));colors.extend(co.reshape(-1,3))
   for i in range(M-1):
    for j in range(N):ff.append([of+i*N+j,of+i*N+(j+1)%N,of+(i+1)*N+(j+1)%N,of+(i+1)*N+j])
  q=np.asarray(pp);tree=BVHTree.FromPolygons(q.tolist(),ff,all_triangles=False,epsilon=0);ss=list(map(set,ff));selfn=len([(i,j)for i,j in tree.overlap(tree)if i<j and not ss[i]&ss[j]]);cross={k:len(tree.overlap(t))for k,t in coll.items()};score=selfn*1000+sum(cross.values())*1000+margin+extension
  if best is None or score<best[0]:best=(score,q,ff,np.asarray(colors),selfn,cross,extension,margin)
  if not selfn and sum(cross.values())==0:break
 if best[4]==0 and sum(best[5].values())==0:break
_,q,ff,co,selfn,cross,extension,margin=best;nP=[];nC=[];nT=[];nF=[];nS=[];nv=0;nt=0
for sec in rec['sections']:
 k,a,n,t0,tn,*_=sec
 if k==old:
  p=q.astype('f');c=co.astype('f');f=ff;t=np.zeros((sum(len(x)-2 for x in f),7),'i');t[:,:3]=np.array([[x[0],x[j],x[j+1]]for x in f for j in range(1,len(x)-1)]);t[:,3]=1
 else:p=P[a:a+n];c=C[a:a+n];f=fs(a,n);t=T[t0:t0+tn].copy();t[:,:3]-=a
 nS.append([k,nv,len(p),nt,len(t),sec[-1]]);nP.append(p);nC.append(c);nF.extend([[i+nv for i in x]for x in f]);t[:,:3]+=nv;nT.append(t);nv+=len(p);nt+=len(t)
P=np.concatenate(nP).astype('f');C=np.concatenate(nC).astype('f');T=np.concatenate(nT).astype('i');rec['role']=role+'_leg_trial';rec['sections']=nS;rec['polygons']=nF;rec['counts']={'vertices':len(P),'triangles':len(T),'nativePolygons':len(nF),'quads':sum(len(f)==4 for f in nF)};rec['geometrySHA']=hashlib.sha256(P.tobytes()+T.tobytes()).hexdigest();np.savez_compressed(o/'geometry.npz',p=P,tri=T,c=C);json.dump(rec,open(o/'native.json','w'),indent=1);rep={'role':role+'_leg_trial','actual_leg_wrap_self_pairs':selfn,'cross_pairs':cross,'margin_m':margin,'extension_under_tunic_m':extension,'geometry_sha':rec['geometrySHA'],'actual_other_native_sections_unchanged':True};json.dump(rep,open(o/'child_leg_wrap_QA.json','w'),indent=2);print(rep,flush=True)
