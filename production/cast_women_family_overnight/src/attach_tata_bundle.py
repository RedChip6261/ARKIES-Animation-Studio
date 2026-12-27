"""Canonical elder shoulder cloth bundle as actual one native surface with a
 gathered knot and separate continuous visible tied carrying band; source skin
 and existing wardrobe remain unchanged. Static exact BVH placement proof."""
import numpy as np,json,pathlib,sys,math,hashlib
from mathutils.bvhtree import BVHTree
role=sys.argv[sys.argv.index('--')+1];R=pathlib.Path(__file__).resolve().parents[1];o=R/'output'/role;D=np.load(o/'geometry.npz');P=D['p'].copy();T=D['tri'];C=D['c'];rec=json.load(open(o/'native.json'));F=rec['polygons'];parts={s[0]:(s[1],s[2])for s in rec['sections']};pk=next(k for k in parts if 'continuous shoulder-to-back' in k);off,n=parts[pk];Q=P[off:off+n].reshape(258,73,3)
def fs(a,n):return [[k-a for k in f]for f in F if a<=f[0]<a+n and min(f)>=a and max(f)<a+n]
coll={k:BVHTree.FromPolygons(P[a:a+n].tolist(),fs(a,n),all_triangles=False,epsilon=0)for k,(a,n)in parts.items()if 'integrated CC0' in k or 'Wardrobe' in k}
anchor=Q[171,36].astype(float);center=Q[194,36].astype(float);zlo=center[2]-.155;zhi=center[2]+.075;center[0]+=.026
K=60;u=np.linspace(0,1,62)[:,None];ang=np.arange(K)[None,:]*2*math.pi/K
profile=np.interp(u[:,0],[0,.04,.16,.35,.57,.72,.82,.89,.96,1],[.001,.040,.073,.087,.088,.068,.022,.020,.032,.001])[:,None]
# Lower cloth folds, asymmetrical sack mass, gathered top knot lobes.
rr=profile*(1+.10*np.cos(ang*4+u*3)+.06*np.cos(ang*7-u*7));rr+=.010*np.exp(-((u-.94)/.045)**2)*(np.cos(2*ang)**2)
zz=zlo+(zhi-zlo)*u+.003*np.sin(ang*3)*np.sin(math.pi*u)**2
ff=[]
for i in range(len(u)-1):
 for j in range(K):ff.append([i*K+j,i*K+(j+1)%K,(i+1)*K+(j+1)%K,(i+1)*K+j])
# Lathe uses very small but nonzero top/bottom mouth rings, cap fans at the
# actual end poles. The cloth bag itself remains one closed native island.
for j in range(K):ff.append([len(u)*K,(j+1)%K,j]);ff.append([len(u)*K+1,(len(u)-1)*K+j,(len(u)-1)*K+(j+1)%K])
colors=np.empty((len(u),K,3));base=np.array([.35,.46,.53]);tone=.13*(.5+.5*np.cos(ang*7-u*7))+.15*np.exp(-((u-.85)/.055)**2);colors[:]=base*(1-tone[:,:,None]);colors=np.vstack([colors.reshape(-1,3),[base,base]]).astype('f')
best=None
for dy in np.linspace(.064,.16,20):
 c=center.copy();c[1]+=dy;q=np.stack(np.broadcast_arrays(c[0]+rr*np.sin(ang)+.013*np.sin(math.pi*u),c[1]+rr*.78*np.cos(ang),zz),axis=-1).reshape(-1,3);q=np.vstack([q,[c[0],c[1],zlo],[c[0],c[1],zhi]]);tree=BVHTree.FromPolygons(q.tolist(),ff,all_triangles=False,epsilon=0);cross={k:len(tree.overlap(t))for k,t in coll.items()};score=sum(cross.values())*1000+dy
 if best is None or score<best[0]:best=(score,q,cross,c,tree)
 if sum(cross.values())==0:break
_,bag,bagcross,c,bag_tree=best
# Carrying tie connects actual pallu shoulder to the bag gathered upper neck.
# Sweep candidates outward from the measured cloth surface; test all contacts.
coll['Tata • shoulder bundle']=bag_tree;u2=np.linspace(0,1,58)[:,None];w=np.linspace(-1,1,11)[None,:];f2=[]
for i in range(len(u2)-1):
 for j in range(10):f2.append([i*11+j,i*11+j+1,(i+1)*11+j+1,(i+1)*11+j])
end=np.array([c[0],c[1],zhi-.001]);best=None
for dy in [.001,.003,.005,.008]:
 for lift in [.008,.015,.025,.035]:
  st=anchor+np.array([0,dy,.002]);en=end+np.array([0,0,.003]);ct=(st+en)/2+np.array([0,.012,lift]);path=(1-u2)**2*st+2*(1-u2)*u2*ct+u2*u2*en;q=path[:,None,:]+w[:,:,None]*np.array([.009,0,0]);q=q.reshape(-1,3);tree=BVHTree.FromPolygons(q.tolist(),f2,all_triangles=False,epsilon=0);cross={k:len(tree.overlap(t))for k,t in coll.items()};score=sum(cross.values())*1000+dy+lift
  if best is None or score<best[0]:best=(score,q,cross,st,en)
_,strap,strapcross,st,en=best
new=[]
for name,q,f,col,mode in [('Wardrobe • Tata tied shoulder cloth bundle',bag,ff,colors,1),('Wardrobe • Tata bundle carrying tie',strap,f2,np.broadcast_to(np.array([.29,.40,.47],dtype='f'),strap.shape).copy(),1)]:
 start=len(P);tri=np.array([[face[0],face[k],face[k+1]]for face in f for k in range(1,len(face)-1)],dtype='i');tr=np.zeros((len(tri),7),'i');tr[:,:3]=tri+start;tr[:,3]=mode;rec['sections'].append([name,start,len(q),len(T),len(tr),'torso']);F.extend([[v+start for v in face]for face in f]);P=np.vstack([P,q]).astype('f');C=np.vstack([C,col]).astype('f');T=np.vstack([T,tr]);
rec['counts']={'vertices':len(P),'triangles':len(T),'nativePolygons':len(F),'quads':sum(len(f)==4 for f in F)};rec['polygons']=F;rec['bounds']=[P.min(0).tolist(),P.max(0).tolist()];rec['geometrySHA']=hashlib.sha256(P.tobytes()+T.tobytes()).hexdigest();np.savez_compressed(o/'geometry.npz',p=P,tri=T,c=C);json.dump(rec,open(o/'native.json','w'),indent=1)
rep={'role':role,'bundle_cross':bagcross,'tie_cross':strapcross,'near_attachment_start_m':float(np.linalg.norm(st-anchor)),'near_attachment_end_m':float(np.linalg.norm(en-end)),'geometry_sha':rec['geometrySHA'],'scope':'Native gathered cloth shoulder bundle and visible tie rest contact; dynamics unapproved.'};json.dump(rep,open(o/'bundle_attachment_QA.json','w'),indent=2);print(rep,flush=True)
