"""Actual full physical shell self-distance constraints, not a visual mask.
Preserve successful sewn high upper strip. Adjust only measured lower near-contact
regions with connected-graph displacement and nonzero realistic fabric thickness."""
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
def setverts(v):
 mm=np.array(cloth.matrix_world,dtype=float);x=(v-mm[:3,3])@np.linalg.inv(mm[:3,:3]).T;cloth.data.vertices.foreach_set('co',x.astype(np.float32).ravel());cloth.data.update();bpy.context.view_layer.update()
def score(q):return(sum(q[k]for k in ('skin','layer','seat','legs','floor')),q['self'])
v,f,n,ed,data=evaluated(cloth,-1,True);N=len(v);A=adjacency(N,ed);row=np.empty(N,np.float32);cloth.data.attributes['source continuous row'].data.foreach_get('value',row)
m=cloth.modifiers[0];m.thickness=.0007;m.thickness_vertex_group=0
g=cloth.vertex_groups.new(name='Measured nonzero material compression at real self distances');m.vertex_group=g.name
weights=np.ones(N)
def setw(w):
 for i,a in enumerate(w):g.add([i],float(a),'REPLACE')
 bpy.context.view_layer.update()
setw(weights);fv,ff,*_=evaluated(cloth);initial=metrics(fv,ff);print('INITIAL',initial,flush=True)
# Classify shell pair topology using exact base-vertex index mapping (two true thickness layers).
assert len(fv)==2*N
P0=np.array(r.pose.bones['pelvis'].head);bestv=v.copy();bestw=weights.copy();bestq=initial;trials=[]
def shell_state():
 x,xf,*_=evaluated(cloth);q=metrics(x,xf);bad=selfpairs(x,xf);return x,xf,bad,q
def local_mask(v,pts,outer,inner):
 d,_=cKDTree(pts).query(v);u=np.clip((outer-d)/(outer-inner),0,1);return u*u*(3-2*u)
# First adapt only actual close-contact cloth to 0.45mm minimum. No hidden or zero thickness.
bad=selfpairs(fv,ff);ids=np.unique(ff[np.unique(bad.ravel())].ravel()%N);mask=local_mask(v,v[ids],.019,.007)*(row<157)
for ratio in [.83,.70,.64]:
 w=1-(1-ratio)*mask;setw(w);x,xf,bad,q=shell_state();print('MATERIAL_COMPRESS',ratio,q,flush=True);trials.append(dict(q,compression_ratio=ratio))
 if score(q)<score(bestq):bestq=q;bestw=w.copy()
 if not any(q.values()):break
setw(bestw)
# Actual nonadjacent shell collisions define pair constraints. Push outer overlapping lower wrap away from inner.
# Same-neighborhood shell foldovers are relieved by small local coherent curvature relaxation only.
for iteration in range(10):
 setverts(bestv);setw(bestw);fv,ff,bad,q=shell_state()
 if not len(bad):break
 base_ids=ff%N;rowmean=row[base_ids].mean(1)
 direction=np.zeros_like(bestv);counts=np.zeros(N);same=np.zeros(N);affected=np.zeros(N)
 for ai,bi in bad:
  a=base_ids[ai];b=base_ids[bi]
  if abs(rowmean[ai]-rowmean[bi])<3.0 or len(set(a)&set(b)):
   same[np.r_[a,b]]=1
   continue
  outer,inner=(a,b)if rowmean[ai]>rowmean[bi]else(b,a)
  if row[outer].mean()>156 or row[inner].mean()>156:continue
  pc=bestv[outer].mean(0);pi=bestv[inner].mean(0)
  norm=np.cross(bestv[inner[1]]-bestv[inner[0]],bestv[inner[2]]-bestv[inner[0]]);ln=np.linalg.norm(norm)
  if ln<1e-9:continue
  norm/=ln
  if np.dot(norm,pc-pi)<0:norm=-norm
  # Closest actual base-surface vertex/triangle distance for a true material gap.
  inn=[Vector(bestv[x])for x in inner]
  nearest=min(np.linalg.norm(bestv[x]-np.array(closest_point_on_tri(Vector(bestv[x]),*inn)))for x in outer)
  need=np.clip(.0011-nearest,.0005,.0016)
  # Outer should move away from inner; hold all untouched lower fabric and original hand contact.
  direction[outer]+=norm*need;counts[outer]+=1;affected[outer]=1
 direction/=np.maximum(counts[:,None],1)
 msk=affected.copy()
 for j in range(6):msk=np.maximum(msk,.92*(A@msk));direction=.65*direction+.35*(A@direction)
 same_m=same.copy()
 for j in range(5):same_m=np.maximum(same_m,.90*(A@same_m))
 original=bestv.copy();candidates=[]
 for gain,relax in [(1.0,.12),(1.8,.12),(2.5,.05),(.5,.25)]:
  x=original+gain*direction*msk[:,None]
  # Curvature relax only measured lower near-contact same-neighborhood shell; no blanket cloth smooth.
  for j in range(4):x+=relax*same_m[:,None]*(A@x-x)
  # Ensure re-patterned upper untouched (rows>=157), no changes outside local constraints.
  x[row>=157]=original[row>=157]
  setverts(x);fv,ff,bad2,qa=shell_state();print('SELF_DISTANCE',iteration,gain,relax,qa,flush=True);trials.append(dict(qa,iteration=iteration,gain=gain,relax=relax));candidates.append((qa,x.copy()))
  if not any(qa.values()):break
 b=min(candidates,key=lambda z:score(z[0]))
 if score(b[0])<score(bestq):
  bestq,bestv=b
 else:break
 if not any(bestq.values()):break
setverts(bestv);setw(bestw);fv,ff,bad,q=shell_state();pv,pf,*_=evaluated(cloth,-1);pre=metrics(pv,pf)
# Full physical support, actor and true palm rest audit.
lower=pf[np.all(row[pf]<156.99,axis=1)];LBT=bvh(pv,lower);G={g.index:g.name for g in skin.vertex_groups};h={}
for sd in 'lr':
 ids=[x.index for x in skin.data.vertices if sum(w.weight for w in x.groups if G[w.group].startswith(sd+'-')and any(t in G[w.group]for t in ('hand','finger')))>.5]
 h[sd]=float(min(LBT.find_nearest(Vector(sv[i]))[3]for i in ids))*1000
blouse_full=metrics(bv,bf);blouse_full['layer']=0 # self evaluated separately with actual saree-layer measured q
report={'initial':initial,'trials':trials,'final':q,'prethick':pre,'physical_thickness_mm':[float(bestw.min()*.7),float(bestw.max()*.7)],'blouse_skin':len(bvh(bv,bf).overlap(SB)),'blouse_self':len(selfpairs(bv,bf)),'seat_skin':len(SE.overlap(SB)),'skin_floor':len(SB.overlap(FL)),'head_gap_mm':1000*(r.pose.bones['head'].head-r.pose.bones['neck'].tail).length,'lap_palm_gap_mm':h,'hero_present':False}
(P/'seated_repattern_self_distance_qa.json').write_text(json.dumps(report,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(P/'Seated_Repatterned_SelfDistance_Review.blend'));print('FINAL_SELF_DISTANCE',report,flush=True)
strict=not any(q.values())and not any(pre.values())and not report['blouse_skin']and not report['blouse_self']and not report['seat_skin']and not report['skin_floor']and all(x<9 for x in h.values())
if strict:
 F=Vector((-.858,-.514,0)).normalized();L=Vector((0,0,1)).cross(F);U=Vector((0,0,1));pp=r.pose.bones['pelvis'].head.copy();s.cycles.samples=6;s.cycles.use_denoising=False;s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100;s.render.use_sequencer=False;s.render.image_settings.file_format='PNG'
 for a,name in [(28,'threequarter'),(86,'side'),(155,'rear')]:
  c=s.camera;c.animation_data_clear();d=F*math.cos(math.radians(a))+L*math.sin(math.radians(a));t=pp.copy();t.z=.63;t+=F*.08;c.location=t+d*2.6+U*.2;c.rotation_quaternion=(t-c.location).to_track_quat('-Z','Y');c.data.lens=40;s.render.filepath=str(P/f'Seated_Repatterned_{name}.png');bpy.ops.render.render(write_still=True)
