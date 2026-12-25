"""Additional actual pose checks. Reject wall/occlusion-only camera positions."""
import bpy,math,sys,pathlib,json
from mathutils import Vector,Matrix
o=pathlib.Path(sys.argv[sys.argv.index('--')+1]);cut=int(sys.argv[sys.argv.index('--')+2]);wide='--wide-churn' in sys.argv
s=bpy.context.scene;f=max(1,s.frame_end//2);s.frame_set(f);bpy.context.view_layer.update()
col=next(c for c in bpy.data.collections if c.name.startswith('Independent Lakshmi'))
rig=next(a for a in col.objects if a.type=='ARMATURE')
body=next(a for a in col.objects if a.name.startswith('Lakshmi unique'))
dg=bpy.context.evaluated_depsgraph_get();ev=body.evaluated_get(dg);m=ev.to_mesh()
pts=[ev.matrix_world@v.co for v in m.vertices];ev.to_mesh_clear()
lo=Vector([min(v[i] for v in pts) for i in range(3)]);hi=Vector([max(v[i] for v in pts) for i in range(3)])
def joint(n):return rig.matrix_world@rig.pose.bones[n].head
target=(lo+hi)/2;camera=s.camera;old=camera.matrix_world.copy();ray=old.translation-target
actor_names={x.name for x in col.objects}
actor_names.update(x.name for x in s.objects if x.parent==rig or any(m.type=='ARMATURE' and m.object==rig for m in x.modifiers))
if cut==5 and not wide:
  wrist=joint('l-hand');elbow=joint('l-forearm')
  cup=s.objects.get('Buttermilk cup');pitcher=s.objects.get('Pouring pitcher');spout=s.objects.get('Pitcher lip')
  # Frame hand, ring and both receptacles. Actual targets not fabricated.
  cup_center=cup.matrix_world@Vector((0,0,.05))
  pitcher_center=pitcher.matrix_world@Vector((0,0,.105))
  target=(wrist+cup_center+pitcher_center)/3;ray=old.translation-target
  probes=[(wrist,actor_names,3),(elbow,actor_names,1),(cup_center,{'Buttermilk cup','Buttermilk inside cup'},4),(pitcher_center,{'Pouring pitcher','Pitcher handle','Pitcher lip'},4)]
  distance=max(1.05,1.8*max((wrist-cup_center).length,(elbow-cup_center).length));fov=40
elif cut==5 and wide:
  pot=s.objects.get('Traditional buttermilk churn');stand=s.objects.get('Churning low stone support');cup=s.objects.get('Buttermilk cup');pitcher=s.objects.get('Pouring pitcher')
  pot_mid=pot.matrix_world@Vector((0,0,.11));stand_mid=stand.matrix_world@Vector((0,0,.245));cup_mid=cup.matrix_world@Vector((0,0,.05));pitcher_mid=pitcher.matrix_world@Vector((0,0,.105))
  target=(target+pot_mid)/2;ray=old.translation-target
  probes=[(joint('head'),actor_names,2),(joint('pelvis'),actor_names,2),(pot_mid,{pot.name},4),(stand_mid,{stand.name},4),(cup_mid,{cup.name,'Buttermilk inside cup'},2),(pitcher_mid,{pitcher.name,'Pitcher handle','Pitcher lip'},2)]
  distance=2.6;fov=43
else:
  probes=[(joint('head'),actor_names,2),(joint('pelvis'),actor_names,3),(joint('l-hand'),actor_names,1),(joint('r-hand'),actor_names,1)]
  probes.append((Vector((target.x,target.y,lo.z+.20*(hi.z-lo.z))),actor_names,2))
  distance=max(2.35,(hi.z-lo.z)*1.9);fov=42
# Score real occlusion against unmodified staged geometry. Camera candidates
# must expose the evidence rather than point through a wall or mask a prop.
candidates=[]
for angle in (38,-38,52,-52,24,-24,70,-70,14,-14):
 direction=Matrix.Rotation(math.radians(angle),3,'Z')@ray
 direction.z=max(.12,direction.z*.5) if cut!=5 or wide else direction.z
 loc=target+direction.normalized()*distance;score=0;details=[]
 for point,names,weight in probes:
  delta=point-loc;hit,pt,n,i,obj,mat=s.ray_cast(dg,loc,delta.normalized(),distance=max(.001,delta.length+.02))
  visible=(not hit or (obj and obj.name in names))
  score+=weight*int(visible);details.append({'object':obj.name if hit and obj else None,'visible':bool(visible),'weight':weight})
 candidates.append((score,abs(angle),angle,loc,details))
score,_,angle,loc,details=max(candidates,key=lambda v:(v[0],-abs(v[1]-38)))
camera.animation_data_clear();camera.data.animation_data_clear();camera.location=loc;camera.rotation_mode='QUATERNION';camera.rotation_quaternion=(target-camera.location).to_track_quat('-Z','Y')
camera.data.sensor_fit='VERTICAL';camera.data.lens=camera.data.sensor_height/(2*math.tan(math.radians(fov/2)))
s.render.filepath=str(o/'alternate.png');bpy.ops.render.render(write_still=True)
total=sum(x[2] for x in probes)
(o/'alternate.json').write_text(json.dumps({'cut':cut,'local_frame':f,'purpose':'actual unmodified evaluated body, garment and wrist alternate camera','wide_churn':wide,'chosen_rotation_deg':angle,'visibility_score':score,'max_score':total,'visible_probes':details,'status':'all_probes_visible' if score==total else 'partial_visibility_needs_review','camera_matrix':[list(row) for row in camera.matrix_world],'no_actor_visibility_changes':True},indent=2)+'\n')
