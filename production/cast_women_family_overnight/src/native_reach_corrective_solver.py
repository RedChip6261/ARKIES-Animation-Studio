"""Native pose-space corrective solver for the exact 48-frame explanatory
reach. Measured local self intersections only, no geometry hiding: smooth
collision neighborhood, inverse skin delta to editable corrective key, verify
the actual evaluated native shape and every selected surface after application.
Scope is this one diagnostic action, not arbitrary full-body dynamics."""
import bpy,numpy as np,json,pathlib,sys,shutil
from mathutils import Vector
from mathutils.bvhtree import BVHTree
role=sys.argv[sys.argv.index('--')+1];R=pathlib.Path(__file__).resolve().parents[1];src=R/'output'/role;name=role+'_reach_pose_corrective_trial';o=R/'output'/name;o.mkdir(exist_ok=True)
for f in ['geometry.npz','native.json','native_blender_QA.json']:shutil.copy2(src/f,o/f)
rec=json.load(open(o/'native.json'));rec['role']=name;json.dump(rec,open(o/'native.json','w'),indent=1)
P=np.load(o/'geometry.npz')['p'];Q=json.load(open(o/'native_blender_QA.json'));orig_frames=np.load(src/'reach_diagnostic_frames.npz')['p'];origqa=json.load(open(src/'reach_diagnostic_QA.json'))
bpy.ops.wm.open_mainfile(filepath=str(src/(role+'_reach_diagnostic.blend')));scene=bpy.context.scene;arm=next(x for x in scene.objects if x.type=='ARMATURE');names=[x.name for x in arm.data.bones];idx={k:i for i,k in enumerate(names)}
parts=[]
for sec,row in zip(rec['sections'],Q['section_report']):
 k,a,n,*_=sec;obj=bpy.data.objects[row['name']];fs=[list(f.vertices)for f in obj.data.polygons];sets=list(map(set,fs));adj=[set()for _ in range(n)]
 for e in obj.data.edges:i,j=e.vertices;adj[i].add(j);adj[j].add(i)
 W=np.zeros((n,len(names)),'f')
 for v in obj.data.vertices:
  for g in v.groups:W[v.index,idx[obj.vertex_groups[g.group].name]]=g.weight
 check='integrated CC0' in k or 'Wardrobe' in k or 'scroll case' in k or k.startswith('Vishakha •')
 parts.append((k,a,n,obj,fs,sets,adj,W,check))
def tree(p,part):return BVHTree.FromPolygons(p.tolist(),part[4],all_triangles=False,epsilon=0)
def selfp(t,part):return [(i,j)for i,j in t.overlap(t)if i<j and not part[5][i]&part[5][j]]
def audit(p,part,other):
 t=tree(p,part);ps=selfp(t,part);cross={k:len(t.overlap(q))for k,q in other.items()};return ps,cross
def repair(p,part,other):
 initial,bc=audit(p,part,other);best=(len(initial)+sum(bc.values()),p.copy(),initial,bc,0.);q=p.copy();ps=initial
 # Smoothing small native neighborhoods, keep only improved actual contacts
 # and never increase any previously clear body/wardrobe cross pair.
 for iteration in range(28):
  if not ps:break
  core={i for a,b in ps for i in part[4][a]+part[4][b]};one=set.union(core,*[part[6][i]for i in core]);two=set.union(one,*[part[6][i]for i in one]);v=q.copy()
  for i in two:
   if not part[6][i]:continue
   alpha=.30 if i in core else .13 if i in one else .042
   v[i]=(1-alpha)*q[i]+alpha*np.mean(q[list(part[6][i])],axis=0)
  qq,cc=audit(v,part,other);disp=float(np.max(np.linalg.norm(v-p,axis=1)));score=len(qq)+sum(cc.values())
  if score<best[0] and disp<=.006 and all(cc[k]<=bc[k]for k in bc):best=(score,v.copy(),qq,cc,disp)
  if disp>.006:break
  q=v;ps=qq
 return best,initial,bc
# Per-frame native inverse LBS correction. Existing action stays unchanged.
records=[];corrective_count=0;per_object={}
for f in range(1,49):
 scene.frame_set(f);bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get();posed={}
 for part in parts:
  k,a,n,obj,*_=part
  if part[-1]:posed[k]=np.asarray([v.co for v in obj.evaluated_get(deps).data.vertices],'f')
 fixes=[]
 for part in parts:
  k,a,n,obj,fs,sets,adj,W,check=part
  if not check:continue
  current=posed[k];other={q[0]:tree(posed[q[0]],q)for q in parts if q[-1] and q[0]!=k};ps,cross=audit(current,part,other)
  if not ps:continue
  result,initial,bc=repair(current,part,other);score,newp,left,after,disp=result
  if score>=len(initial)+sum(bc.values()):continue
  delta=newp-current;ii=np.flatnonzero(np.linalg.norm(delta,axis=1)>1e-8)
  mats=np.array([np.asarray(arm.pose.bones[n].matrix @ arm.data.bones[n].matrix_local.inverted())[:3,:3]for n in names],dtype='f')
  blend=np.einsum('ij,jkl->ikl',W[ii],mats);drest=np.linalg.solve(blend.astype('d'),delta[ii].astype('d')[...,None])[...,0]
  if not np.isfinite(drest).all() or np.max(np.linalg.norm(drest,axis=1))>.009:continue
  if obj.data.shape_keys is None:obj.shape_key_add(name='Basis')
  kb=obj.shape_key_add(name=f'Reach_pose_corrective_{f:02}');rest=np.asarray([v.co for v in obj.data.vertices],'f');rest[ii]+=drest.astype('f');kb.data.foreach_set('co',rest.ravel());kb.slider_min=0.;kb.slider_max=1.
  for fr,val in [(max(1,f-1),0.),(f,1.),(min(48,f+1),0.)]:
   kb.value=val;kb.keyframe_insert(data_path='value',frame=fr,group='Measured reach local collision correction')
  kb.value=0.;corrective_count+=1;per_object.setdefault(k,0);per_object[k]+=1;posed[k]=newp
  fixes.append({'section':k,'initial_self':len(initial),'remaining_self':len(left),'cross_before':bc,'cross_after':after,'max_posed_delta_m':disp,'actual_native_corrected_vertices':len(ii),'max_rest_shape_delta_m':float(np.max(np.linalg.norm(drest,axis=1)))})
 records.append({'frame':f,'corrections':fixes});print(role,'corrective',f,fixes,flush=True)
# Native framewise proof after editable keys, no reliance on analytic solver.
logs=[];frames=[];init={b.name:(b.tail_local-b.head_local).length for b in arm.data.bones};maxbone=0.
for f in range(1,49):
 scene.frame_set(f);bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get();p=P.copy();bvh={};selfs={}
 for part in parts:
  k,a,n,obj,*_=part
  pp=np.asarray([v.co for v in obj.evaluated_get(deps).data.vertices],'f');p[a:a+n]=pp
  if part[-1]:t=tree(pp,part);bvh[k]=t;selfs[k]=len(selfp(t,part))
 cross={};ks=[q[0]for q in parts if q[-1]]
 for i,k in enumerate(ks):
  for j in ks[i+1:]:cross[k+' ↔ '+j]=len(bvh[k].overlap(bvh[j]))
 err=max(abs((b.tail-b.head).length-init[b.name])for b in arm.pose.bones);maxbone=max(maxbone,err);logs.append({'frame':f,'self':selfs,'cross':cross,'max_bone_length_error_m':err,'max_displacement_m':float(np.max(np.linalg.norm(p-P,axis=1))),'max_corrective_change_m':float(np.max(np.linalg.norm(p-orig_frames[f-1],axis=1)))});frames.append(p);print(role,'native verified',f,sum(selfs.values()),sum(cross.values()),flush=True)
verdict='PASS'if all(sum(x['self'].values())==sum(x['cross'].values())==0 for x in logs)and maxbone<1e-5 else 'RED'
scene.frame_set(1);bpy.context.view_layer.update();np.savez_compressed(o/'reach_diagnostic_frames.npz',p=np.asarray(frames,'f'));rep={'role':name,'geometry_sha':rec['geometrySHA'],'frame_count':48,'fps':24,'max_bone_length_error_m':maxbone,'verdict':verdict,'frames':logs,'native_pose_corrective_keys':corrective_count,'corrective_objects':per_object,'correction_detail':records,'scope':'Actual local pose-specific native correctives verified every frame of this exact reach. No generalized collision solver, full animation or user approval.'};json.dump(rep,open(o/'reach_diagnostic_QA.json','w'),indent=2);bpy.ops.wm.save_as_mainfile(filepath=str(o/(name+'_reach_diagnostic.blend')),compress=True);print('VERDICT',verdict,'KEYS',corrective_count,flush=True)
