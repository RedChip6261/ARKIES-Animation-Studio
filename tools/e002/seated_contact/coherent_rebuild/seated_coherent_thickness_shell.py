"""Real connected cotton shell from smooth posed surface, coherent averaged normals,
bounded nonzero thickness and original decorative material faces. Static gate only."""
import bpy,numpy as np,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy import sparse
from scipy.spatial import cKDTree
P=Path(__file__).resolve().parent;src=(P.parent/'conversation_native/garment_constraint_rebuild/solve_garment.py').read_text();CENTER=np.array([0,0,0]);exec(src[src.index('def evaluated('):src.index('frame=int(')])
s=bpy.context.scene;s.frame_set(32);bpy.context.view_layer.update()
r=bpy.data.objects['Lakshmi armature'];skin=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));body=bpy.data.objects['Lakshmi unique elderly female body'];cloth=bpy.data.objects['Seated coherent continuous saree surface'];shirt=bpy.data.objects['Seated coherent fitted maroon blouse'];seat=bpy.data.objects['Seated drape actual timber support'];legs=[o for o in s.objects if o.name.startswith('Seated drape actual stool leg')];floor=bpy.data.objects['Seated drape actual ground']
sv,sf,*_=evaluated(skin);SB=bvh(sv,sf);bv,bf,*_=evaluated(shirt);BB=bvh(bv,bf);SE=bvh(*evaluated(seat)[:2]);LB=[bvh(*evaluated(o)[:2])for o in legs];FL=bvh(*evaluated(floor)[:2])
def selfpairs(v,f):
 b=bvh(v,f);q=np.array(b.overlap(b),dtype=np.int32).reshape(-1,2);q=q[q[:,0]<q[:,1]];a=f[q[:,0]];c=f[q[:,1]]
 return q[~np.any(a[:,:,None]==c[:,None,:],axis=(1,2))]
def metrics(v,f,other=None):
 b=bvh(v,f);o={'skin':len(b.overlap(SB)),'self':len(selfpairs(v,f)),'seat':len(b.overlap(SE)),'legs':sum(len(b.overlap(q))for q in LB),'floor':len(b.overlap(FL))}
 if other is not None:o['layer']=len(b.overlap(other))
 return o
def setverts(o,v):
 mm=np.array(o.matrix_world,dtype=float);x=(v-mm[:3,3])@np.linalg.inv(mm[:3,:3]).T;o.data.vertices.foreach_set('co',x.astype(np.float32).ravel());o.data.update();bpy.context.view_layer.update()
def mask(v,pts,rad,inner):
 d,_=cKDTree(pts).query(v);t=np.clip((rad-d)/(rad-inner),0,1);return t*t*(3-2*t)
# Fix the one measured mid-surface self pair without hiding or removing cloth.
v,f,n,ed,data=evaluated(cloth,-1,True);A=adjacency(len(v),ed);q0=metrics(v,f,BB);bad=selfpairs(v,f);print('MID_BEFORE',q0,flush=True)
mids=[]
if len(bad):
 pts=v[f[np.unique(bad.ravel())]].reshape(-1,3);w=mask(v,pts,.018,.006)
 for steps in [3,6,12]:
  x=v.copy()
  for j in range(steps):x+=.20*w[:,None]*(A@x-x)
  q=metrics(x,f,BB);mids.append((q,x.copy(),steps));print('MID_LOCAL',steps,q,flush=True)
  if not any(q.values()):break
 if mids:
  best=min(mids,key=lambda z:(z[0]['skin']+z[0]['layer']+z[0]['seat']+z[0]['floor']+z[0]['legs'],z[0]['self']))
  if (best[0]['skin']+best[0]['layer']+best[0]['seat']+best[0]['floor']+best[0]['legs'],best[0]['self'])<=(q0['skin']+q0['layer']+q0['seat']+q0['floor']+q0['legs'],q0['self']):
   setverts(cloth,best[1]);v,f,n,ed,data=evaluated(cloth,-1,True)
pre=metrics(v,f,BB);print('MID_FINAL',pre,flush=True)
# Explicit shell uses coherent averaged outward normals, sewn shared boundary rims.
N=len(v);polys=[tuple(p.vertices)for p in data.polygons];midx=[p.material_index for p in data.polygons];mats=[m for m in data.materials]
# Material-index-specific slightly thicker gold woven border; keep exact material/face assignments.
border=np.zeros(N)
for p in data.polygons:
 if p.material_index!=0:border[list(p.vertices)]=1
for _ in range(2):border=.7*border+.3*(A@border)
edge_faces={}
for i,p in enumerate(polys):
 for a,b in zip(p,p[1:]+p[:1]):
  k=(min(a,b),max(a,b))
  if k not in edge_faces:edge_faces[k]=[a,b,1,midx[i]]
  else:edge_faces[k][2]+=1
rims=[(a,b,mi)for a,b,k,mi in edge_faces.values()if k==1]
faces=polys+[tuple(x+N for x in reversed(p))for p in polys]+[(a,a+N,b+N,b)for a,b,mi in rims]
# Use triangles from actual constructed mesh, preserve quads to render.
def mesh_shell(x,n0,t,name):
 y=np.r_[x+.5*t[:,None]*n0,x-.5*t[:,None]*n0]
 mm=np.array(cloth.matrix_world,dtype=float);loc=(y-mm[:3,3])@np.linalg.inv(mm[:3,:3]).T
 me=bpy.data.meshes.new('Physical coherent cotton shell • actual continuous topology');me.from_pydata(loc.tolist(),[],faces);me.update()
 ob=bpy.data.objects.new(name,me);s.collection.objects.link(ob);ob.matrix_world=cloth.matrix_world.copy()
 for ma in mats:me.materials.append(ma)
 for i,p in enumerate(me.polygons):
  p.material_index=midx[i%len(polys)]if i<2*len(polys)else rims[i-2*len(polys)][2];p.use_smooth=True
 # Preserve existing source row for debug. Original material face assignment and edge border unchanged.
 if data.attributes.get('source continuous row'):
  rr=np.empty(N,np.float32);data.attributes['source continuous row'].data.foreach_get('value',rr);a=me.attributes.new(name='source continuous row',type='FLOAT',domain='POINT');a.data.foreach_set('value',np.r_[rr,rr])
 return ob
def averaged(n,steps):
 x=n.copy()
 for _ in range(steps):x=.5*x+.5*(A@x);x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-8)
 # Keep genuine outward direction relative actual surface, not flip normal.
 q=.40*n+.60*x;q/=np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-8)
 return q
trials=[]
for steps,tmm in [(4,.7),(10,.7),(18,.7),(12,.5),(24,.5),(18,.35)]:
 ns=averaged(n,steps);t=(tmm+.15*border)*.001
 ob=mesh_shell(v,ns,t,'temporary seated coherent shell');fv,ff,*_=evaluated(ob);q=metrics(fv,ff,BB);print('SHELL',steps,tmm,q,flush=True)
 trials.append((q,ns.copy(),t.copy(),steps,tmm));bpy.data.objects.remove(ob,do_unlink=True)
 if not any(q.values()):break
best=min(trials,key=lambda z:(z[0]['skin']+z[0]['layer']+z[0]['seat']+z[0]['floor']+z[0]['legs'],z[0]['self']))
ns,t=best[1],best[2];ob=mesh_shell(v,ns,t,'Seated actual coherent-normal cotton shell • review')
# Adaptive nonzero clearance only where actual shell itself intersects, retaining real textile thickness.
fv,ff,*_=evaluated(ob);bad=selfpairs(fv,ff);adapt=[]
if len(bad):
 pts=fv[ff[np.unique(bad.ravel())]].reshape(-1,3);d,_=cKDTree(pts).query(v);ww=np.clip((.014-d)/.008,0,1);ww=ww*ww*(3-2*ww)
 for f0 in [.72,.50,.35]:
  # Do not go below 0.25 mm compressed handloom fabric; gold border remains >=0.30 mm.
  tt=np.maximum(t*(1-(1-f0)*ww),(.00025+.00005*border))
  temp=mesh_shell(v,ns,tt,'temporary adaptive actual shell');x,xf,*_=evaluated(temp);q=metrics(x,xf,BB);print('SHELL_ADAPT',f0,q,flush=True);adapt.append((q,tt.copy(),f0));bpy.data.objects.remove(temp,do_unlink=True)
  if not any(q.values()):break
 if adapt:
  a=min(adapt,key=lambda z:(z[0]['skin']+z[0]['layer']+z[0]['seat']+z[0]['floor']+z[0]['legs'],z[0]['self']))
  if (a[0]['skin']+a[0]['layer']+a[0]['seat']+a[0]['floor']+a[0]['legs'],a[0]['self'])<(best[0]['skin']+best[0]['layer']+best[0]['seat']+best[0]['floor']+best[0]['legs'],best[0]['self']):
   bpy.data.objects.remove(ob,do_unlink=True);t=a[1];ob=mesh_shell(v,ns,t,'Seated actual coherent-normal cotton shell • review')
fv,ff,*_=evaluated(ob);final=metrics(fv,ff,BB);bq=metrics(bv,bf)
# Actual skin geometry, head and support remain separate diagnostics.
report={'pre_before':q0,'pre_final':pre,'mid_trials':[dict(q,steps=k)for q,x,k in mids],'shell_trials':[dict(q,normal_iterations=k,thickness_mm=z)for q,n0,t0,k,z in trials],'adaptive_trials':[dict(q,factor=fac)for q,t0,fac in adapt],'final':final,'blouse':bq,'thickness_mm_range':[float(t.min()*1000),float(t.max()*1000)],'head_gap_mm':1000*(r.pose.bones['head'].head-r.pose.bones['neck'].tail).length,'hero_present':False}
cloth.hide_render=True;cloth.hide_viewport=True
(P/'seated_physical_shell_final_qa.json').write_text(json.dumps(report,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(P/'Seated_Coherent_Physical_Shell_REVIEW.blend'))
print('FINAL_SHELL',report,flush=True)
if not any(final.values())and not any(bq.values()):
 F=Vector((-.858,-.514,0)).normalized();L=Vector((0,0,1)).cross(F);U=Vector((0,0,1));pp=r.pose.bones['pelvis'].head.copy()
 s.cycles.samples=6;s.cycles.use_denoising=False;s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100;s.render.use_sequencer=False;s.render.image_settings.file_format='PNG'
 for a,name in [(28,'threequarter'),(86,'side'),(155,'rear')]:
  c=s.camera;c.animation_data_clear();d=F*math.cos(math.radians(a))+L*math.sin(math.radians(a));t=pp.copy();t.z=.63;t+=F*.08;c.location=t+d*2.6+U*.2;c.rotation_quaternion=(t-c.location).to_track_quat('-Z','Y');c.data.lens=40;s.render.filepath=str(P/f'Seated_Physical_Shell_{name}.png');bpy.ops.render.render(write_still=True)
