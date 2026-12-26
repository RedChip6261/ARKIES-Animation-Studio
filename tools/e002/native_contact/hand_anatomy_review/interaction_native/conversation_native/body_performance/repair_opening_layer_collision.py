"""Native local pallu-vs-blouse collision correction. No replacement panels/materials.
Signed clearance samples actual evaluated OUTER blouse (solidify excluded).
Mask is local to actual right armpit layer overlap; unchanged remaining garment and border."""
import bpy,numpy as np,json
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'audit_body_v2.py').read_text().split('\nrows=[]')[0])
s.frame_set(72);bpy.context.view_layer.update()
center=np.array([-.030133853,-.209272360,1.052572012])
def overlap_local():
 cv,cf=mesh(cloth);sv,sf=mesh(shirt);pairs=bvh(cv,cf).overlap(bvh(sv,sf));pos=np.array([cv[cf[i]].mean(0)for i,j in pairs]);return len(pairs),int(np.sum(np.linalg.norm(pos-center,axis=1)<.105)),pos[np.linalg.norm(pos-center,axis=1)<.105]
before=overlap_local();print('LAYER_BEFORE',before[:2],flush=True);print('COLLISION_BOUNDS',before[2].min(0).tolist(),before[2].max(0).tolist(),flush=True)
# Copy outer garment surface as hidden collision proxy; all deformation and clearance retained,
# but avoid reversed inner normals by removing thickness. No visible geometry duplicates.
outer=shirt.copy();outer.data=shirt.data.copy();outer.name='Opening blouse outer-surface collision proxy';s.collection.objects.link(outer)
outer.modifiers.remove(outer.modifiers['Fitted blouse physical thickness']);outer.hide_render=True;outer.hide_set(True)
# Exact local mask on the original continuous ribbon; no geometry replacement, full border intact.
prev=[(m,m.show_viewport)for m in cloth.modifiers]
for m,vis in prev:
 if m.type!='ARMATURE':m.show_viewport=False
bpy.context.view_layer.update();bv,bf=mesh(cloth);assert len(bv)==len(cloth.data.vertices)
for m,vis in prev:m.show_viewport=vis
bpy.context.view_layer.update();dist=np.linalg.norm(bv-center,axis=1)
grp=cloth.vertex_groups.new(name='Opening armpit layer signed clearance mask')
for i,d in enumerate(dist):
 if d<.12:
  t=np.clip((.12-d)/.075,0,1);w=t*t*(3-2*t);grp.add([i],float(w),'REPLACE')
# Reuse and localize the known signed-clearance node algorithm, target outer blouse.
gn=cloth.modifiers['Minimum signed body clearance'].node_group.copy();gn.name='Opening local signed pallu clearance against outer blouse'
n=gn.nodes;L=gn.links;n['Object Info'].inputs['Object'].default_value=outer
n['Math.002'].inputs[0].default_value=.015
attr=n.new('GeometryNodeInputNamedAttribute');attr.data_type='FLOAT';attr.inputs['Name'].default_value=grp.name
mult=n.new('ShaderNodeMath');mult.operation='MULTIPLY';L.new(n['Math.003'].outputs['Value'],mult.inputs[0]);L.new(attr.outputs['Attribute'],mult.inputs[1]);L.new(mult.outputs[0],n['Vector Math.007'].inputs['Scale'])
mod=cloth.modifiers.new('Opening local blouse layer signed clearance','NODES');mod.node_group=gn;bpy.context.view_layer.objects.active=cloth
while cloth.modifiers.find(mod.name)>cloth.modifiers.find('Real fabric thickness and open hem'):bpy.ops.object.modifier_move_up(modifier=mod.name)
rows=[]
for d in [.002,.003,.004,.005,.006]:
 n['Math'].inputs[1].default_value=d;n['Vector Math.003'].inputs['Scale'].default_value=d;bpy.context.view_layer.update()
 a=audit();oc=overlap_local();row={'clearance_m':d,'global_layer_pairs':oc[0],'local_layer_pairs':oc[1],'skin_saree':a['skin_saree'],'skin_blouse':a['skin_blouse'],'actor':a['full_actor'],'cloth_vs_hero':a['saree_vs_krishna']};rows.append(row);print('LAYER_PROBE',row,flush=True)
 if row['local_layer_pairs']<=before[1]*.25 and not any(row[k]for k in ('skin_saree','skin_blouse','actor','cloth_vs_hero')):break
(P/'opening_layer_collision_probe.json').write_text(json.dumps({'before':list(before[:2]),'region_center':center.tolist(),'trials':rows},indent=2))
if rows[-1]['local_layer_pairs']>before[1]*.5 or any(rows[-1][k]for k in ('skin_saree','skin_blouse','actor','cloth_vs_hero')):print('LAYER_PROBE_REJECTED',flush=True);raise SystemExit
# Save actual new isolated source and matched f72 render ONLY; full scene remains unapproved.
s.render.use_sequencer=False;s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100;s.cycles.samples=8;s.cycles.use_denoising=False;s.render.image_settings.file_format='PNG';s.render.filepath=str(P/'Opening_F72_Layer_Clearance_Test.png')
bpy.ops.render.render(write_still=True);bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_Opening_Rest_Layer_Clearance_Candidate.blend'))
