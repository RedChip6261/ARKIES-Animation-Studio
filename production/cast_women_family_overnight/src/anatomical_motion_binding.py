"""General native garment / distal body motion binding trial. Actual source
body, shape and bones unchanged; classify trunk/legs vs arms by real joint
axis, preserve hand/wrist articulation, surface-transfer garment weights."""
import bpy,numpy as np,json,pathlib,sys,shutil
from mathutils import Vector
from mathutils.bvhtree import BVHTree
role=sys.argv[sys.argv.index('--')+1];R=pathlib.Path(__file__).resolve().parents[1];src=R/'output'/role;name=role+'_anatomical_motion_trial';o=R/'output'/name;o.mkdir(exist_ok=True)
for n in ['geometry.npz','native.json','native_blender_QA.json']:shutil.copy2(src/n,o/n)
r=json.load(open(o/'native.json'));r['role']=name;json.dump(r,open(o/'native.json','w'),indent=1);qa=json.load(open(o/'native_blender_QA.json'));qa['role']=name
bpy.ops.wm.open_mainfile(filepath=str(src/(role+'_native.blend')));arm=next(x for x in bpy.context.scene.objects if x.type=='ARMATURE');names=[b.name for b in arm.data.bones];lookup={k:i for i,k in enumerate(names)}
parts=[(s[0],bpy.data.objects[x['name']])for s,x in zip(r['sections'],qa['section_report'])];body=next(x for k,x in parts if 'integrated CC0' in k);B=np.asarray([v.co for v in body.data.vertices],'f');W=np.zeros((len(B),len(names)),'f')
for v in body.data.vertices:
 for g in v.groups:W[v.index,lookup[body.vertex_groups[g.group].name]]=g.weight
orig=W.copy();H=r['design']['height'];pel=arm.data.bones['pelvis'].head_local.z;sp=arm.data.bones['spine'].head_local.z;ch=arm.data.bones['chest'].head_local.z
def sm(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def segdist(p,a,b):
 d=b-a;u=np.clip((p-a)@d/max(1e-12,d@d),0,1);return np.linalg.norm(p-a-u[:,None]*d,axis=1)
def axial(p):
 z=p[:,2];j=sm((z-pel)/max(sp-pel,.01));k=sm((z-sp)/max(ch-sp,.01));w=np.zeros((len(p),len(names)),'f');w[:,lookup['pelvis']]=1-j;w[:,lookup['spine']]=j*(1-k);w[:,lookup['chest']]=j*k;return w
z=B[:,2];x=B[:,0];ax=axial(B);report={}
for side,sgn in [('r',-1),('l',1)]:
 chain=np.array([arm.data.bones[side+'-'+k].head_local for k in ['upperarm','forearm','palm']]+[arm.data.bones[side+'-palm'].tail_local]);order=np.argsort(chain[:,2]);cx=np.interp(z,chain[order,2],abs(chain[order,0]));sh=chain[0,2];sidefac=np.where(sgn*x>=-.02,1.,.38)
 iarm=[j for j,k in enumerate(names)if k.startswith(side+'-')and any(u in k for u in ['clavicle','upperarm','forearm','palm','finger'])]
 trunk=sm((cx-abs(x)-.017*H)/(.040*H))*sm((sh-.012*H-z)/(.07*H))*sm((z-pel+.05*H)/(.055*H))*sidefac
 removed=W[:,iarm].sum(1)*trunk;W[:,iarm]*=1-trunk[:,None];W+=ax*removed[:,None]
 # lower body remains attached to its own pelvis/thigh/shin, not the arm
 # hanging nearby. Transition fades smoothly around hip height.
 leg=sm((cx-abs(x)-.022*H)/(.040*H))*sm((pel+.045*H-z)/(.07*H))*sidefac
 keep=[lookup['pelvis'],lookup['l-thigh'],lookup['r-thigh'],lookup['l-shin'],lookup['r-shin'],lookup['l-foot'],lookup['r-foot']]
 for i in np.flatnonzero(leg>1e-6):
  amount=float(W[i,iarm].sum()*leg[i]);W[i,iarm]*=1-leg[i]
  local=W[i,keep].copy()
  if local.sum()<1e-8:local[0]=1
  else:local/=local.sum()
  W[i,keep]+=local*amount
 # actual palm/digit region near wrist. Distal support excludes other limbs
 # and forearm rotation bleed while wrist blend remains.
 palm=arm.data.bones[side+'-palm'];wr=np.asarray(palm.head_local);d=np.asarray(palm.tail_local)-wr;d/=np.linalg.norm(d);long=(B-wr)@d
 hids=[i for i,k in enumerate(names)if k==side+'-palm'or k.startswith(side+'-finger-')];dist=np.column_stack([segdist(B,np.asarray(arm.data.bones[names[i]].head_local),np.asarray(arm.data.bones[names[i]].tail_local))for i in hids]);md=dist.min(1);alpha=sm((long+.010)/.020)*sm((.066-md)/.030)*sm((sgn*(B[:,0]-wr[0])+.078)/.035);alpha[long<-.010]=0;wristids=[lookup[side+'-forearm']]+hids
 for i in np.flatnonzero(alpha>1e-6):
  ids=hids if long[i]>.018 else wristids;w=W[i,ids].copy()
  if long[i]>.006 and ids==wristids:w[0]*=1-sm((long[i]-.006)/.012)
  if w.sum()<1e-8:w[ids.index(hids[int(np.argmin(dist[i]))])]=1
  else:w/=w.sum()
  target=np.zeros(len(names),'f');target[ids]=w;W[i]=W[i]*(1-alpha[i])+target*alpha[i]
W/=W.sum(1)[:,None]
def apply(obj,w):
 obj.vertex_groups.clear()
 for j,k in enumerate(names):
  ii=np.flatnonzero(w[:,j]>1e-7)
  if len(ii):
   vg=obj.vertex_groups.new(name=k)
   for i in ii:vg.add([int(i)],float(w[i,j]),'REPLACE')
 sums=w.sum(1);assert np.max(abs(sums-1))<2e-6;return {'groups':len(obj.vertex_groups),'min_sum':float(sums.min()),'max_sum':float(sums.max())}
report[body.name]={'binding':'native anatomical trunk/leg and distal hand source weights','changed_vertices':int(np.count_nonzero(np.max(abs(W-orig),axis=1)>1e-8)),**apply(body,W)}
body.data.calc_loop_triangles();F=np.array([list(t.vertices)for t in body.data.loop_triangles]);bvh=BVHTree.FromPolygons(B.tolist(),F.tolist(),all_triangles=True,epsilon=0)
def bary(p,a,b,c):
 d0=b-a;d1=c-a;d2=p-a;d00=np.dot(d0,d0);d01=np.dot(d0,d1);d11=np.dot(d1,d1);d20=np.dot(d2,d0);d21=np.dot(d2,d1);de=d00*d11-d01*d01
 if abs(de)<1e-15:return np.full(3,1/3)
 v=(d11*d20-d01*d21)/de;w=(d00*d21-d01*d20)/de;q=np.clip([1-v-w,v,w],0,1);return q/q.sum()
for k,obj in parts:
 if 'fitted choli' in k or 'modest lower leg cotton' in k:
  p=np.asarray([v.co for v in obj.data.vertices]);w=np.zeros((len(p),len(names)),'f')
  for i,pp in enumerate(p):
   q,no,fi,dist=bvh.find_nearest(Vector(pp));a,b,c=F[fi];w[i]=bary(np.asarray(q),B[a],B[b],B[c])@W[[a,b,c]]
  w/=w.sum(1)[:,None];report[k]={'binding':'actual body surface triangle support',**apply(obj,w)}
 elif 'continuous shoulder-to-back' in k:
  p=np.asarray([v.co for v in obj.data.vertices]);report[k]={'binding':'axial torso support without arm bleed',**apply(obj,axial(p))}
 elif 'antidote cord' in k:
  w=np.zeros((len(obj.data.vertices),len(names)),'f');w[:,lookup['chest']]=1;report[k]={'binding':'chest attachment matched to rigid pendant',**apply(obj,w)}
deps=bpy.context.evaluated_depsgraph_get();restmax=0.
for _,obj in parts:
 q=np.asarray([v.co for v in obj.evaluated_get(deps).data.vertices]);p=np.asarray([v.co for v in obj.data.vertices]);restmax=max(restmax,float(np.max(np.linalg.norm(q-p,axis=1))))
rep={'role':name,'source_geometry_sha':r['geometrySHA'],'actual_rest_error_m':restmax,'body_and_garment_support':report};json.dump(rep,open(o/'anatomical_motion_binding_QA.json','w'),indent=2);qa['rigging']['anatomical_motion_binding']=rep;json.dump(qa,open(o/'native_blender_QA.json','w'),indent=2);bpy.ops.wm.save_as_mainfile(filepath=str(o/(name+'_native.blend')),compress=True);print(rep,flush=True)
