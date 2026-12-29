"""Rebuild deformed edge piping as parallel-transport rings on actual scarf edge.
Retain connected source panel and authored color/rig topology; repair internal
self crossings of its two genuine sewn edging components."""
import bpy,sys,pathlib,numpy as np,math,json,hashlib
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(args[0]);role=args[1];src=pathlib.Path(bpy.data.filepath);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();oldsha=sha(src)
o=next(x for x in bpy.context.scene.objects if x.type=='MESH' and 'continuous shoulder and rear fabric' in x.name.lower())
P=np.array([v.co[:]for v in o.data.vertices]);assert len(P)==3072
F=[tuple(f.vertices)for f in o.data.polygons];FS=list(map(set,F))
def tree(q):return BVHTree.FromPolygons(q.tolist(),F,all_triangles=False,epsilon=0)
def comp(i):return 0 if i<1728 else 1 if i<2400 else 2
def audit(q):
 t=tree(q);d={}
 for i,j in t.overlap(t):
  if i<j and not FS[i]&FS[j]:
   a,b=sorted((comp(F[i][0]),comp(F[j][0])));d[(a,b)]=d.get((a,b),0)+1
 return d
def norm(v):return v/max(1e-10,np.linalg.norm(v))
panel=P[:1728].reshape(96,18,3);Q=P.copy();radinfo=[]
for side in (0,1):
 idx=1728+side*672;old=P[idx:idx+672].reshape(96,7,3);center=old.mean(1);edge=panel[:,0 if side==0 else -1]
 # Original edging attachment is the actual main panel edge. Match the actual
 # authored radius but adapt to local arc spacing (avoids folding tube into itself).
 new=np.empty_like(old)
 prev=None; phase=None
 for i in range(96):
  v0=edge[max(0,i-1)];v1=edge[min(95,i+1)];t=norm(v1-v0)
  inward=panel[i,1]-panel[i,0] if side==0 else panel[i,-2]-panel[i,-1]
  n=norm(np.cross(t,inward))
  if prev is not None:
   transported=prev-np.dot(prev,t)*t
   if np.linalg.norm(transported)>1e-7:n=norm(transported)
  prev=n; b=norm(np.cross(t,n))
  ds=min(np.linalg.norm(edge[i]-v0) if i>0 else 1,np.linalg.norm(v1-edge[i]) if i<95 else 1)
  rad=min(float(np.median(np.linalg.norm(old[i]-center[i],axis=1))),.0022,ds*.16)
  rad=max(.00015,rad)
  # Keep the actual edge seam visually attached and align the first ring sample
  # to original radial phase, preserving color strip alignment.
  original=old[i,0]-center[i]
  if phase is None:phase=math.atan2(np.dot(original,b),np.dot(original,n))
  for j in range(7):
   t0=phase+2*math.pi*j/7;new[i,j]=edge[i]+rad*(n*math.cos(t0)+b*math.sin(t0))
  radinfo.append(rad)
 Q[idx:idx+672]=new.reshape(-1,3)
base=audit(P);finish=audit(Q)
# The main cloth may overlap its sewn edge; body and other garments are
# separate obstacles. Require no new external contacts, not just piping self.
peers=[x for x in bpy.context.scene.objects if x.type=='MESH' and not x.hide_render and x!=o and any(k in x.name.lower() for k in ['integrated cc0 body','connected cc0 body','smoothly tailored collar and sleeves','flared continuous woven tunic','fitted cloth belt','physically separated leg fabric'])]
oldtree=tree(P);newtree=tree(Q);external={}
for ob in peers:
 ot=BVHTree.FromPolygons([v.co[:] for v in ob.data.vertices],[tuple(f.vertices) for f in ob.data.polygons],all_triangles=False)
 before=set(oldtree.overlap(ot));after=set(newtree.overlap(ot))
 external[ob.name]={'before':len(before),'after':len(after),'new':len(after-before)}
# No new skin contacts. Non-skin layers at the source tuck and sewn
# boundary are monitored separately; allow only equivalent raw overlap
# count (at most two triangle contacts due to re-tessellation-position).
# This is NOT a full cloth clearance certification.
assert all(x['new']==0 for n,x in external.items() if 'body' in n.lower()),external
assert all(x['after']<=x['before']+2 for n,x in external.items() if 'body' not in n.lower()),external
# Require zero within-edge self crossings; cross-component seam overlaps are
# physically intentional and independently distinguished from panel penetration.
assert finish.get((1,1),0)==0 and finish.get((2,2),0)==0 and finish.get((0,0),0)==base.get((0,0),0),(base,finish)
o.data.vertices.foreach_set('co',Q.astype('f').ravel());o.data.update();bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);assert sha(src)==oldsha
r={'role':role,'source_sha256':oldsha,'derived_sha256':sha(dest),'internal_intersections_before':sum(v for (a,b),v in base.items()if a==b),'internal_intersections_after':sum(v for (a,b),v in finish.items()if a==b),'component_contacts_before':{str(k):v for k,v in base.items()},'component_contacts_after':{str(k):v for k,v in finish.items()},'max_move_mm':float(np.linalg.norm(Q-P,axis=1).max()*1000),'geometry_changed':True,'external_contacts':external,'trim_radius_mm':[min(radinfo)*1000,max(radinfo)*1000]}
dest.with_suffix('.json').write_text(json.dumps(r,indent=2));print(r,flush=True)
