"""Actual source geometry comparison: two rigs, neutral skin and posed actual source,
identical orthographic physical scale, both views. Never modifies production data.
"""
import bpy, math,sys,json,numpy as np,bmesh
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
S=bpy.context.scene
elder=bpy.data.objects['Lakshmi unique elderly female body'];er=bpy.data.objects['Lakshmi armature'];hero=next(o for o in S.objects if o.name.endswith('animated geometry'));hr=next(o for o in S.objects if o.type=='ARMATURE'and o.name.startswith('Krishna'))
def frame(r,sd,far=False):
 q=r.pose.bones
 if far: w=q[sd+'Hand'].head.copy();M=q[sd+'Digit2_0'].head.copy();I=q[sd+'Digit1_0'].head.copy();L=q[sd+'Digit4_0'].head.copy();E=q[sd+'Forearm'].head.copy();T=q[sd+'Digit0_2'].tail.copy();U=q[sd+'UpperArm'].head.copy()
 else:w=q[sd+'-hand'].head.copy();M=q[sd+'-finger-3-1'].head.copy();I=q[sd+'-finger-2-1'].head.copy();L=q[sd+'-finger-5-1'].head.copy();E=q[sd+'-forearm'].head.copy();T=q[sd+'-finger-1-3'].tail.copy();U=q[sd+'-upper_arm'].head.copy()
 Y=(M-w).normalized();X=I-L;X-=Y*X.dot(Y);X.normalize();Z=X.cross(Y).normalized();# anatomical projection: X toward thumb, Z dorsal, Y toward fingers
 if (T-w).dot(Z)>0:Z=-Z
 return w,X,Y,Z,E,U
def make(obj,r,sd,far,label,scene,source):
 dg=bpy.context.evaluated_depsgraph_get();ev=obj.evaluated_get(dg);m=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=dg)
 # True skin/arm geometry extracted for diagnostic display only.
 names={g.index:g.name for g in obj.vertex_groups}
 if far: tags=[sd+'UpperArm',sd+'Forearm',sd+'Hand',sd+'Digit']
 else:tags=[sd+'-upper_arm',sd+'-forearm',sd+'-hand',sd+'-finger-']
 keep=set()
 for v in obj.data.vertices:
  mass=sum(g.weight for g in v.groups if any(names[g.group].startswith(x)for x in tags))
  if mass>.22:keep.add(v.index)
 # Remove only other anatomy. Material and vertex attributes preserved.
 bm=bmesh.new();bm.from_mesh(m);bm.verts.ensure_lookup_table();remove=[v for v in bm.verts if v.index not in keep];bmesh.ops.delete(bm,geom=remove,context='VERTS');bm.to_mesh(m);bm.free();m.update()
 w,X,Y,Z,E,U=frame(r,sd,far)
 for v in m.vertices:
  p=ev.matrix_world@v.co-w;v.co=(p.dot(X),p.dot(Y),p.dot(Z))
 if X.cross(Y).dot(Z)<0:m.flip_normals()
 m.update();o=bpy.data.objects.new(label,m);scene.collection.objects.link(o)
 # Keep exact source mesh and materials, use identical actual mm scale.
 return o,{'palm_length_mm':(r.pose.bones[sd+'Digit2_0' if far else sd+'-finger-3-1'].head-w).length*1000,'forearm_length_mm':(w-E).length*1000,'upper_length_mm':(E-U).length*1000,'axis_wrist_flexion_deg':math.degrees((w-E).angle(Y)), 'bounds_mm':[list(x*1000 for x in (min(v.co[i]for v in m.vertices),max(v.co[i]for v in m.vertices)))for i in range(3)]}
def layout(scene):
 world=bpy.data.worlds.new('Neutral review world');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.13,.16,.19,1);world.node_tree.nodes['Background'].inputs[1].default_value=.18;scene.world=world
 scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=False;scene.render.resolution_x=360;scene.render.resolution_y=500;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='Standard';scene.view_settings.look='None';scene.view_settings.exposure=0
 camd=bpy.data.cameras.new('Matching orthographic camera');camd.type='ORTHO';camd.ortho_scale=.52;cam=bpy.data.objects.new('Matched same scale camera',camd);scene.collection.objects.link(cam);scene.camera=cam
 for n,pos,pwr,size in [('key',(0.8,.3,.8),35,1.0),('fill',(-.8,.05,-.65),20,1.1),('rim',(.2,-.5,-.8),18,.7)]:
  l=bpy.data.lights.new(n,'AREA');l.energy=pwr;l.shape='DISK';l.size=size;o=bpy.data.objects.new(n,l);scene.collection.objects.link(o);o.location=pos;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
 return cam
out={}
tag=sys.argv[-1] if '--' in sys.argv else 'initial'
for pose in (['flexed'] if 'flexonly' in tag else ['neutral','flexed']):
 if pose=='neutral':
  er.data.pose_position='REST';hr.data.pose_position='REST'
 else:
  er.data.pose_position='POSE';hr.data.pose_position='POSE';S.frame_set(82)
 bpy.context.view_layer.update()
 stage=bpy.data.scenes.new('Matched hand comparison '+pose);cam=layout(stage)
 for obj,r,sd,far,label in ([(elder,er,'l',False,'Ammamma')] if 'flexonly' in tag else [(elder,er,'l',False,'Ammamma'),(hero,hr,'Far',True,'Krishna')]):
  # Rest bone positions in pose bones not necessarily updated under REST;
  # temporarily use actual bone matrix when neutral, for correct canonical frame.
  if pose=='neutral':
   old=r.animation_data.action if r.animation_data else None
   if r.animation_data:r.animation_data.action=None
   bases={p.name:p.matrix_basis.copy()for p in r.pose.bones}
   r.data.pose_position='POSE'
   for p in r.pose.bones:p.matrix_basis=Matrix.Identity(4)
   bpy.context.view_layer.update()
  item,info=make(obj,r,sd,far,label,stage,S);out[pose+'_'+label]=info
  if pose=='neutral':
   for p in r.pose.bones:p.matrix_basis=bases[p.name]
   if r.animation_data:r.animation_data.action=old
   r.data.pose_position='REST';bpy.context.view_layer.update()
  for name,dir in [('dorsal',Vector((0,0,1))),('palmar',Vector((0,0,-1))),('side',Vector((1,0,0)))]:
   center=Vector((0,-.078,0));cam.location=center+dir*.90;up=Vector((0,1,0));right=up.cross(dir).normalized();cam.rotation_mode='QUATERNION';cam.rotation_quaternion=Matrix((right,up,dir)).transposed().to_quaternion()
   stage.render.filepath=str(Path.cwd()/(tag+'_'+pose+'_'+label+'_'+name+'.png'))
   bpy.context.window.scene=stage;bpy.ops.render.render(write_still=True);bpy.context.window.scene=S
  bpy.data.objects.remove(item,do_unlink=True)
Path(tag+'_dimensions.json').write_text(json.dumps(out,indent=2))
print('DIMENSIONS',json.dumps(out),flush=True)
