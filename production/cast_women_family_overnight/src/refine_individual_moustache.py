"""Isolated canonical male grooming refinement: replace two flat lip patch
moustache surfaces with short native rooted fibers, retaining exact face and
body geometry and all wardrobe topology. No approval inferred."""
from organic_cast import *
role=sys.argv[1];src=OUT/role;o=OUT/(role+'_groom_trial');o.mkdir(exist_ok=True);rec=json.load(open(src/'native.json'));d=rec['design'];D=np.load(src/'geometry.npz');P=D['p'];C=D['c'];T=D['tri'];F=rec['polygons'];P0,F0,j,morphs=read_body(d);cut=j['joint-neck'][2]+d['height']*.005;bp,bf,bids,ang,ctr=clip_body(P0,F0,cut);face=Face(d,rec['neck_plane'],ctr[1]);face.h=d['height']-rec['neck_plane']
key=next(k for k in rec['sections']if k[0]=='Face • sculpt details mouth and nose');name,start,n,*_=key;oldn=2*8*78;assert n>oldn
# Actual final 2 x (78 columns x 8 rows) old moustache patches from Face.features.
keepend=start+n-oldn;M=NativeMesh();rng=np.random.default_rng(422 if role=='healer' else 510)
M.section('Face • individual rooted moustache fibers')
for side in [-1,1]:
 count=110 if role=='family_b' else 80
 for k in range(count):
  u=rng.uniform(.0,1);t=lin(10);x0=side*(.0022+.023*u);width=.005 if role=='family_b' else .0035
  y0=.252+.014*sin(pi*u)-.016*u+rng.uniform(-.004,.004);x=x0+side*width*t;yy=y0-(.014+.012*u)*t
  q=face.point(x,yy,.0007+.0011*sin(pi*t));base='3e3028'if role=='family_b'else '5d5045';co=grad(base,'b0a396'if role=='healer'else '6c5340',rng.uniform(.07,.50));M.tube(q,(.00030 if role=='family_b' else .00022)*sin(pi*t)**.65+.00005,co,4,5,normal=(0,-1,0))
M.join();newP=[];newC=[];newF=[];newT=[];newS=[];nv=0;nt=0
for sec in rec['sections']:
 k,a,n,t0,tn,*_=sec;end=a+n if k!=name else keepend;pp=P[a:end];co=C[a:end];ff=[[i-a for i in f]for f in F if a<=f[0]<end and min(f)>=a and max(f)<end];tri=T[t0:t0+tn].copy();tri=tri[np.all(tri[:,:3]<end,axis=1)];tri[:,:3]-=a
 newS.append([k,nv,len(pp),nt,len(tri),sec[-1]]);newP.append(pp);newC.append(co);newF.extend([[i+nv for i in f]for f in ff]);tri[:,:3]+=nv;newT.append(tri);nv+=len(pp);nt+=len(tri)
 if k==name:
  newS.append(['Face • individual rooted moustache fibers',nv,len(M.p),nt,len(M.t),'head']);newP.append(M.p);newC.append(M.c);newF.extend([[i+nv for i in f]for f in M.poly]);tri=M.t.copy();tri[:,:3]+=nv;newT.append(tri);nv+=len(M.p);nt+=len(tri)
P=np.concatenate(newP).astype('f');C=np.concatenate(newC).astype('f');T=np.concatenate(newT).astype('i');rec['role']=role+'_groom_trial';rec['sections']=newS;rec['polygons']=newF;rec['counts']={'vertices':len(P),'triangles':len(T),'nativePolygons':len(newF),'quads':sum(len(f)==4 for f in newF)};rec['geometrySHA']=hashlib.sha256(P.tobytes()+T.tobytes()).hexdigest();np.savez_compressed(o/'geometry.npz',p=P,tri=T,c=C);json.dump(rec,open(o/'native.json','w'),indent=1);print(role,'removed flat patch vertices',oldn,'native fiber vertices',len(M.p),'geometry',rec['geometrySHA'],flush=True)
