"""Re-seat authored decoration and clasp after waistband geometry refit.
Preserve original component shape and weights; actual garment surface support.
"""
import bpy,numpy as np,sys,pathlib,hashlib,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(args[0]);role=args[1];src=pathlib.Path(bpy.data.filepath);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();oldsha=sha(src)
objs=[o for o in bpy.context.scene.objects if o.type=='MESH' and not o.hide_render]
p=lambda o:np.array([v.co[:]for v in o.data.vertices],dtype=np.float64)
def tree(o,a):return BVHTree.FromPolygons(a.tolist(),[tuple(f.vertices)for f in o.data.polygons],all_triangles=False,epsilon=0)
def find(k):return next(o for o in objs if k in o.name.lower())
tunic=find('flared continuous woven tunic');belt=find('fitted cloth belt');upper=find('smoothly tailored collar and sleeves')
base=[tunic,belt,upper];B={o.name:tree(o,p(o))for o in base};reports=[]
spec={'child':[('hand-sewn flower decorations',False)],'karthik':[('lion seal clasp',False)],'messenger':[('rolled academy scroll in waist cradle',False),('travel satchel',False)],'traveller':[('tied road cloth bundle',True)]}
def groups(o):
 if role=='child':
  assert len(o.data.vertices)==2880
  return [np.arange(i,i+576)for i in range(0,2880,576)]
 return [np.arange(len(o.data.vertices))]
for n,back in spec[role]:
 o=find(n);P=p(o);Q=P.copy();prior=tree(o,P);before={a:prior.overlap(t)for a,t in B.items()}
 allg=[]
 for ids in groups(o):
  old=P[ids];distance=[];ys=[]
  for x,y,z in old:
   surf=[]
   for t in B.values():
    h,_,_,_=t.ray_cast(Vector((x,1 if back else -1,z)),Vector((0,-1 if back else 1,0)),2.)
    if h is not None:surf.append(h.y)
   if surf:
    yy=max(surf)if back else min(surf)
    distance.append(y-yy if back else yy-y);ys.append(yy)
   else:distance.append(np.nan);ys.append(np.nan)
  distance=np.array(distance);ys=np.array(ys)
  valid=np.isfinite(distance);assert valid.sum()>len(ids)*.55,(role,n)
  # Move the entire unsupported rigid clasp or motif as a coherent group. For
  # flower petals, map the rear plane onto the local garment curvature, so
  # separate decorative petals retain their original relative depth.
  if role=='child':
   rear=old[:,1].max()
   for j in range(len(ids)):
    if valid[j]:Q[ids[j],1]=ys[j]-.0008-(rear-old[j,1])
  else:
   move=float(np.min(distance[valid])-.0014)
   move=np.clip(move,-.018,.065)
   Q[ids,1]+=(-move if back else move)
  allg.append({'before_closest_clearance_mm':float(np.nanmin(distance)*1000),'median_gap_mm':float(np.nanmedian(distance)*1000),'moved_max_mm':float(np.max(np.linalg.norm(Q[ids]-old,axis=1))*1000)})
 # Check actual external surfaces. If a rigid translation would produce a
 # new collision, retreat gradually, preserving every source component.
 accepted=None
 for f0 in (1,.85,.70,.5,.3,.1):
  X=P+(Q-P)*f0;new=tree(o,X);after={a:set(new.overlap(t))for a,t in B.items()}
  if all(not(after[a]-set(before[a])) for a in B):accepted=(X,f0,after);break
 if accepted is None:raise RuntimeError('No safe accessory fit '+n)
 X,f0,after=accepted;assert np.linalg.norm(X-P,axis=1).max()>.0005
 o.data.vertices.foreach_set('co',X.astype('f').ravel());o.data.update()
 reports.append({'accessory':o.name,'groups':allg,'accepted_fraction':f0,'max_actual_move_mm':float(np.linalg.norm(X-P,axis=1).max()*1000),'new_garment_intersections':0,'existing_garment_contacts':{a:len(v)for a,v in after.items()}})
bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);assert sha(src)==oldsha
r={'role':role,'source_sha256':oldsha,'derived_sha256':sha(dest),'accessories':reports,'status':'actual attachment candidate; not artistic approval'}
dest.with_suffix('.json').write_text(json.dumps(r,indent=2));print(r)
