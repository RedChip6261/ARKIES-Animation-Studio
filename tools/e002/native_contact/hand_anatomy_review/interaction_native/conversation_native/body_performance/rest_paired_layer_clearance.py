import bpy,json,numpy as np
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'audit_body_v2.py').read_text().split('\nrows=[]')[0])
s.frame_set(15);bpy.context.view_layer.update()
sv,sf=mesh(shirt);pv,pf=mesh(proxy);pairs=bvh(sv,sf).overlap(bvh(pv,pf));center=np.array([sv[sf[i]].mean(0)for i,j in pairs]).mean(0)
base=audit();print('BASE',base['skin_blouse'],base['saree_blouse'],flush=True)
def local(ob,name,radius,full,thickness):
 prev=[(m,m.show_viewport)for m in ob.modifiers]
 for m,vis in prev:
  if m.type!='ARMATURE':m.show_viewport=False
 bpy.context.view_layer.update();bv,bf=mesh(ob);assert len(bv)==len(ob.data.vertices)
 for m,vis in prev:m.show_viewport=vis
 bpy.context.view_layer.update();dist=np.linalg.norm(bv-center,axis=1);print('LOCAL_NEAREST',name,float(dist.min()),flush=True)
 grp=ob.vertex_groups.new(name=name)
 for i,d in enumerate(dist):
  if d<radius:
   t=np.clip((radius-d)/(radius-full),0,1);w=t*t*(3-2*t);grp.add([i],float(w),'REPLACE')
 mod=ob.modifiers.new(name,'DISPLACE');mod.direction='NORMAL';mod.mid_level=0;mod.vertex_group=grp.name;mod.strength=0;bpy.context.view_layer.objects.active=ob
 while ob.modifiers.find(mod.name)>ob.modifiers.find(thickness):bpy.ops.object.modifier_move_up(modifier=mod.name)
 return mod
bm=local(shirt,'Opening local blouse clearance',.055,.020,'Fitted blouse physical thickness');bm.strength=.002
cm=local(cloth,'Opening paired pallu clearance',.075,.032,'Real fabric thickness and open hem')
rows=[]
for val in [.001,.002,.003,.004,-.001,-.002,-.003]:
 cm.strength=val;bpy.context.view_layer.update();a=audit();row={'pallu_offset_m':val,'skin_blouse':a['skin_blouse'],'skin_saree':a['skin_saree'],'saree_blouse':a['saree_blouse'],'full_actor':a['full_actor'],'elder_self':a['elder_self']};rows.append(row);print('PAIRED',row,flush=True)
 if not any(row[k]for k in ('skin_blouse','skin_saree','full_actor'))and row['saree_blouse']<=base['saree_blouse']+25:break
(P/'rest_paired_clearance_audit.json').write_text(json.dumps({'before':{k:base[k]for k in ('skin_blouse','skin_saree','saree_blouse','full_actor')},'trials':rows},indent=2))
if any(rows[-1][k]for k in ('skin_blouse','skin_saree','full_actor')) or rows[-1]['saree_blouse']>base['saree_blouse']+25:print('PAIRED_CLEARANCE_NOT_ACCEPTED',flush=True);raise SystemExit
s.render.use_sequencer=False;s.render.resolution_x=300;s.render.resolution_y=534;s.render.resolution_percentage=100;s.cycles.samples=8;s.cycles.use_denoising=False;s.render.image_settings.file_format='PNG';s.render.filepath=str(P/'Opening_Resting_Pose_Paired_Clearance.png')
bpy.ops.render.render(write_still=True);bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_Opening_Resting_Pose_Paired_Clearance.blend'))
