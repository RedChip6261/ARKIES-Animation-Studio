import bpy,numpy as np,json,sys,time,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy import sparse
from scipy.spatial import cKDTree
P=Path(__file__).resolve().parent
src=(P/'solve_garment.py').read_text();exec(src[:src.index('frame=int(')])
anchors=[15,72,128,129,146,191,192,198,216]
original_name='Coherent anchored local collision displacement before thickness'
controls={o.name:next(n.inputs['Object'].default_value for n in o.modifiers[original_name].node_group.nodes if n.bl_idname=='GeometryNodeObjectInfo')for o in (shirt,cloth)}
weights={}
# Recover exact solved anchors from native offset cache; express them relative to smooth live posed base.
for ob,bi,outer in [(shirt,3,.195),(cloth,1,.18)]:
 ctrl=controls[ob.name];last=ob.modifiers.find(original_name);s.frame_set(72);bpy.context.view_layer.update();base,*_=evaluated(ob,bi);w=local_mask(base,.105,outer);weff=np.clip(4*w,0,1);weights[ob.name]=weff;active=weff>1e-6
 attr=ctrl.data.attributes.new(name='coherent fixed topological blend',type='FLOAT',domain='POINT');attr.data.foreach_set('value',weff.astype(np.float32))
 keys=ctrl.data.shape_keys.key_blocks
 for frame in anchors:
  s.frame_set(frame);bpy.context.view_layer.update();base,*_=evaluated(ob,bi);old,*_=evaluated(ob,last-1);key=keys[f'Coherent collision solve {frame:04}']
  d0=np.empty((len(key.data),3),np.float32);key.data.foreach_get('co',d0.ravel())
  mm=np.array(ob.matrix_world,dtype=float);db=(old-base)@np.linalg.inv(mm[:3,:3]).T
  d=np.zeros_like(d0);d[active]=db[active]+d0[active]/weff[active,None]
  key.data.foreach_set('co',d.astype(np.float32).ravel())
 ctrl.data.update();ctrl.data.shape_keys.update_tag()
 # Capture truly smooth base surface before discontinuous pointwise field.
 cap=ob.modifiers.new('Cache smooth posed garment position before clearance','NODES')
 gn=bpy.data.node_groups.new('Capture posed base '+ob.name,'GeometryNodeTree');cap.node_group=gn
 gn.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');gn.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 ns=gn.nodes;ls=gn.links;inp=ns.new('NodeGroupInput');out=ns.new('NodeGroupOutput');pos=ns.new('GeometryNodeInputPosition');st=ns.new('GeometryNodeStoreNamedAttribute');st.data_type='FLOAT_VECTOR';st.domain='POINT';st.inputs['Name'].default_value='coherent smooth posed position'
 ls.new(inp.outputs['Geometry'],st.inputs['Geometry']);ls.new(pos.outputs['Position'],st.inputs['Value']);ls.new(st.outputs['Geometry'],out.inputs['Geometry'])
 bpy.context.view_layer.objects.active=ob
 while ob.modifiers.find(cap.name)>bi+1:bpy.ops.object.modifier_move_up(modifier=cap.name)
 # Recompose: old corrected surface outside region, actual moving pre-clearance geometry + smooth local field inside.
 mod=ob.modifiers[original_name];gn=mod.node_group;ns=gn.nodes;ls=gn.links;ns.clear()
 inp=ns.new('NodeGroupInput');out=ns.new('NodeGroupOutput');info=ns.new('GeometryNodeObjectInfo');info.transform_space='RELATIVE';info.inputs['Object'].default_value=ctrl
 idx=ns.new('GeometryNodeInputIndex');pos=ns.new('GeometryNodeInputPosition');sam=ns.new('GeometryNodeSampleIndex');sam.data_type='FLOAT_VECTOR';sam.domain='POINT';sam.clamp=False
 sw=ns.new('GeometryNodeSampleIndex');sw.data_type='FLOAT';sw.domain='POINT';sw.clamp=False;ra=ns.new('GeometryNodeInputNamedAttribute');ra.data_type='FLOAT';ra.inputs['Name'].default_value='coherent fixed topological blend'
 bp=ns.new('GeometryNodeInputNamedAttribute');bp.data_type='FLOAT_VECTOR';bp.inputs['Name'].default_value='coherent smooth posed position'
 add=ns.new('ShaderNodeVectorMath');add.operation='ADD';sub=ns.new('ShaderNodeVectorMath');sub.operation='SUBTRACT';mul=ns.new('ShaderNodeVectorMath');mul.operation='SCALE';setp=ns.new('GeometryNodeSetPosition')
 ls.new(info.outputs['Geometry'],sam.inputs['Geometry']);ls.new(pos.outputs['Position'],sam.inputs['Value']);ls.new(idx.outputs['Index'],sam.inputs['Index']);ls.new(info.outputs['Geometry'],sw.inputs['Geometry']);ls.new(ra.outputs['Attribute'],sw.inputs['Value']);ls.new(idx.outputs['Index'],sw.inputs['Index'])
 ls.new(bp.outputs['Attribute'],add.inputs[0]);ls.new(sam.outputs['Value'],add.inputs[1]);ls.new(add.outputs['Vector'],sub.inputs[0]);ls.new(pos.outputs['Position'],sub.inputs[1]);ls.new(sub.outputs['Vector'],mul.inputs['Vector']);ls.new(sw.outputs['Value'],mul.inputs['Scale']);ls.new(mul.outputs['Vector'],setp.inputs['Offset']);ls.new(inp.outputs['Geometry'],setp.inputs['Geometry']);ls.new(setp.outputs['Geometry'],out.inputs['Geometry'])
 print('RECOMPOSED',ob.name,flush=True)
s.frame_set(72);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_Coherent_LiveSurface_Review.blend'))
# Reuse scoped residual vector solve and full audit definitions.
a=(P/'refine_residual_anchors.py').read_text();exec(a[a.index('def geom_audit'):a.index('logs=[]')])
control=controls[shirt.name];keys=control.data.shape_keys.key_blocks;last=shirt.modifiers.find(original_name);weff=weights[shirt.name]
logs=[]
for frame in anchors:
 s.frame_set(frame);bpy.context.view_layer.update();base=geom_audit()
 if not base['shirt_skin']:continue
 v,f,n,ed,_=evaluated(shirt,last);skin,sf,*_=evaluated(proxy);sb=bvh(skin,sf);pairs=bvh(v,f).overlap(sb);print('ANCHOR FAIL',frame,base,'pre pairs',len(pairs),flush=True)
 if not pairs:continue
 key=keys[f'Coherent collision solve {frame:04}'];d0=np.empty((len(key.data),3),np.float32);key.data.foreach_get('co',d0.ravel());mat=np.array(shirt.matrix_world,dtype=float);mi=np.linalg.inv(mat[:3,:3]).T
 vals=[];states=[]
 for m,r0 in [(.003,.025),(.004,.035),(.005,.045),(.006,.055)]:
  delta,pts=patch_for_pairs(v,f,ed,sb,pairs,m,r0);ds=delta@mi;d=d0.copy();active=weff>1e-6;d[active]+=ds[active]/weff[active,None];key.data.foreach_set('co',d.astype(np.float32).ravel());control.data.update();control.data.shape_keys.update_tag();s.frame_set(frame);bpy.context.view_layer.update()
  q=geom_audit();q.update({'radius':r0,'margin':m,'disp_mm':float(np.max(np.linalg.norm(delta,axis=1))*1000),'bad_center':pts.mean(0).tolist()});print('TRIAL',frame,q,flush=True);vals.append(q);states.append(d.astype(np.float32))
  if not any(score(q)):break
 best=min(range(len(vals)),key=lambda i:score(vals[i]));keep=score(vals[best])<score(base)
 key.data.foreach_set('co',(states[best] if keep else d0).ravel());control.data.update();control.data.shape_keys.update_tag();s.frame_set(frame);bpy.context.view_layer.update();logs.append({'frame':frame,'before':base,'trials':vals,'kept':keep,'result':geom_audit()});print('KEPT',frame,keep,logs[-1]['result'],flush=True)
(P/'live_surface_refined_trials.json').write_text(json.dumps(logs,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_Coherent_LiveSurface_Refined_Review.blend'))
qa=[]
for frame in anchors+[1,28,50,100,155,176,207]:
 s.frame_set(frame);bpy.context.view_layer.update();st=geom_audit();st['frame']=frame;print('FINAL_LIVE',st,flush=True);qa.append(st)
(P/'live_surface_final_geometry.json').write_text(json.dumps(qa,indent=2))
s.render.use_sequencer=False;s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100;s.cycles.samples=8;s.cycles.use_denoising=False;s.render.image_settings.file_format='PNG'
for frame in [15,72,128,146,198]:
 row=next(r for r in qa if r['frame']==frame)
 if any(score(row)):continue
 s.frame_set(frame);s.render.filepath=str(P/f'Live_Coherent_F{frame:03}.png');bpy.ops.render.render(write_still=True)
