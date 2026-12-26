"""Source-only continuity patch: exact S1 corrected resting vessels, original shrine placement,
native opening pan portrait-to-Krishna. Does not approve any later physical contact."""
import bpy,math,json
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
P=Path(__file__).resolve().parent;s=bpy.context.scene;s.frame_set(1);bpy.context.view_layer.update()
cup=bpy.data.objects['Buttermilk cup'];pitcher=bpy.data.objects['Pouring pitcher'];milk=bpy.data.objects['Buttermilk inside cup'];old_pitch=pitcher.matrix_world.copy();parts=[bpy.data.objects.get(n)for n in ('Pitcher handle','Pitcher lip')]
relations={o.name:old_pitch.inverted()@o.matrix_world for o in parts if o}
for x in (cup,pitcher,milk,*parts):
 if x and x.animation_data:x.animation_data_clear()
def upright(o,loc):
 o.rotation_mode='QUATERNION';o.rotation_quaternion=Quaternion();o.location=loc
upright(cup,(.0675,-.61,.65270000696));upright(pitcher,(.2675,-.61,.65270000696));bpy.context.view_layer.update()
for o in parts:
 if o:o.matrix_world=pitcher.matrix_world@relations[o.name]
milk.parent=cup;milk.matrix_parent_inverse=Matrix.Identity(4);milk.location=(0,0,.059-.074835);milk.rotation_mode='QUATERNION';milk.rotation_quaternion=Quaternion();milk.scale=(.03706247/.04295447,.03706247/.04295447,1);milk.hide_render=False
root=bpy.data.objects['Scene2 father shrine frame pivot'];stay=bpy.data.objects['Portrait wooden rear stay'];stay.parent=root;A=Vector((0,.018,.23));B=Vector((0,.10,.01));stay.location=(A+B)*.5;stay.rotation_mode='QUATERNION';stay.rotation_quaternion=(A-B).to_track_quat('Z','Y');stay.dimensions=(.016,.018,(A-B).length)
# Native continuous opening pan (not hard jump) from exact portrait+diya to seated Krishna.
cam=s.camera
for dat in (cam,cam.data):
 a=dat.animation_data.action;a.use_fake_user=True;dat.animation_data.action=a.copy()
 for fc in dat.animation_data.action.fcurves:
  for pt in list(fc.keyframe_points):
   if pt.co.x<56:fc.keyframe_points.remove(pt,fast=True)
  fc.update()
T0=Vector((.49,-.52,.86));L0=T0+Vector((-.48,-.65,.14));T1=Vector((-.32,-.16,1.22));L1=T1+Vector((-.24,-1.18,.14))
for f in sorted(set(range(1,56,3))|{43,55}):
 t=(f-1)/24;u=max(0,min(1,(t-.60)/1.65));u=u*u*(3-2*u)
 target=T0.lerp(T1,u);loc=L0.lerp(L1,u)
 cam.location=loc;cam.rotation_mode='QUATERNION';cam.rotation_quaternion=(target-loc).to_track_quat('-Z','Y');cam.data.lens=45+7*u
 cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f);cam.data.keyframe_insert('lens',frame=f)
for dat in (cam,cam.data):
 for fc in dat.animation_data.action.fcurves:
  for p in fc.keyframe_points:
   if p.co.x<56:p.interpolation='LINEAR'
s['common_vessel_state']='From actual S1 source specialist accepted static thread prop correction: original stool top .6525; cup and pitcher upright .6527; milk parented cup plane .059 relative. Pickup/setdown unapproved.'
s.frame_set(1);bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_Scene2_Portrait_PropPan_CANDIDATE.blend'),compress=True)
(P/'scene2_prop_pan_receipt.json').write_text(json.dumps({'cup_xyz':list(cup.matrix_world.translation),'pitcher_xyz':list(pitcher.matrix_world.translation),'milk_parent':milk.parent.name,'milk_local_xyz':list(milk.location),'milk_scale':list(milk.scale),'opening_pan_frames':[1,55]},indent=2))
print('PROP_PAN_SAVED',flush=True)
