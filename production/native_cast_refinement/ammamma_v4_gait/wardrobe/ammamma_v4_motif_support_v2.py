"""Carry every native gold motif with deformed actual woven parent surface.
Use frame1 barycentric support and local signed offset, preserving pattern topology."""
import bpy,numpy as np,sys,pathlib,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from contact_helpers import geom,tree
a=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(a[0]);s=bpy.context.scene
get=lambda p:next(o for o in s.objects if o.type=='MESH'and o.name.startswith(p))
rawlower=get('032 •');pallu=get('031 •');motif=get('033 •');lower=next(o for o in s.objects if o.get('coherent_role')=='lower')
def tris(F):return np.array([(f[0],f[i],f[i+1])for f in F for i in range(1,len(f)-1)],dtype=np.int32)
def bases(v,t):
 A,B,C=v[t[:,0]],v[t[:,1]],v[t[:,2]];e=B-A;e/=np.maximum(np.linalg.norm(e,axis=1)[:,None],1e-9);n=np.cross(B-A,C-A);n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-9);g=np.cross(n,e);return np.stack((e,g,n),axis=2)
def get_raw():
 rawlower.hide_viewport=False;bpy.context.view_layer.update();v,f,e=geom(rawlower);rawlower.hide_viewport=True;bpy.context.view_layer.update();return v,f,e
s.frame_set(1);bpy.context.view_layer.update();R,RF,_=get_raw();P,PF,_=geom(pallu);H,HF,HE=geom(motif);tri=[tris(RF),tris(PF)];src=[R,P];T=[BVHTree.FromPolygons(x.tolist(),t.tolist(),all_triangles=True)for x,t in zip(src,tri)]
parents=np.arange(len(H))
def root(i):
 while parents[i]!=i:parents[i]=parents[parents[i]];i=parents[i]
 return i
for i,j in HE:
 i=root(i);j=root(j);parents[i]=j
groups={}
for i in range(len(H)):groups.setdefault(root(i),[]).append(i)
par=np.zeros(len(H),int);indices=np.empty((len(H),3),np.int32);weights=np.empty((len(H),3));offset=np.empty((len(H),3));refdist=[]
for ids in groups.values():
 center=Vector(H[ids].mean(0));near=[t.find_nearest(center)for t in T];k=int(near[1][3]<near[0][3]);par[ids]=k
 for i in ids:
  hit,n,p,dist=T[k].find_nearest(Vector(H[i]));tt=tri[k][p];A,B,C=src[k][tt];u=B-A;v=C-A;w=np.array(hit)-A
  G=np.array([[u@u,u@v],[v@u,v@v]])
  try:wb,wc=np.linalg.solve(G,[w@u,w@v])
  except np.linalg.LinAlgError:wb,wc=0.,0.
  q=np.array([1-wb-wc,wb,wc]);indices[i]=tt;weights[i]=q;basis=bases(src[k],tt[None,:])[0];offset[i]=basis.T@(H[i]-q@src[k][tt]);refdist.append(dist)
# Eliminate inherited floating glyph offset without altering pattern size or
# the sign of its outer surface. Preserve small relative thickness.
offset_before=offset.copy()
for ids in groups.values():
 z=offset[ids,2];med=float(np.median(z))
 if abs(med)>.003:
  offset[ids,2]+=np.sign(med)*.0012-med
print('motif median requested offset before/after',np.percentile(np.abs(offset_before[:,2]),[50,95,100]),np.percentile(np.abs(offset[:,2]),[50,95,100]),flush=True)
print('motif parent map',len(groups),np.bincount(par),np.percentile(refdist,[50,95,100]),flush=True)
rows=[]
for f in map(int,a[1].split(',')):
 s.frame_set(f);bpy.context.view_layer.update();Q,_,_=geom(lower);D=np.load(out.parent/('pallu_full_qa_f%03d.npz'%f))['pallu'].astype(float);W=np.empty_like(H)
 for k,V in enumerate([Q,D]):
  sel=par==k;tt=indices[sel];bb=bases(V,tt)
  W[sel]=(V[tt]*weights[sel,:,None]).sum(1)+np.einsum('nij,nj->ni',bb,offset[sel])
 B,BF,_=geom(get('01 •'));p=tree(W,HF);bodypairs=len(p.overlap(tree(B,BF)))
 old,_,_=geom(motif);row={'frame':f,'body_pairs':bodypairs,'max_shift_mm':float(np.linalg.norm(W-old,axis=1).max()*1000),'support_offset_p95_mm':float(np.percentile(np.linalg.norm(offset,axis=1),95)*1000)}
 print(row,flush=True);rows.append(row);np.savez_compressed(out.parent/(out.stem+f'_f{f:03}.npz'),motif=W.astype('f'))
out.write_text(json.dumps({'frames':rows,'motifs':len(groups),'parent_vertex_counts':np.bincount(par).tolist(),'ref_distance_mm':(np.percentile(refdist,[50,95,100])*1000).tolist(),'scope':'native gold motif support; intentional ornament and base surface contact is not a failure'},indent=2))
