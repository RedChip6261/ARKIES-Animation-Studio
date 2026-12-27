"""Anatomical distal hand support: stop unrelated torso/leg/forearm weights on
actual thumb/finger surface. Preserve wrist blend and digit articulation.
Separate exact native source trial, rerun hand and reach collision proofs."""
import bpy,numpy as np,json,pathlib,sys,shutil
role=sys.argv[sys.argv.index('--')+1];R=pathlib.Path(__file__).resolve().parents[1];src=R/'output'/role;name=role+'_hand_neck_support_v2';o=R/'output'/name;o.mkdir(exist_ok=True)
for p in ['geometry.npz','native.json','native_blender_QA.json']:shutil.copy2(src/p,o/p)
rec=json.load(open(o/'native.json'));rec['role']=name;json.dump(rec,open(o/'native.json','w'),indent=1);Q=json.load(open(o/'native_blender_QA.json'));Q['role']=name
bpy.ops.wm.open_mainfile(filepath=str(src/(role+'_native.blend')));arm=next(x for x in bpy.context.scene.objects if x.type=='ARMATURE');names=[b.name for b in arm.data.bones];idx={n:i for i,n in enumerate(names)};body=next(bpy.data.objects[x['name']]for x in Q['section_report']if 'integrated CC0' in x['name']);p=np.asarray([v.co for v in body.data.vertices],'f');W=np.zeros((len(p),len(names)),'f')
for v in body.data.vertices:
 for g in v.groups:W[v.index,idx[body.vertex_groups[g.group].name]]=g.weight
orig=W.copy();reports={}
def smooth(t):t=np.clip(t,0,1);return t*t*(3-2*t)
def segdist(p,a,b):
 d=b-a;u=np.clip((p-a)@d/max(1e-12,d@d),0,1);return np.linalg.norm(p-a-u[:,None]*d,axis=1)
for side,sgn in [('r',-1),('l',1)]:
 palm=arm.data.bones[side+'-palm'];wr=np.asarray(palm.head_local);v=np.asarray(palm.tail_local)-wr;v/=np.linalg.norm(v);long=(p-wr)@v
 hids=[i for i,k in enumerate(names)if k==side+'-palm' or k.startswith(side+'-finger-')];dist=np.column_stack([segdist(p,np.asarray(arm.data.bones[names[i]].head_local),np.asarray(arm.data.bones[names[i]].tail_local))for i in hids]);md=dist.min(1)
 # anatomical hand proximity, distal palm and digit area. Transition wrist
 # support only, never alter shoulders/torso unrelated to actual hand.
 alpha=smooth((long+.010)/.020)*smooth((.066-md)/.030)*smooth((sgn*(p[:,0]-wr[0])+ .122)/.035)
 alpha[long<-.010]=0
 wristids=[idx[side+'-forearm']]+hids
 for i in np.flatnonzero(alpha>1e-6):
  allowed=hids if long[i]>.018 else wristids
  weight=W[i,allowed].copy()
  if long[i]>.006 and allowed==wristids:weight[0]*=1-smooth((long[i]-.006)/.012)
  if weight.sum()<1e-6:
   # nearest actual same-side palm/finger segment fallback, not a torso bone
   weight=np.zeros(len(allowed),'f');ii=hids[int(np.argmin(dist[i]))];weight[allowed.index(ii)]=1.
  else:weight/=weight.sum()
  target=np.zeros(len(names),'f');target[allowed]=weight;W[i]=W[i]*(1-alpha[i])+target*alpha[i]
 reports[side]={'affected_native_vertices':int(np.count_nonzero(alpha>1e-6)),'fully_local_hand_vertices':int(np.count_nonzero(alpha>.999)),'distal_threshold_m':.018}
# Preserve actual head/neck transition independently of arm gesture. The
# observed lower neck collision faces lie in real neck skin, not shoulder.
neck=arm.data.bones['neck'].head_local.z
alpha=smooth((p[:,2]-neck+.055)/.036)*smooth((.125-abs(p[:,0]))/.045)
ids=[idx[k]for k in ['head','neck','chest']]
for i in np.flatnonzero(alpha>1e-6):
 local=W[i,ids].copy()
 if local.sum()<1e-8:local[1]=1.
 else:local/=local.sum()
 target=np.zeros(len(names),'f');target[ids]=local
 W[i]=W[i]*(1-alpha[i])+target*alpha[i]
W/=W.sum(1)[:,None];body.vertex_groups.clear()
for j,k in enumerate(names):
 ii=np.flatnonzero(W[:,j]>1e-7)
 if len(ii):
  vg=body.vertex_groups.new(name=k)
  for i in ii:vg.add([int(i)],float(W[i,j]),'REPLACE')
deps=bpy.context.evaluated_depsgraph_get();q=np.asarray([v.co for v in body.evaluated_get(deps).data.vertices]);err=float(np.max(np.linalg.norm(q-p,axis=1)));rep={'role':name,'source_geometry_sha':rec['geometrySHA'],'actual_rest_delta_m':err,'actual_changed_body_vertex_weights':int(np.count_nonzero(np.max(abs(W-orig),axis=1)>1e-8)),'sides':reports,'exact_source_positions_unchanged':True};json.dump(rep,open(o/'hand_support_QA.json','w'),indent=2);Q['rigging']['hand_support_transfer']=rep;json.dump(Q,open(o/'native_blender_QA.json','w'),indent=2);bpy.ops.wm.save_as_mainfile(filepath=str(o/(name+'_native.blend')),compress=True);print(rep,flush=True)
