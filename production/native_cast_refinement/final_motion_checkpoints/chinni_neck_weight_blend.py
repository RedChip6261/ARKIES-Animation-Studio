import bpy,numpy as np,sys,pathlib,json,math,hashlib
from mathutils import Matrix
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'));from contact_helpers import geom,tree,selfpairs,lapfun
dest=pathlib.Path(sys.argv[-1]);s=bpy.context.scene;arm=next(o for o in s.objects if o.type=='ARMATURE');head=arm.pose.bones['head'];body=next(o for o in s.objects if 'continuous organic' in o.name)
s.frame_set(1);bpy.context.view_layer.update();orig=head.matrix_basis.copy();N=len(body.data.vertices);g=len(body.vertex_groups);W=np.zeros((N,g))
for v in body.data.vertices:
 for w in v.groups:W[v.index,w.group]=w.weight
ee=np.array([tuple(e.vertices)for e in body.data.edges]);i,j=ee.T;ii=np.r_[i,j];jj=np.r_[j,i];deg=np.maximum(np.bincount(ii,minlength=N),1)[:,None]
def lap(p):return np.column_stack([np.bincount(ii,weights=p[jj,k],minlength=N)for k in range(p.shape[1])])/deg
def score():
 res=[];which=set()
 for a in (-25,-15,0,15,25):
  head.matrix_basis=orig@Matrix.Rotation(math.radians(a),4,'Z');bpy.context.view_layer.update();v,f,e=geom(body);pp=selfpairs(tree(v,f),[set(x)for x in f]);res.append(len(pp))
  for i,j in pp:which.update(f[i]+f[j])
 head.matrix_basis=orig;bpy.context.view_layer.update();return res,which
old,active=score()
# Isolate actual neck and clavicle transition from exact native intersecting face pairs. Smooth weights across graph and matching left/right neck area.
co=np.array([v.co[:]for v in body.data.vertices]);region=(co[:,2]>.211)&(co[:,2]<.266)&(np.abs(co[:,0])<.062)
mask=np.zeros(N);mask[list(active)]=1
for _ in range(8):mask=np.maximum(mask,.80*lap(mask[:,None])[:,0])
# Mirror same taper in both sides, preserve all other vertices.
from mathutils.kdtree import KDTree
kd=KDTree(N)
for i,q in enumerate(co):kd.insert(q,i)
kd.balance()
for i in np.flatnonzero(mask>.005):
 p=co[i].copy();p[0]*=-1;_,j,d=kd.find(p)
 if d<.006:mask[j]=max(mask[j],mask[i])
mask*=region;idx=np.flatnonzero(mask>1e-4)
# Use all normalized neighboring influences rather than abrupt top-three truncation.
def apply(Q):
 for i in idx:
  for j in range(g):
   if Q[i,j]>.000001:body.vertex_groups[j].add([int(i)],float(Q[i,j]),'REPLACE')
   else:body.vertex_groups[j].remove([int(i)])
 bpy.context.view_layer.update()
best=(sum(old),W.copy(),old);q=W.copy()
for k in range(18):
 a=.36*mask[:,None];q=(1-a)*q+a*lap(q);q/=np.maximum(q.sum(1,keepdims=True),1e-8);apply(q);c,_=score();print(k,c,flush=True)
 if sum(c)<best[0]:best=(sum(c),q.copy(),c)
 if sum(c)==0:break
apply(best[1]);c,_=score();assert sum(c)==0,c
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);dest.with_suffix('.json').write_text(json.dumps({'native_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'before':old,'after':c,'affected_weights_vertices':len(idx),'max_weight_delta':float(np.abs(best[1]-W).max())},indent=2))
