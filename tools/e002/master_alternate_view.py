"""Additional actual pose checks, not substituted for original camera frame."""
import bpy,math,sys,pathlib,json
from mathutils import Vector,Matrix
o=pathlib.Path(sys.argv[sys.argv.index('--')+1]);cut=int(sys.argv[sys.argv.index('--')+2])
s=bpy.context.scene; f=max(1,s.frame_end//2);s.frame_set(f)
bpy.context.view_layer.update()
col=next(c for c in bpy.data.collections if c.name.startswith('Independent Lakshmi'))
rig=next(a for a in col.objects if a.type=='ARMATURE')
body=next(a for a in col.objects if a.name.startswith('Lakshmi unique'))
dg=bpy.context.evaluated_depsgraph_get();ev=body.evaluated_get(dg);m=ev.to_mesh()
pts=[ev.matrix_world@v.co for v in m.vertices];ev.to_mesh_clear()
lo=Vector([min(v[i] for v in pts) for i in range(3)]);hi=Vector([max(v[i] for v in pts) for i in range(3)])
target=(lo+hi)/2
camera=s.camera;old=camera.matrix_world.copy();camera.animation_data_clear();camera.data.animation_data_clear()
ray=old.translation-target;ray=Matrix.Rotation(math.radians(38),3,'Z')@ray
if cut==5:
  # Whole proximal forearm and hand against actual ceramic (both ends).
  wrist=rig.matrix_world@rig.pose.bones['l-hand'].head
  elbow=rig.matrix_world@rig.pose.bones['l-forearm'].head
  target=.60*wrist+.40*elbow;distance=.85;fov=38
else:
  ray.z=max(.12,ray.z*.5)
  distance=max(2.35,(hi.z-lo.z)*1.9);fov=42
camera.location=target+ray.normalized()*distance;camera.rotation_mode='QUATERNION';camera.rotation_quaternion=(target-camera.location).to_track_quat('-Z','Y')
camera.data.sensor_fit='VERTICAL';camera.data.lens=camera.data.sensor_height/(2*math.tan(math.radians(fov/2)))
s.render.filepath=str(o/'alternate.png');bpy.ops.render.render(write_still=True)
(o/'alternate.json').write_text(json.dumps({'cut':cut,'local_frame':f,'purpose':'unmodified evaluated body, garment and wrist from alternate camera','camera_matrix':[list(row) for row in camera.matrix_world],'no_actor_visibility_changes':True},indent=2)+'\n')
