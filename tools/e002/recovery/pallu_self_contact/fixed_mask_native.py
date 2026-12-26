import bpy,numpy as np,json
from pathlib import Path
P=Path(__file__).resolve().parent;exec((P/'coherent_solver_defs.py').read_text());ROI=np.array([-.026,-.161,.918]);last=cloth.modifiers.find('Native coherent shoulder residual before thickness')
def pairs(v,f):
 sel=f[np.linalg.norm(v[f].mean(1)-ROI,axis=1)<.085];b=bvh(v,sel);p=np.array(b.overlap(b),np.int32).reshape(-1,2);p=p[p[:,0]<p[:,1]];p=p[~np.any(sel[p[:,0]][:,:,None]==sel[p[:,1]][:,None,:],axis=(1,2))];return sel[p]
s.frame_set(36);v,f,n,ed,m=evaluated(cloth,last,True);N=len(v);A=adjacency(N,ed);seeds=set();anchors=[20,24,32,36,40,48,52,56,64,88,96,104];all_pairs=[]
for frame in anchors:
 s.frame_set(frame);vf,ff,*_=evaluated(cloth);q=pairs(vf,ff);seeds.update((np.unique(q.ravel())%N).tolist());all_pairs.append({'frame':frame,'pairs':len(q),'seed_count':len(seeds)});print('ANCHOR_SEEDS',frame,len(q),len(seeds),flush=True)
w=np.zeros(N);w[list(seeds)]=1
for j in range(5):w=np.maximum(w,.85*(A@w))
for j in range(4):w=.6*w+.4*(A@w)
# Physical source fabric coordinates unchanged at rest; local correction is a
# native dynamic surface operation, evaluated on actual posed source mesh.
border=set()
print('MATERIALS',[(i,x.name)for i,x in enumerate(m.materials)],flush=True)
for p in m.polygons:
 if 'border' in m.materials[p.material_index].name.lower() or 'gold' in m.materials[p.material_index].name.lower():border.update(p.vertices)
if border:
 print('BORDER_NONZERO',sum(w[list(border)]>1e-9),'max',float(w[list(border)].max()),flush=True)
 # Refine fold interior only; border stays anchored on original design.
 w[list(border)]=0
np.save(P/'fixed_pallu_fold_mask.npy',w.astype(np.float32));(P/'fixed_mask_anchor_pairs.json').write_text(json.dumps(all_pairs,indent=2));control_mesh=bpy.data.meshes.new('Pallu persistent connected-topology fold mask');control_mesh.from_pydata([(float(t),0,0)for t in w],[],[]);control=bpy.data.objects.new('Pallu persistent connected-topology fold mask',control_mesh);cloth.users_collection[0].objects.link(control);control.hide_render=True
mod=cloth.modifiers.new('Native local pallu bend regularization before thickness','NODES');gn=bpy.data.node_groups.new('Native continuous pallu fold self-contact topology','GeometryNodeTree');mod.node_group=gn
gn.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');gn.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');ns=gn.nodes;ls=gn.links;inp=ns.new('NodeGroupInput');out=ns.new('NodeGroupOutput');info=ns.new('GeometryNodeObjectInfo');info.transform_space='RELATIVE';info.inputs['Object'].default_value=control;idx=ns.new('GeometryNodeInputIndex');pos=ns.new('GeometryNodeInputPosition');sample=ns.new('GeometryNodeSampleIndex');sample.data_type='FLOAT_VECTOR';sample.domain='POINT';ls.new(info.outputs['Geometry'],sample.inputs['Geometry']);ls.new(pos.outputs['Position'],sample.inputs['Value']);ls.new(idx.outputs['Index'],sample.inputs['Index']);sep=ns.new('ShaderNodeSeparateXYZ');ls.new(sample.outputs['Value'],sep.inputs['Vector']);mul=ns.new('ShaderNodeMath');mul.operation='MULTIPLY';ls.new(sep.outputs['X'],mul.inputs[0]);mul.inputs[1].default_value=.75
prev=inp.outputs['Geometry'];steps=[]
for j in range(10):
 blur=ns.new('GeometryNodeBlurAttribute');blur.data_type='FLOAT_VECTOR';blur.inputs['Iterations'].default_value=1;blur.inputs['Weight'].default_value=1;ls.new(pos.outputs['Position'],blur.inputs['Value']);diff=ns.new('ShaderNodeVectorMath');diff.operation='SUBTRACT';ls.new(blur.outputs['Value'],diff.inputs[0]);ls.new(pos.outputs['Position'],diff.inputs[1]);scale=ns.new('ShaderNodeVectorMath');scale.operation='SCALE';ls.new(diff.outputs['Vector'],scale.inputs[0]);ls.new(mul.outputs[0],scale.inputs['Scale']);st=ns.new('GeometryNodeSetPosition');ls.new(prev,st.inputs['Geometry']);ls.new(scale.outputs['Vector'],st.inputs['Offset']);prev=st.outputs['Geometry'];steps.append(prev)
ls.new(prev,out.inputs['Geometry']);bpy.context.view_layer.objects.active=cloth
while cloth.modifiers.find(mod.name)>last+1:bpy.ops.object.modifier_move_up(modifier=mod.name)
rows=[]
for frame in [36,40,52,24,96,16,72]:
 s.frame_set(frame);bpy.context.view_layer.update();v0,f0,*_=evaluated(cloth,last);sv,sf,*_=evaluated(proxy);bskin=bvh(sv,sf);bv,bf,*_=evaluated(shirt);bs=bvh(bv,bf);hv,hf,*_=evaluated(hero);bh=bvh(hv,hf);v1,f1,*_=evaluated(cloth);q=bvh(v1,f1);vv,*_=evaluated(cloth,last+1);row={'frame':frame,'self':len(pairs(v1,f1)),'skin':len(q.overlap(bskin)),'hero':len(q.overlap(bh)),'oldroi':self_local(v1,f1),'layer':len(q.overlap(bs)),'layer_local':count_pairs(v1,f1,bs)[1],'max_mm':float(np.max(np.linalg.norm(vv-v0,axis=1))*1000),'active':int(np.sum(w>1e-7))};rows.append(row);print('NATIVE',row,flush=True)
(P/'fixed_mask_native_probe.json').write_text(json.dumps(rows,indent=2));
if all(r['self']==r['skin']==r['hero']==r['oldroi']==r['layer_local']==0 for r in rows):
 bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_D01_Coupled_Pallu_NativeFold_Candidate.blend'),compress=True);print('NATIVE_SCOPED_PASS',flush=True)
