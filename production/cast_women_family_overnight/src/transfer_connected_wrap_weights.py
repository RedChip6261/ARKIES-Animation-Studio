"""Transfer the actual reach-validated native arm/torso and body-support
weights into the selected one-island wrap. Reuse original skirt and pallu
weights by exact topology ranges, preserving all unchanged native channels."""
import bpy,numpy as np,json,pathlib,sys
R=pathlib.Path(__file__).resolve().parents[1];old=R/'output/ila_reach_torso_weight_v2';new=R/'output/ila'
r0=json.load(open(old/'native.json'));q0=json.load(open(old/'native_blender_QA.json'));r1=json.load(open(new/'native.json'));q1=json.load(open(new/'native_blender_QA.json'))
bpy.ops.wm.open_mainfile(filepath=str(old/'ila_reach_torso_weight_v2_native.blend'));arm=next(x for x in bpy.context.scene.objects if x.type=='ARMATURE');names=[x.name for x in arm.data.bones];idx={k:i for i,k in enumerate(names)};saved={};oldp={}
for sec,row in zip(r0['sections'],q0['section_report']):
 obj=bpy.data.objects[row['name']];w=np.zeros((len(obj.data.vertices),len(names)),'f')
 for v in obj.data.vertices:
  for g in v.groups:w[v.index,idx[obj.vertex_groups[g.group].name]]=g.weight
 saved[sec[0]]=w;oldp[sec[0]]=np.array([v.co for v in obj.data.vertices],'f')
bpy.ops.wm.open_mainfile(filepath=str(new/'ila_native.blend'));arm=next(x for x in bpy.context.scene.objects if x.type=='ARMATURE');assert [x.name for x in arm.data.bones]==names
report={}
for sec,row in zip(r1['sections'],q1['section_report']):
 key=sec[0];obj=bpy.data.objects[row['name']];p=np.array([v.co for v in obj.data.vertices],'f')
 if key.startswith('Wardrobe • connected native woven'):
  s=next(k for k in saved if 'continuous axial quad skirt' in k);d=next(k for k in saved if 'single continuous shoulder-to-back' in k);w=np.concatenate([saved[s],saved[d][73:]],axis=0);assert len(w)==len(p);report[key]={'binding':'first 14,688 vertices actual original skirt topology weights; remaining 18,761 vertices actual reach-validated axial pallu weights; 16 skirt seam vertices shared','topology_ranges':r1['garment']['connected_wrap_skin_bind_ranges']}
 else:
  assert key in saved,key
  assert np.array_equal(p,oldp[key]),key
  w=saved[key].copy();report[key]={'binding':'byte-exact unchanged source native vertex weights from reach-validated rig'}
 # preserve normalized actual weights and original skeleton.
 obj.vertex_groups.clear()
 for j,k in enumerate(names):
  ii=np.flatnonzero(w[:,j]>1e-7)
  if len(ii):
   vg=obj.vertex_groups.new(name=k)
   for i in ii:vg.add([int(i)],float(w[i,j]),'REPLACE')
 sums=w.sum(1);assert np.max(abs(sums-1))<2e-6,(key,sums.min(),sums.max())
 report[key].update({'group_count':len(obj.vertex_groups),'min_weight_sum':float(sums.min()),'max_weight_sum':float(sums.max())})
deps=bpy.context.evaluated_depsgraph_get();restmax=0.
for row in q1['section_report']:
 obj=bpy.data.objects[row['name']];ev=obj.evaluated_get(deps);p=np.asarray([v.co for v in obj.data.vertices]);q=np.asarray([v.co for v in ev.data.vertices]);restmax=max(restmax,float(np.max(np.linalg.norm(q-p,axis=1))))
rep={'role':'ila','selected_geometry_sha':r1['geometrySHA'],'previous_reach_validated_source':r0['geometrySHA'],'actual_rest_max_error_m':restmax,'all_unchanged_source_vertex_weights_preserved':True,'sections':report};json.dump(rep,open(new/'connected_wrap_native_weights_QA.json','w'),indent=2);q1['rigging']['connected_wrap_weight_transfer']=rep;json.dump(q1,open(new/'native_blender_QA.json','w'),indent=2);bpy.ops.wm.save_as_mainfile(filepath=str(new/'ila_native.blend'),compress=True);print(rep,flush=True)
