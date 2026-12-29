import bpy,numpy as np,sys,pathlib,math,json,hashlib
from mathutils import Vector
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'));from contact_helpers import geom,tree,selfpairs,lapfun
a=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(a[0]);s=bpy.context.scene
cap=next(o for o in s.objects if 'sculpted scalp and layered locks'in o.name.lower());lock=next(o for o in s.objects if 'independently swept fitted scalp locks'in o.name.lower());assert lock.vertex_groups[0].name.lower()=='head'
# All locks and actual base groom already use same rigid Head bone. Work in shared native rest space
# so the correction is rig reusable rather than a walk-only pose cache.
V=np.array([v.co for v in lock.data.vertices]);B=np.array([v.co for v in cap.data.vertices]);F=[tuple(p.vertices)for p in lock.data.polygons];BF=[tuple(p.vertices)for p in cap.data.polygons];E=np.array([e.vertices[:]for e in lock.data.edges]);bt=tree(B,BF);FS=[set(x)for x in F];lap=lapfun(E,len(V))
assert len(V)%225==0
C=(B.min(0)+B.max(0))*.5;C[2]-=(B[:,2].max()-B[:,2].min())*.45;D=V-C;D/=np.maximum(np.linalg.norm(D,axis=1),1e-8)[:,None]
old=tree(V,F);before=len(old.overlap(bt));W=V.copy();r=np.arange(len(V))%225;u=(r//9)/24;w=(r%9)/8
for i,(p,n)in enumerate(zip(V,D)):
 hit,no,ix,dis=bt.ray_cast(Vector(p+n*.018),Vector(-n),.05)
 if hit is None:continue
 # Actual sculpted lock crest, restrained millimetre relief. Taper toward strand tip.
 gap=.00075+.00115*math.sin(math.pi*w[i])**2*(.35+.65*math.sin(math.pi*u[i])**2)
 push=max(0.,np.dot(np.array(hit)-p,n)+gap)
 W[i]+=n*min(push,.006)
# Preserve separate native strand topology; resolve any actual shell crossings in local outward direction.
best=(10**9,None,None)
for it in range(26):
 T=tree(W,F);p=set(T.overlap(bt));selfp=selfpairs(T,FS);score=len(p)
 if score<best[0]:best=(score,W.copy(),len(selfp))
 if not p:break
 mask=np.zeros(len(V))
 for i,j in p:mask[list(F[i])]=1.
 for _ in range(2):mask=np.maximum(mask,.64*lap(np.repeat(mask[:,None],3,axis=1))[:,0])
 W+=D*(mask*.00045)[:,None]
n,W,sp=best
print('REST',before,n,'self',sp,'maxmove',np.linalg.norm(W-V,axis=1).max()*1000,flush=True)
lock.data.vertices.foreach_set('co',W.astype('f').ravel());lock.data.update();lock['rest_supported_groom']=True
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);bpy.ops.wm.open_mainfile(filepath=str(dest));s=bpy.context.scene;cap=next(o for o in s.objects if 'sculpted scalp and layered locks'in o.name.lower());lock=next(o for o in s.objects if 'independently swept fitted scalp locks'in o.name.lower());rows=[]
for f in [1,9,17,25,37,49]:
 s.frame_set(f);bpy.context.view_layer.update();A,AF,_=geom(lock);B,BF,_=geom(cap);T=tree(A,AF);cnt=len(T.overlap(tree(B,BF)));rows.append({'frame':f,'groom_cap_pairs':cnt});print('REOPEN',rows[-1],flush=True)
dest.with_suffix('.json').write_text(json.dumps({'native_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'before_rest':before,'after_rest':n,'overlay_self':sp,'max_move_mm':float(np.linalg.norm(W-V,axis=1).max()*1000),'frames':rows,'scope':'native editable rest geometry and unchanged Head skin binding'},indent=2))
