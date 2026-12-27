"""Replace exposed oval-like ear inserts with root-fitted organic helix,
concha, tragus/lobule surfaces on the exact sculpt. Separate review candidate;
body, garments and other native channels are byte-identical."""
from pathlib import Path
import json,numpy as np,hashlib,sys,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
role=sys.argv[sys.argv.index('--')+1];R=Path(__file__).resolve().parents[1];src=R/'output'/role;o=R/'output'/(role+'_pinna_v2_trial');o.mkdir(exist_ok=True)
g=np.load(src/'geometry.npz');P=g['p'];C=g['c'];T=g['tri'];rec=json.load(open(src/'native.json'));polys=rec['polygons'];body=rec['sections'][0];b0,bn=body[1:3];bp=P[b0:b0+bn];bfs=[[i-b0 for i in f]for f in polys if min(f)>=b0 and max(f)<b0+bn];tree=BVHTree.FromPolygons(bp.tolist(),bfs,all_triangles=False,epsilon=0);skin=np.array(list(bytes.fromhex(rec['design']['skin'])),float)/255.;reports={}
def make_ear(name,a,n):
 old=P[a:a+n];s=1 if ' 1' in name else -1
 yc=float(np.mean(old[:,1]))-.003;zc=float(np.mean(old[:,2]));hz=float(np.ptp(old[:,2]))*.49;wy=float(np.ptp(old[:,1]))*.43
 N=80;M=19;theta=np.arange(N)*2*np.pi/N;c=np.cos(theta);sn=np.sin(theta);verts=[];colors=[];faces=[];sk=[]
 # Profile upper back broad, lower forward lobe, curved helix. The shell's
 # inward face is embedded in the exact native skin; not an oval pasted next to it.
 def coords(r):
  z=zc+hz*r*c; width=(.83+.17*c+.12*np.exp(-((c+.9)/.32)**2))*wy
  y=yc+r*sn*width+.004*r*c
  return y,z
 def support(y,z):
  q,normal,_,dist=tree.ray_cast(Vector((s*.25,float(y),float(z))),Vector((-s,0,0)),.5)
  if q is None:raise RuntimeError((name,float(y),float(z),'no actual skin anchor ray'))
  return s*float(q.x)
 def ring(r,front):
  y,z=coords(r);v=[];co=[];sup=np.array([support(yy,zz)for yy,zz in zip(y,z)])
  # Anterior edge joins inner face; superior/posterior outer rim protrudes
  # naturally. Concha is recessed with gradual antihelix and small tragus.
  root=(sn+1)/2
  mx=np.array([np.max(s*bp[abs(bp[:,2]-zz)<.004,0]) if np.any(abs(bp[:,2]-zz)<.004) else x for zz,x in zip(z,sup)]); lateral=np.maximum(0,mx-sup)
  border=-.0010+root*(.006+.75*lateral)
  front0=.0025+.0064*np.exp(-((r-.80)/.19)**2)*(.65+.35*root)+.0019*np.exp(-((r-.44)/.11)**2)*(.45+.55*c*c)
  front0+=.0013*np.exp(-((r-.32)/.18)**2)*np.exp(-((sn+.83)/.29)**2)
  front0+=.0028*np.exp(-((c+.92)/.30)**2)*np.exp(-((r-.68)/.33)**2)
  front0+=root*(.004+.80*lateral)*np.exp(-((r-.77)/.30)**2)
  w=(r**8);front0=front0*(1-w)+border*w
  back0=-.0022*(1-w)+border*w
  x=s*(sup+(front0 if front else back0))
  q=np.column_stack([x,y,z]);shade=(.09*np.exp(-((r-.30)/.30)**2)+.028*(1-root))if front else .035
  color=np.broadcast_to(skin,(N,3)).copy();color*=1-shade[:,None] if isinstance(shade,np.ndarray) else 1-shade
  color+=np.array([.02,-.009,-.012])*np.exp(-((r-.34)/.40)**2)
  return q,color,sup
 # radial rings excluding center; outward/inward surfaces share outer closed
 # border indices. Native manifold skin shell, not 3 overlapping ear oval pieces.
 ids=[];rs=np.linspace(.065,1,M)
 for r in rs:
  q,co,sup=ring(float(r),True);ids.append(list(range(len(verts),len(verts)+N)));verts.extend(q);colors.extend(co);sk.extend(sup)
 for i in range(M-1):
  for j in range(N):k=(j+1)%N;faces.append([ids[i][j],ids[i][k],ids[i+1][k],ids[i+1][j]])
 edge=ids[-1];back=[]
 for r in rs[:-1]:
  q,co,sup=ring(float(r),False);back.append(list(range(len(verts),len(verts)+N)));verts.extend(q);colors.extend(co);sk.extend(sup)
 back.append(edge)
 for i in range(M-1):
  for j in range(N):k=(j+1)%N;faces.append([back[i][j],back[i+1][j],back[i+1][k],back[i][k]])
 sup=support(yc,zc)
 for front,ii,offset in [(True,ids[0],.0025),(False,back[0],-.0022)]:
  v=len(verts);verts.append([s*(sup+offset),yc,zc]);colors.append(skin*(.90 if front else .97));sk.append(sup)
  for j in range(N):
   f=[v,ii[j],ii[(j+1)%N]]
   faces.append(f[::-1] if front else f)
 if s<0:faces=[f[::-1]for f in faces]
 q=np.asarray(verts,'f');co=np.asarray(colors,'f');et=BVHTree.FromPolygons(q.tolist(),faces,all_triangles=False,epsilon=0);sets=list(map(set,faces));selfn=len([(i,j)for i,j in et.overlap(et)if i<j and not sets[i]&sets[j]])
 delta=s*q[:,0]-np.asarray(sk);inc=len(et.overlap(tree));reports[name]={'old_raw_skin_pairs':len(BVHTree.FromPolygons(old.tolist(),[[i-a for i in f]for f in polys if min(f)>=a and max(f)<a+n],all_triangles=False).overlap(tree)),'new_raw_skin_pairs_intentional_anchor':inc,'self_nonadjacent_pairs':selfn,'geometry_vertices':len(q),'quads':sum(len(f)==4 for f in faces),'skin_anchor_embedded_vertices':int((delta<-.0004).sum()),'max_visible_ear_offset_m':float(delta.max()),'max_embedded_m':float(-delta.min()),'shape_scope':'fitted separate closed ear shell with embedded root; not welded to head'}
 t=np.zeros((sum(len(f)-2 for f in faces),7),'i');t[:,:3]=np.asarray([[f[0],f[i],f[i+1]]for f in faces for i in range(1,len(f)-1)]);t[:,3]=1
 return q,co,t,faces
nP=[];nC=[];nT=[];nF=[];nS=[];nv=nt=0
for sec in rec['sections']:
 k,a,n,t0,tn,*_=sec
 if k.startswith('Face • ear '):p,c,t,f=make_ear(k,a,n)
 else:p=P[a:a+n];c=C[a:a+n];f=[[i-a for i in x]for x in polys if min(x)>=a and max(x)<a+n];t=T[t0:t0+tn].copy();t[:,:3]-=a
 nS.append([k,nv,len(p),nt,len(t),sec[-1]]);nP.append(p);nC.append(c);nF.extend([[i+nv for i in x]for x in f]);t[:,:3]+=nv;nT.append(t);nv+=len(p);nt+=len(t)
Q=np.concatenate(nP).astype('f');CC=np.concatenate(nC).astype('f');TT=np.concatenate(nT).astype('i');oldsha=rec['geometrySHA'];rec['role']=role+'_pinna_v2_trial';rec['sections']=nS;rec['polygons']=nF;rec['counts']={'vertices':len(Q),'triangles':len(TT),'nativePolygons':len(nF),'quads':sum(len(f)==4 for f in nF)};rec['geometrySHA']=hashlib.sha256(Q.tobytes()+TT.tobytes()).hexdigest();np.savez_compressed(o/'geometry.npz',p=Q,tri=TT,c=CC);json.dump(rec,open(o/'native.json','w'),indent=1);rep={'role':rec['role'],'source_sha':oldsha,'geometry_sha':rec['geometrySHA'],'body_wardrobe_other_sections_exact_unchanged':True,'ears':reports};json.dump(rep,open(o/'pinna_reconstruction_QA.json','w'),indent=2);print(rep,flush=True)
