import bpy,numpy as np,json,sys,time,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy import sparse
P=Path(__file__).resolve().parent
src=(P/'solve_garment.py').read_text();exec(src[:src.index('frame=int(')])
frames=[15,72,128,129,146,191,192,198,216]
# Fixed topological patch mask tied to the reference garment vertices (not temporal world selection).
s.frame_set(72);bpy.context.view_layer.update()
base_ref,*_=evaluated(shirt,3);cloth_ref,*_=evaluated(cloth,1)
wshirt=local_mask(base_ref,.105,.195);wcloth=local_mask(cloth_ref,.105,.18)
# Apply a smooth fabric thickness group to original control mesh. Nothing is hidden or replaced.
base_control,*_=evaluated(shirt,0)
anchor=np.array([.00868556,-.16915725,1.07597295]);dd=np.linalg.norm(base_control-anchor,axis=1)
w=np.clip((.057-dd)/.030,0,1);w=w*w*(3-2*w)
g=shirt.vertex_groups.new(name='Armpit curvature-aware physical thickness')
for i,weight in enumerate(1-.42*w):g.add([i],float(weight),'REPLACE')
solid=shirt.modifiers[-1];solid.vertex_group=g.name;solid.thickness_vertex_group=0.0

# Dynamic pose-specific coherent solve, with unchanged reference patch.
def solve_anchor(base,old,f,ed,obstacles,w,steps,sm,geom):
 A=adjacency(len(base),ed);roi=np.flatnonzero(w>1e-5);d=old-base;init=d.copy()
 for k in range(50):d+=.52*w[:,None]*(A@d-d);d[w==0]=init[w==0]
 x=base+d
 for k in range(steps):
  corr=np.zeros_like(x)
  for ob,margin,limit in obstacles:
   sd,p,n=signs(x[roi],ob);needed=np.maximum(0,margin-sd)
   if limit is not None:needed[np.linalg.norm(x[roi]-p,axis=1)>limit]=0
   current=corr[roi];extra=np.maximum(needed-np.einsum('ij,ij->i',current,n),0);corr[roi]=current+n*extra[:,None]
  for j in range(3):corr+=.43*w[:,None]*(A@corr-corr);corr[w==0]=0
  x+=.85*w[:,None]*corr;d=x-base;d+=sm*w[:,None]*(A@d-d);x=base+d
  if geom:x+=geom*w[:,None]*(A@x-x)
  x[w==0]=old[w==0]
 return x

deltas={shirt.name:[],cloth.name:[]};logs=[]
for frame in frames:
 s.frame_set(frame);bpy.context.view_layer.update();t=time.monotonic()
 skin,sf,*_=evaluated(proxy);sb=bvh(skin,sf)
 a,f,n,e,_=evaluated(shirt,3);a0,*_=evaluated(shirt,5)
 c,cf,cn,ce,_=evaluated(cloth,1);c0,*_=evaluated(cloth,3)
 assert len(a)==len(wshirt)and len(c)==len(wcloth)
 x=solve_anchor(a,a0,f,e,[(sb,.0055,None)],wshirt,85,.52,.02)
 blouse_surface=bvh(x,f)
 y=solve_anchor(c,c0,cf,ce,[(blouse_surface,.006,.035),(sb,.004,None)],wcloth,85,.40,.05)
 for ob,corrected,old in [(shirt,x,a0),(cloth,y,c0)]:
  mat=np.array(ob.matrix_world,dtype=float);d=(corrected-old)@np.linalg.inv(mat[:3,:3]).T
  deltas[ob.name].append(d.astype(np.float32))
 info={'frame':frame,'shirt_base_skin':count_pairs(x,f,sb)[0],'shirt_base_self_local':self_local(x,f),'pallu_base_skin':count_pairs(y,cf,sb)[0],'pallu_base_self_local':self_local(y,cf),'prethick_local_layer':count_pairs(y,cf,blouse_surface)[1],'shirt_delta_max_mm':float(np.linalg.norm(x-a0,axis=1).max()*1000),'pallu_delta_max_mm':float(np.linalg.norm(y-c0,axis=1).max()*1000),'seconds':round(time.monotonic()-t,2)}
 logs.append(info);print('SOLVE',info,flush=True)
(P/'anchor_surface_solve.json').write_text(json.dumps(logs,indent=2))

def correction_nodes(ob,delta):
 # Sample pose-specific vector cache by stable evaluated vertex index.
 # Original armature, materials, original single connected pallu, modifiers and border unchanged.
 n=delta[0].shape[0];me=bpy.data.meshes.new(ob.name+' coherent displacement data')
 me.from_pydata([(0,0,0)]*n,[],[]);me.update()
 control=bpy.data.objects.new(ob.name+' | local authored collision correction vectors',me)
 ob.users_collection[0].objects.link(control);control.matrix_world=ob.matrix_world.copy()
 control.hide_render=True;control.hide_set(True)
 basis=control.shape_key_add(name='Basis zero displacement')
 for i,(frame,d)in enumerate(zip(frames,delta)):
  key=control.shape_key_add(name=f'Coherent collision solve {frame:04}');key.data.foreach_set('co',d.ravel())
  for j,f in enumerate(frames):
   # One-hot weights with LINEAR interpolation between solved key states.
   key.value=float(j==i);key.keyframe_insert(data_path='value',frame=f)
 for fc in control.data.shape_keys.animation_data.action.fcurves:
  for kp in fc.keyframe_points:kp.interpolation='LINEAR'
 mod=ob.modifiers.new('Coherent anchored local collision displacement before thickness','NODES')
 gn=bpy.data.node_groups.new('Coherent collision correction via indexed vector cache '+ob.name,'GeometryNodeTree');mod.node_group=gn
 gn.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');gn.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 nodes=gn.nodes;links=gn.links;inp=nodes.new('NodeGroupInput');out=nodes.new('NodeGroupOutput');info=nodes.new('GeometryNodeObjectInfo');info.transform_space='RELATIVE';info.inputs['Object'].default_value=control
 sam=nodes.new('GeometryNodeSampleIndex');sam.data_type='FLOAT_VECTOR';sam.domain='POINT';sam.clamp=False
 idx=nodes.new('GeometryNodeInputIndex');pos=nodes.new('GeometryNodeInputPosition');setp=nodes.new('GeometryNodeSetPosition')
 links.new(inp.outputs['Geometry'],setp.inputs['Geometry']);links.new(info.outputs['Geometry'],sam.inputs['Geometry']);links.new(pos.outputs['Position'],sam.inputs['Value']);links.new(idx.outputs['Index'],sam.inputs['Index']);links.new(sam.outputs['Value'],setp.inputs['Offset']);links.new(setp.outputs['Geometry'],out.inputs['Geometry'])
 bpy.context.view_layer.objects.active=ob
 while ob.modifiers.find(mod.name)>ob.modifiers.find(next(m.name for m in ob.modifiers if m.type=='SOLIDIFY')):
  bpy.ops.object.modifier_move_up(modifier=mod.name)
 return control

for ob in [shirt,cloth]:correction_nodes(ob,deltas[ob.name])
s.frame_set(72);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_Coherent_Armpit_Anchored_Review.blend'))
# Native evaluated final geometry on actual source rig; no synthetic replacement bodies.
qa=[]
for frame in frames+[28,50,100,155,176,207]:
 s.frame_set(frame);bpy.context.view_layer.update()
 bv,bf,*_=evaluated(shirt);pv,pf,*_=evaluated(cloth);skin,sf,*_=evaluated(proxy);hv,hf,*_=evaluated(hero)
 skin_b=bvh(skin,sf);hero_b=bvh(hv,hf);b_b=bvh(bv,bf);p_b=bvh(pv,pf)
 st={'frame':frame,'shirt_skin':len(b_b.overlap(skin_b)),'pallu_skin':len(p_b.overlap(skin_b)),'shirt_hero':len(b_b.overlap(hero_b)),'pallu_hero':len(p_b.overlap(hero_b)),'shirt_self_local':self_local(bv,bf),'pallu_self_local':self_local(pv,pf),'layer_local':count_pairs(pv,pf,b_b)[1],'layer_global':len(p_b.overlap(b_b))}
 print('FINAL',st,flush=True);qa.append(st)
(P/'anchored_final_geometry.json').write_text(json.dumps(qa,indent=2))
# Render five exact original cameras only where coherent seam and scoped skin/contact improved.
s.render.use_sequencer=False;s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100;s.cycles.samples=8;s.cycles.use_denoising=False;s.render.image_settings.file_format='PNG'
for frame in [15,72,128,146,198]:
 row=next(r for r in qa if r['frame']==frame)
 if row['shirt_skin'] or row['pallu_skin'] or row['shirt_hero'] or row['pallu_hero'] or row['shirt_self_local']+row['pallu_self_local']>80 or row['layer_local']>30:continue
 s.frame_set(frame);s.render.filepath=str(P/f'Anchored_Coherent_F{frame:03}.png');bpy.ops.render.render(write_still=True)
