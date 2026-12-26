"""Final bounded garment-only topology probe.
Suppress offending local blouse normal displacement and pallu pointwise collision field;
use coherent pre-subdivision offsets. No mesh/topology/material/border replacement."""
import bpy,numpy as np,json
from pathlib import Path
P=Path(__file__).resolve().parent;exec((P/'audit_body_v2.py').read_text().split('\nrows=[]')[0])
s.frame_set(72);bpy.context.view_layer.update();center=np.array([-.030133853,-.20927236,1.052572012])
def local_self(ob):
 v,f=mesh(ob);ff=f[np.linalg.norm(v[f].mean(1)-center,axis=1)<.12];b=bvh(v,ff);return int(sum(a<c and not set(ff[a])&set(ff[c])for a,c in b.overlap(b)))
def measure():
 v,f=mesh(cloth);sv,sf=mesh(shirt);pairs=bvh(v,f).overlap(bvh(sv,sf));loc=int(sum(np.linalg.norm(v[f[i]].mean(0)-center)<.105 for i,j in pairs));a=audit()
 return {'pallu_self':local_self(cloth),'blouse_self':local_self(shirt),'local_layer':loc,'global_layer':len(pairs),'skin_saree':a['skin_saree'],'skin_blouse':a['skin_blouse'],'actor':a['full_actor'],'cloth_vs_hero':a['saree_vs_krishna']}
before=measure();print('COMBINED_BEFORE',before,flush=True)
# Mask only local offending field; keep original weights throughout rest of blouse.
prev=[(m,m.show_viewport)for m in shirt.modifiers]
for m,vis in prev:
 if m.type!='ARMATURE':m.show_viewport=False
bpy.context.view_layer.update();bv,bf=mesh(shirt);assert len(bv)==len(shirt.data.vertices)
for m,vis in prev:m.show_viewport=vis
bpy.context.view_layer.update();dist=np.linalg.norm(bv-center,axis=1)
grp=shirt.vertex_groups.new(name='Opening local coherent blouse offset')
existing=shirt.vertex_groups[shirt.modifiers['Paired skin normal fabric clearance'].vertex_group]
for i,d in enumerate(dist):
 if d<.13:
  t=np.clip((.13-d)/.075,0,1);w=float(t*t*(3-2*t));grp.add([i],w,'REPLACE')
  try:old=existing.weight(i);existing.add([i],old*(1-w),'REPLACE')
  except RuntimeError:pass
# Known narrow pointwise 2mm local field also caused foldovers; replace with coherent offset.
local=shirt.modifiers.get('Opening local blouse clearance')
if local:shirt.modifiers.remove(local)
mods=[]
for axis in ['X','Y']:
 m=shirt.modifiers.new('Opening coherent blouse '+axis,'DISPLACE');m.direction=axis;m.mid_level=0;m.vertex_group=grp.name;m.strength=0;mods.append(m);bpy.context.view_layer.objects.active=shirt
 while shirt.modifiers.find(m.name)>shirt.modifiers.find('Soften connected cuff edge'):bpy.ops.object.modifier_move_up(modifier=m.name)
# Existing pallu binary signed field is locally inappropriate; smooth local suppression of its point displacement
# only inside the coherent patch mask. Outside original clearance remains exact.
gn=cloth.modifiers['Minimum signed body clearance'].node_group.copy();gn.name='Opening body-clearance field locally suppressed at coherent armpit';cloth.modifiers['Minimum signed body clearance'].node_group=gn
n=gn.nodes;L=gn.links;attr=n.new('GeometryNodeInputNamedAttribute');attr.data_type='FLOAT';attr.inputs['Name'].default_value='Opening armpit coherent surface offset'
inv=n.new('ShaderNodeMath');inv.operation='SUBTRACT';inv.inputs[0].default_value=1;L.new(attr.outputs['Attribute'],inv.inputs[1]);mult=n.new('ShaderNodeMath');mult.operation='MULTIPLY';L.new(n['Math.003'].outputs['Value'],mult.inputs[0]);L.new(inv.outputs[0],mult.inputs[1]);L.new(mult.outputs[0],n['Vector Math.007'].inputs['Scale'])
rows=[]
for dx,dy in [(-.006,-.004),(-.008,-.005),(-.010,-.006),(-.012,-.007),(-.014,-.008)]:
 mods[0].strength=dx;mods[1].strength=dy;bpy.context.view_layer.update();a=measure();a.update({'dx':dx,'dy':dy});rows.append(a);print('COMBINED_TEST',a,flush=True)
 if not any(a[k]for k in ('skin_saree','skin_blouse','actor','cloth_vs_hero')) and a['pallu_self']+a['blouse_self']<=.2*(before['pallu_self']+before['blouse_self'])and a['local_layer']<20:break
(P/'opening_combined_coherent_probe.json').write_text(json.dumps({'before':before,'trials':rows},indent=2))
best=min(rows,key=lambda a:(a['skin_saree']+a['skin_blouse']+a['actor']+a['cloth_vs_hero'],a['pallu_self']+a['blouse_self']+a['local_layer']))
if any(best[k]for k in ('skin_saree','skin_blouse','actor','cloth_vs_hero')) or best['pallu_self']+best['blouse_self']>.5*(before['pallu_self']+before['blouse_self']) or best['local_layer']>50:print('COMBINED_REJECTED',best,flush=True);raise SystemExit
mods[0].strength=best['dx'];mods[1].strength=best['dy'];bpy.context.view_layer.update();print('COMBINED_BEST',best,flush=True)
s.render.use_sequencer=False;s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100;s.cycles.samples=8;s.cycles.use_denoising=False;s.render.image_settings.file_format='PNG';s.render.filepath=str(P/'Opening_F72_Combined_Coherent_Test.png')
bpy.ops.render.render(write_still=True);bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_Opening_Combined_Coherent_Garments_Candidate.blend'))
