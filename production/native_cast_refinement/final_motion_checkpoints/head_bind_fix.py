import bpy,numpy as np,sys,pathlib,json,hashlib
from mathutils import Matrix
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'));from contact_helpers import geom,tree
a=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(a[0]);s=bpy.context.scene;arm=next(o for o in s.objects if o.type=='ARMATURE')
headname=next(b.name for b in arm.pose.bones if b.name.lower()=='head');pelvis=next(b.name for b in arm.pose.bones if b.name.lower()=='pelvis');head=arm.pose.bones[headname]
objects=[]
for o in s.objects:
 if o.type!='MESH' or o.hide_render or 'sunforge'not in o.name.lower():continue
 if len(o.vertex_groups)==1 and o.vertex_groups[0].name==pelvis and all(len(v.groups)==1 and abs(v.groups[0].weight-1)<1e-6 for v in o.data.vertices):
  objects.append(o)
assert objects, 'No mismatched overlays found'
# Compare in true head local space so head motion and root translation are removed.
def sample():
 rs={}
 for f in range(1,50):
  s.frame_set(f);bpy.context.view_layer.update();M=(arm.matrix_world@head.matrix).inverted();A=np.array(M)
  rs[f]={o.name:(geom(o)[0]@A[:3,:3].T+A[:3,3])for o in objects}
 return rs
before=sample()
# Source geometry was authored in same armature rest space; only group name bound wrong.
# Preserve exact mesh coordinates, paint attributes and all native facial/blink shape keys.
shapes={o.name:([k.name for k in o.data.shape_keys.key_blocks]if o.data.shape_keys else [])for o in objects}
for o in objects:
 o.vertex_groups[0].name=headname
 o['verified_attachment']='Head bone, corrected from erroneous Pelvis attachment'
after=sample()
# Frames with active blink may have authored shape deformation; compare f1 and same-cycle pose f25
# and rigid hair/brow geometry over all 49.
res={}
for o in objects:
 name=o.name;old=np.array([before[f][name]for f in range(1,50)]);new=np.array([after[f][name]for f in range(1,50)])
 res[name]={'old_head_local_max_mm':float(np.linalg.norm(old-old[0],axis=2).max()*1000),'new_head_local_max_mm':float(np.linalg.norm(new-new[0],axis=2).max()*1000),'old_cycle25_delta_mm':float(np.linalg.norm(old[24]-old[0],axis=1).max()*1000),'new_cycle25_delta_mm':float(np.linalg.norm(new[24]-new[0],axis=1).max()*1000),'shape_keys':shapes[name]}
 print(name,res[name],flush=True)
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
bpy.ops.wm.open_mainfile(filepath=str(dest));s=bpy.context.scene;arm=next(o for o in s.objects if o.type=='ARMATURE');head=arm.pose.bones[headname];assets=[s.objects[n]for n in res];assert all(o.vertex_groups[0].name==headname for o in assets);assert all(([k.name for k in o.data.shape_keys.key_blocks]if o.data.shape_keys else [])==shapes[o.name]for o in assets)
qa=[]
for f in (1,9,17,25,37,49):
 s.frame_set(f);bpy.context.view_layer.update();M=np.array((arm.matrix_world@head.matrix).inverted());c={}
 for o in assets:
  Q=geom(o)[0]@M[:3,:3].T+M[:3,3];c[o.name]=float(np.linalg.norm(Q-after[f][o.name],axis=1).max()*1000)
 qa.append({'frame':f,'reopen_max_mm':max(c.values())});print('REOPEN',qa[-1],flush=True)
dest.with_suffix('.json').write_text(json.dumps({'native_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'objects':res,'reopened':qa},indent=2))
