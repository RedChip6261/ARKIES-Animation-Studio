"""Local coherent pre-subdivision correction to avoid abrupt clearance snapping.
Continuous original ribbon and material IDs retained; no broad smoothing, no replacement patch."""
import bpy,numpy as np,json
from pathlib import Path
P=Path(__file__).resolve().parent;exec((P/'audit_body_v2.py').read_text().split('\nrows=[]')[0])
s.frame_set(72);bpy.context.view_layer.update();center=np.array([-.030133853,-.20927236,1.052572012])
def measure():
 v,f=mesh(cloth);ff=f[np.linalg.norm(v[f].mean(1)-center,axis=1)<.12];b=bvh(v,ff);sp=sum(a<c and not set(ff[a])&set(ff[c])for a,c in b.overlap(b))
 sv,sf=mesh(shirt);pairs=bvh(v,f).overlap(bvh(sv,sf));loc=int(sum(np.linalg.norm(v[f[i]].mean(0)-center)<.105 for i,j in pairs))
 a=audit();return {'local_self':sp,'local_layer':loc,'global_layer':len(pairs),'skin_saree':a['skin_saree'],'skin_blouse':a['skin_blouse'],'actor':a['full_actor'],'cloth_vs_hero':a['saree_vs_krishna']}
before=measure();print('OFFSET_BEFORE',before,flush=True)
# Remove only the known unsuccessful paired normal offset from this candidate; retain blouse fix.
old=cloth.modifiers.get('Opening paired pallu clearance');cloth.modifiers.remove(old)
prev=[(m,m.show_viewport)for m in cloth.modifiers]
for m,vis in prev:
 if m.type!='ARMATURE':m.show_viewport=False
bpy.context.view_layer.update();bv,bf=mesh(cloth);assert len(bv)==len(cloth.data.vertices)
for m,vis in prev:m.show_viewport=vis
bpy.context.view_layer.update();dist=np.linalg.norm(bv-center,axis=1)
grp=cloth.vertex_groups.new(name='Opening armpit coherent surface offset')
for i,d in enumerate(dist):
 if d<.13:
  t=np.clip((.13-d)/.075,0,1);w=t*t*(3-2*t);grp.add([i],float(w),'REPLACE')
mods=[]
for axis in ['X','Y']:
 m=cloth.modifiers.new('Opening coherent armpit '+axis,'DISPLACE');m.direction=axis;m.mid_level=0;m.vertex_group=grp.name;m.strength=0;mods.append(m);bpy.context.view_layer.objects.active=cloth
 while cloth.modifiers.find(m.name)>cloth.modifiers.find('Folded cotton surface interpolation'):bpy.ops.object.modifier_move_up(modifier=m.name)
rows=[]
for dx,dy in [(-.014,-.008)]:
 mods[0].strength=dx;mods[1].strength=dy;bpy.context.view_layer.update();a=measure();a.update({'dx':dx,'dy':dy});rows.append(a);print('COHERENT',a,flush=True)
 if not any(a[k]for k in ('skin_saree','skin_blouse','actor','cloth_vs_hero')) and a['local_self']<=before['local_self']*.2 and a['local_layer']<=before['local_layer']*.3:break
(P/'opening_coherent_pallu_probe.json').write_text(json.dumps({'before':before,'trials':rows},indent=2))
best=min(rows,key=lambda a:(a['skin_saree']+a['skin_blouse']+a['actor']+a['cloth_vs_hero'],a['local_self']+a['local_layer']))
if any(best[k]for k in ('skin_saree','skin_blouse','actor','cloth_vs_hero')) or best['local_self']>before['local_self']*.65 or best['local_layer']>before['local_layer']*.8:print('COHERENT_REJECTED',best,flush=True);raise SystemExit
mods[0].strength=best['dx'];mods[1].strength=best['dy'];bpy.context.view_layer.update();print('COHERENT_BEST',best,flush=True)
s.render.use_sequencer=False;s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100;s.cycles.samples=8;s.cycles.use_denoising=False;s.render.image_settings.file_format='PNG';s.render.filepath=str(P/'Opening_F72_Coherent_Pallu_Test.png')
bpy.ops.render.render(write_still=True);bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_Opening_Coherent_Pallu_Candidate.blend'))
