"""Add actual linked native shape keys to an exact previously verified rest rig.
Tests evaluated geometry against the exact source deltas; no dynamic lip-sync claim."""
import bpy,numpy as np,json,pathlib,sys,math
from mathutils import Vector
role=sys.argv[sys.argv.index('--')+1];R=pathlib.Path(__file__).resolve().parents[1];o=R/'output'/role;meta=json.load(open(o/'native.json'));g=np.load(o/'geometry.npz');P=g['p'];D=np.load(o/'expression_targets.npz');rep=json.load(open(o/'expression_QA.json'));assert rep['base_geometry_sha']==meta['geometrySHA']
bpy.ops.wm.open_mainfile(filepath=str(o/(role+'_native.blend')));scene=bpy.context.scene;arm=next(x for x in scene.objects if x.type=='ARMATURE');qa=json.load(open(o/'native_blender_QA.json'));sects=meta['sections'];rows=qa['section_report'];assert len(sects)==len(rows)
objs=[];errors=[];keys=list(D.files);changed={k:0 for k in keys}
for (name,start,n,*other),report in zip(sects,rows):
 obj=bpy.data.objects[report['name']];rest=np.array([v.co for v in obj.data.vertices],dtype='f');err=np.max(np.linalg.norm(rest-P[start:start+n],axis=1));errors.append(float(err));assert err<1e-6,(name,err)
 obj['arkies_offset']=start;obj['arkies_count']=n
 if any(np.max(np.abs(D[k][start:start+n]))>1e-7 for k in keys):
  obj.shape_key_add(name='Basis');objs.append((obj,start,n))
  for k in keys:
   delta=D[k][start:start+n];shape=obj.shape_key_add(name=k);shape.data.foreach_set('co',(rest+delta).astype('f').ravel());shape.slider_min=0;shape.slider_max=1
   prop='facial_'+k
   if prop not in arm:arm[prop]=0.0
   driver=shape.driver_add('value').driver;driver.type='SCRIPTED';v=driver.variables.new();v.name='expression';v.type='SINGLE_PROP';v.targets[0].id=arm;v.targets[0].data_path='["'+prop+'"]';driver.expression='expression'
   changed[k]+=int(np.sum(np.linalg.norm(delta,axis=1)>1e-6))
# Actual native evaluated target check, one shape at a time; all reset to neutral.
checks={}
for k in keys:
 arm['facial_'+k]=1.;arm.update_tag();bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get();maxerr=0;mx=0
 for obj,start,n in objs:
  pp=np.array([v.co for v in obj.evaluated_get(deps).data.vertices],dtype='f');expected=P[start:start+n]+D[k][start:start+n];maxerr=max(maxerr,float(np.linalg.norm(pp-expected,axis=1).max()));mx=max(mx,float(np.linalg.norm(pp-P[start:start+n],axis=1).max()))
 checks[k]={'max_native_delta_error_m':maxerr,'actual_max_movement_m':mx,'changed_source_vertices':changed[k]};arm['facial_'+k]=0.;arm.update_tag();bpy.context.view_layer.update()
scene['native_facial_scope']='Actual linked facial shape targets: smile, concern, resolve, static blink; not viseme/lip-sync or dynamic approval.'
# Keep neutral default and separate source version. Existing rig unchanged.
bpy.ops.wm.save_as_mainfile(filepath=str(o/(role+'_native_expression_rig.blend')),compress=True)
json.dump({'role':role,'base_geometry_sha':meta['geometrySHA'],'rest_max_error_m':max(errors),'native_shape_objects':len(objs),'checks':checks,'scope':'Actual shape key application verified; no dynamic or user visual approval'},open(o/'native_facial_QA.json','w'),indent=2);print(role,checks,flush=True)
