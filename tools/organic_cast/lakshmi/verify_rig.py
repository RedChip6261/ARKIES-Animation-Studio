import bpy, json, math,pathlib,numpy as np
P=pathlib.Path(__file__).resolve().parent;out=P/'output';bpy.ops.wm.open_mainfile(filepath=str(out/'Lakshmi_draft.blend'))
b=bpy.data.objects['Lakshmi unique elderly female body'];r=bpy.data.objects['Lakshmi armature']
def vertices():
 deps=bpy.context.evaluated_depsgraph_get();e=b.evaluated_get(deps);m=e.to_mesh();v=np.array([p.co[:] for p in m.vertices]);e.to_mesh_clear();return v
base=vertices(); sums=[sum(w.weight for w in v.groups) for v in b.data.vertices];assert min(sums)>.999 and max(sums)<1.001
p=r.pose.bones['l-forearm'];p.rotation_mode='XYZ';p.rotation_euler[1]=math.radians(18);bpy.context.view_layer.update();trial=vertices();d=np.linalg.norm(trial-base,axis=1);assert np.isfinite(trial).all() and (d>.001).sum()>40
p.rotation_euler[1]=0;bpy.context.view_layer.update();restore=vertices();assert abs(restore-base).max()<1e-6
q=json.loads((out/'qa.json').read_text());q['weight_min']=min(sums);q['weight_max']=max(sums);q['actual_pose_test']={'bone':'l-forearm','degrees':18,'affected_vertices_over_1mm':int((d>.001).sum()),'max_displacement_m':float(d.max()),'restoration_max_m':float(abs(restore-base).max()),'limit':'numeric single bone deformation only, not animated shot approval'};(out/'qa.json').write_text(json.dumps(q,indent=2));print('QA passed',q['actual_pose_test'])
