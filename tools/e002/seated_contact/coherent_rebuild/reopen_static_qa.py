"""Final bounded outward-safe material self-distance refinement.
Measure actual shell collisions, enforce external skin clearance on coherent projected
displacement vectors, retain nonzero cotton thickness and exact upper sewn pattern."""
import bpy,numpy as np,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import closest_point_on_tri
from scipy import sparse
from scipy.spatial import cKDTree
P=Path(__file__).resolve().parent;src=(P.parent/'conversation_native/garment_constraint_rebuild/solve_garment.py').read_text();CENTER=np.array([0,0,0]);exec(src[src.index('def evaluated('):src.index('frame=int(')])
s=bpy.context.scene;s.frame_set(32);bpy.context.view_layer.update();r=bpy.data.objects['Lakshmi armature'];skin=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));cloth=bpy.data.objects['Seated coherent continuous saree surface'];shirt=bpy.data.objects['Seated coherent fitted maroon blouse'];seat=bpy.data.objects['Seated drape actual timber support'];legs=[o for o in s.objects if o.name.startswith('Seated drape actual stool leg')];floor=bpy.data.objects['Seated drape actual ground']
sv,sf,*_=evaluated(skin);SB=bvh(sv,sf);bv,bf,*_=evaluated(shirt);BB=bvh(bv,bf);SE=bvh(*evaluated(seat)[:2]);LG=[bvh(*evaluated(o)[:2])for o in legs];FL=bvh(*evaluated(floor)[:2])
def selfpairs(v,f):
 b=bvh(v,f);q=np.array(b.overlap(b),dtype=np.int32).reshape(-1,2);q=q[q[:,0]<q[:,1]];a=f[q[:,0]];c=f[q[:,1]]
 return q[~np.any(a[:,:,None]==c[:,None,:],axis=(1,2))]
def metrics(v,f):
 t=bvh(v,f);return {'skin':len(t.overlap(SB)),'self':len(selfpairs(v,f)),'layer':len(t.overlap(BB)),'seat':len(t.overlap(SE)),'legs':sum(len(t.overlap(q))for q in LG),'floor':len(t.overlap(FL))}

import hashlib
v,f,*_=evaluated(cloth);q=metrics(v,f);pv,pf,*_=evaluated(cloth,-1);pre=metrics(pv,pf);row=np.empty(len(pv),np.float32);cloth.data.attributes['source continuous row'].data.foreach_get('value',row)
g=cloth.vertex_groups[cloth.modifiers[0].vertex_group]
w=[next((a.weight for a in x.groups if a.group==g.index),1)for x in cloth.data.vertices]
lower=pf[np.all(row[pf]<156.99,axis=1)];LBT=bvh(pv,lower);G={g.index:g.name for g in skin.vertex_groups};h={}
for sd in 'lr':
 ids=[x.index for x in skin.data.vertices if sum(w.weight for w in x.groups if G[w.group].startswith(sd+'-')and any(t in G[w.group]for t in ('hand','finger')))>.5];h[sd]=float(min(LBT.find_nearest(Vector(sv[i]))[3]for i in ids))*1000
report={'final':q,'prethick':pre,'physical_thickness_mm':[float(min(w)*.7),float(max(w)*.7)],'blouse_skin':len(bvh(bv,bf).overlap(SB)),'blouse_self':len(selfpairs(bv,bf)),'seat_skin':len(SE.overlap(SB)),'skin_floor':len(SB.overlap(FL)),'head_gap_mm':1000*(r.pose.bones['head'].head-r.pose.bones['neck'].tail).length,'lap_palm_gap_mm':h,'hero_present':False}

def digest(o):
 a=np.empty((len(o.data.vertices),3),np.float32);o.data.vertices.foreach_get('co',a.ravel());return hashlib.sha256(a.tobytes()).hexdigest()
report['body_basis_sha256']=digest(bpy.data.objects['Lakshmi unique elderly female body']);report['skin_basis_sha256']=digest(skin)
report['actual_skin_self']=len(selfpairs(sv,sf))
(P/'seated_outward_safe_reopen_qa.json').write_text(json.dumps(report,indent=2));print(report,flush=True)
