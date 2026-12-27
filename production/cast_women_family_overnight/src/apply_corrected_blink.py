"""Standalone correction for an existing exact ARKIES native expression rig.
blender -b OLD.blend --python apply_corrected_blink.py -- role_geometry.npz role_native.json corrected_blink.npz NEW.blend
Checks source geometry, every object's actual Basis and resulting evaluated native
target; never edits or replaces the original file. No external dependencies."""
import bpy,numpy as np,json,pathlib,sys,hashlib
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];geometry,metadata,targets,out=map(pathlib.Path,args);g=np.load(geometry);P=g['p'];D=np.load(targets)['blink'];rec=json.load(open(metadata));assert hashlib.sha256(P.astype('f').tobytes()+g['tri'].astype('i').tobytes()).hexdigest()==rec['geometrySHA'];assert D.shape==P.shape
scene=bpy.context.scene;arm=next(x for x in scene.objects if x.type=='ARMATURE');assert 'facial_blink' in arm
objs=[];changed=0;restmax=0.
for obj in scene.objects:
 if obj.type!='MESH' or 'arkies_offset'not in obj:continue
 s=int(obj['arkies_offset']);n=int(obj['arkies_count']);delta=D[s:s+n];keys=obj.data.shape_keys
 base=np.asarray([v.co for v in obj.data.vertices],dtype='f');err=float(np.max(np.linalg.norm(base-P[s:s+n],axis=1)));restmax=max(restmax,err);assert err<1e-6,(obj.name,err)
 if keys is None:
  assert float(np.max(abs(delta)))<1e-7;continue
 kb=keys.key_blocks.get('blink');assert kb is not None
 kb.data.foreach_set('co',(base+delta).astype('f').ravel());objs.append((obj,s,n));changed+=int(np.count_nonzero(np.linalg.norm(delta,axis=1)>1e-6))
for p in ['facial_warm_smile','facial_concern','facial_quiet_resolve','facial_blink']:
 if p in arm:arm[p]=0.
arm['facial_blink']=1.;arm.update_tag();bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get();maxerr=0.
for obj,s,n in objs:
 ev=obj.evaluated_get(deps);q=np.asarray([v.co for v in ev.data.vertices],dtype='f');maxerr=max(maxerr,float(np.max(np.linalg.norm(q-(P[s:s+n]+D[s:s+n]),axis=1))))
assert maxerr<1e-6,maxerr
arm['facial_blink']=0.;arm.update_tag();bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True);print(json.dumps({'base_geometry_sha':rec['geometrySHA'],'native_rest_error_m':restmax,'native_linked_blink_target_error_m':maxerr,'changed_source_vertices':changed,'file':str(out)},indent=2))
