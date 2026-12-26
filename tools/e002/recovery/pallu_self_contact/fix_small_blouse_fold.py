"""Second isolated source-native repair: tiny blouse outer offset fold.
Execute only after expanded pallu audit pass; preserves its validated source.
"""
import bpy,numpy as np,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;exec((P/'coherent_solver_defs.py').read_text());s=bpy.context.scene;assert all(x['pallu_pass']for x in json.loads((P/'pallu_expanded_audit.json').read_text()));rows=json.loads((P/'pallu_expanded_audit.json').read_text());assert len(rows)==96;last=next(i for i,m in enumerate(shirt.modifiers)if m.type=='SOLIDIFY')-1
s.frame_set(36);v,f,n,ed,m=evaluated(shirt,last,True);N=len(v);A=adjacency(N,ed);seeds=set();obs=[]
def pairs(v,f):
 sel=f[np.linalg.norm(v[f].mean(1)-CENTER,axis=1)<.12];ii,iv=np.unique(sel,return_inverse=True);B=BVHTree.FromPolygons(v[ii].tolist(),iv.reshape(-1,3).tolist(),all_triangles=True);p=np.array(B.overlap(B),np.int32).reshape(-1,2);p=p[p[:,0]<p[:,1]];p=p[~np.any(sel[p[:,0]][:,:,None]==sel[p[:,1]][:,None,:],axis=(1,2))];return sel[p]
for row in rows:
 count=row['others']['shirt_self_local']
 if not count:continue
 ff=row['frame'];s.frame_set(ff);v,f,*_=evaluated(shirt);q=pairs(v,f);assert len(q)==count,(ff,len(q),count);seeds.update((np.unique(q.ravel())%N).tolist());obs.append({'frame':ff,'pairs':len(q),'seed_count':len(seeds)})
print('SHIRT_SEEDS',len(obs),len(seeds),flush=True);w=np.zeros(N);w[list(seeds)]=1
for j in range(4):w=np.maximum(w,.85*(A@w))
for j in range(2):w=.65*w+.35*(A@w)
# Material borders or decorative cuffs stay untouched; actual affected fold
# resides in blouse fabric behind the pallu.
border=set()
for p in m.polygons:
 if 'border' in m.materials[p.material_index].name.lower() or 'gold' in m.materials[p.material_index].name.lower():border.update(p.vertices)
if border:w[list(border)]=0
np.save(P/'small_blouse_mask.npy',w.astype(np.float32));control_mesh=bpy.data.meshes.new('Native tiny blouse topology fold mask');control_mesh.from_pydata([(float(t),0,0)for t in w],[],[]);control=bpy.data.objects.new('Native tiny blouse topology fold mask',control_mesh);shirt.users_collection[0].objects.link(control);control.hide_render=True
mod=shirt.modifiers.new('Native local blouse bend regularization before thickness','NODES');gn=bpy.data.node_groups.new('Native continuous blouse fold self-contact topology','GeometryNodeTree');mod.node_group=gn;gn.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');gn.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');ns=gn.nodes;ls=gn.links;inp=ns.new('NodeGroupInput');out=ns.new('NodeGroupOutput');info=ns.new('GeometryNodeObjectInfo');info.transform_space='RELATIVE';info.inputs['Object'].default_value=control;idx=ns.new('GeometryNodeInputIndex');pos=ns.new('GeometryNodeInputPosition');sam=ns.new('GeometryNodeSampleIndex');sam.data_type='FLOAT_VECTOR';sam.domain='POINT';ls.new(info.outputs['Geometry'],sam.inputs['Geometry']);ls.new(pos.outputs['Position'],sam.inputs['Value']);ls.new(idx.outputs['Index'],sam.inputs['Index']);sep=ns.new('ShaderNodeSeparateXYZ');ls.new(sam.outputs['Value'],sep.inputs['Vector']);mul=ns.new('ShaderNodeMath');mul.operation='MULTIPLY';ls.new(sep.outputs['X'],mul.inputs[0]);mul.inputs[1].default_value=.5
prev=inp.outputs['Geometry'];steps=[]
for j in range(8):
 blur=ns.new('GeometryNodeBlurAttribute');blur.data_type='FLOAT_VECTOR';blur.inputs['Iterations'].default_value=1;blur.inputs['Weight'].default_value=1;ls.new(pos.outputs['Position'],blur.inputs['Value']);diff=ns.new('ShaderNodeVectorMath');diff.operation='SUBTRACT';ls.new(blur.outputs['Value'],diff.inputs[0]);ls.new(pos.outputs['Position'],diff.inputs[1]);scale=ns.new('ShaderNodeVectorMath');scale.operation='SCALE';ls.new(diff.outputs['Vector'],scale.inputs[0]);ls.new(mul.outputs[0],scale.inputs['Scale']);st=ns.new('GeometryNodeSetPosition');ls.new(prev,st.inputs['Geometry']);ls.new(scale.outputs['Vector'],st.inputs['Offset']);prev=st.outputs['Geometry'];steps.append(prev)
ls.new(prev,out.inputs['Geometry']);bpy.context.view_layer.objects.active=shirt
while shirt.modifiers.find(mod.name)>last+1:bpy.ops.object.modifier_move_up(modifier=mod.name)
trial=[]
for count,strength in [(3,.5),(5,.5),(5,.7),(8,.6),(8,.75)]:
 for l in list(out.inputs['Geometry'].links):ls.remove(l)
 ls.new(steps[count-1],out.inputs['Geometry']);mul.inputs[1].default_value=strength;ok=True
 for ff in [29,36,40,52,64,105]:
  s.frame_set(ff);v0,f0,*_=evaluated(shirt,last);v1,f1,*_=evaluated(shirt);sv,sf,*_=evaluated(proxy);hv,hf,*_=evaluated(hero);cv,cf,*_=evaluated(cloth);vv,*_=evaluated(shirt,last+1);bb=bvh(v1,f1);cb=bvh(cv,cf);r={'steps':count,'strength':strength,'frame':ff,'self':len(pairs(v1,f1)),'skin':len(bb.overlap(bvh(sv,sf))),'hero':len(bb.overlap(bvh(hv,hf))),'layer':len(bb.overlap(cb)),'layer_local':count_pairs(cv,cf,bb)[1],'layer_prior':rows[ff-10]['after']['global_layer'],'maxmm':float(np.linalg.norm(vv-v0,axis=1).max()*1000)};trial.append(r);print('BLOUSE_FIX',r,flush=True)
  if any(r[k]for k in ('self','skin','hero','layer_local'))or r['layer']>r['layer_prior']:ok=False;break
 if ok:
  s.frame_set(10);bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_D01_Coupled_Pallu_Blouse_NativeFold_Candidate.blend'),compress=True);print('BLOUSE_PASS',count,strength,'active',int(sum(w>1e-7)),flush=True);break
(P/'small_blouse_fold_probe.json').write_text(json.dumps({'seeds':obs,'trials':trial,'active':int(sum(w>1e-7))},indent=2))
