"""Apply same-topology art study to copies of exact selected native rigs.
Preserve all vertex groups, bone rest matrices, shape deltas and drivers."""
import bpy,numpy as np,json,pathlib,sys,hashlib
args=sys.argv[sys.argv.index('--')+1:];role=args[0];version=args[1]if len(args)>1 else '';R=pathlib.Path(__file__).resolve().parents[1];src=R/'output'/role;o=R/'output'/(role+'_art_style_trial'+version);r=json.load(open(o/'native.json'));g=np.load(o/'geometry.npz');P=g['p'];C=g['c'];old=np.load(src/'geometry.npz')['p'];assert P.shape==old.shape
qa=json.load(open(src/'native_blender_QA.json'));qa['role']=r['role'];checks={}
def skeleton(arm):return hashlib.sha256(np.asarray([list(b.matrix_local)for b in arm.data.bones]).astype('f').tobytes()).hexdigest()
for suffix in ['native','native_expression_rig']:
 bpy.ops.wm.open_mainfile(filepath=str(src/(role+'_'+suffix+'.blend')));arm=next(x for x in bpy.context.scene.objects if x.type=='ARMATURE');sk=skeleton(arm);weightsn=0;resterr=0;shape_delta_err=0;oldweights=hashlib.sha256()
 for sec,row in zip(r['sections'],qa['section_report']):
  k,a,n,*_=sec;ob=bpy.data.objects[row['name']];base=np.asarray([v.co for v in ob.data.vertices],dtype='f');assert np.max(np.linalg.norm(base-old[a:a+n],axis=1))<1e-6,(k,np.max(np.linalg.norm(base-old[a:a+n],axis=1)))
  for v in ob.data.vertices:
   for w in v.groups:oldweights.update(np.asarray([v.index,w.group,w.weight],dtype='d').tobytes());weightsn+=1
  new=P[a:a+n];keys=ob.data.shape_keys;dk={}
  if keys:
   for key in keys.key_blocks:
    q=np.empty(n*3,'f');key.data.foreach_get('co',q);dk[key.name]=q.reshape(-1,3)-base
  ob.data.vertices.foreach_set('co',new.ravel())
  if keys:
   for key in keys.key_blocks:
    key.data.foreach_set('co',(new+dk[key.name]).astype('f').ravel())
    q=np.empty(n*3,'f');key.data.foreach_get('co',q);shape_delta_err=max(shape_delta_err,float(np.max(np.linalg.norm((q.reshape(-1,3)-new)-dk[key.name],axis=1))))
  col=ob.data.color_attributes.get('ARKIES_sRGB')
  if col:
   a0=np.clip(C[a:a+n],0,1);linear=np.where(a0<.04045,a0/12.92,((a0+.055)/1.055)**2.4)
   rgba=np.column_stack([linear,np.ones(n)]).astype('f');col.data.foreach_set('color',rgba.ravel())
  ob.data.update()
 assert sk==skeleton(arm)
 newweights=hashlib.sha256()
 for row in qa['section_report']:
  ob=bpy.data.objects[row['name']]
  for v in ob.data.vertices:
   for w in v.groups:newweights.update(np.asarray([v.index,w.group,w.weight],dtype='d').tobytes())
 assert oldweights.digest()==newweights.digest()
 bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
 for sec,row in zip(r['sections'],qa['section_report']):
  k,a,n,*_=sec;ob=bpy.data.objects[row['name']];pp=np.asarray([v.co for v in ob.evaluated_get(deps).data.vertices],dtype='f');resterr=max(resterr,float(np.max(np.linalg.norm(pp-P[a:a+n],axis=1))))
 assert resterr<1e-6
 checks[suffix]=dict(skeleton_sha256=sk,vertex_group_weight_entries=weightsn,weight_sha256=oldweights.hexdigest(),rest_error_m=resterr,preserved_shape_delta_error_m=shape_delta_err)
 bpy.ops.wm.save_as_mainfile(filepath=str(o/(r['role']+'_'+suffix+'.blend')),compress=True)
qa['art_trial_preserved_exact_native_rig']=checks;json.dump(qa,open(o/'native_blender_QA.json','w'),indent=2);json.dump(checks,open(o/'art_native_preserved_rig_QA.json','w'),indent=2)
# Preserve the exact existing source-indexed facial deltas and independently
# evaluate their linked expression driver values against newly deformed Basis.
D=np.load(src/'expression_targets.npz');np.savez_compressed(o/'expression_targets.npz',**{k:D[k]for k in D.files})
checks={}
for k in D.files:
 arm['facial_'+k]=1.;arm.update_tag();bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get();err=0.
 for sec,row in zip(r['sections'],qa['section_report']):
  _,a,n,*_=sec;ob=bpy.data.objects[row['name']];w=np.asarray([v.co for v in ob.evaluated_get(deps).data.vertices],dtype='f');err=max(err,float(np.max(np.linalg.norm(w-(P[a:a+n]+D[k][a:a+n]),axis=1))))
 checks[k]=err;arm['facial_'+k]=0.;arm.update_tag();bpy.context.view_layer.update()
assert max(checks.values())<1e-6;json.dump(dict(base_geometry_sha=r['geometrySHA'],actual_shape_driver_error_m=checks),open(o/'native_facial_QA.json','w'),indent=2);print(checks,flush=True)
