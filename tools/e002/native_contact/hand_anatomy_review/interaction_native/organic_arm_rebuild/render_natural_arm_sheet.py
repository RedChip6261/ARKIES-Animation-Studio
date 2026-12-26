"""True same-scale orthographic anatomy views, skin from existing meshes only.
Elder controlled neutral and gentle flexed poses. Krishna actual approved
rest/held pose shown for visual reference; no source or rig edited."""
import bpy,sys,math,json,numpy as np,bmesh
from mathutils import Vector,Matrix
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from static_natural_poses import controlled,capture,restore
S=bpy.context.scene;el=bpy.data.objects['Lakshmi unique elderly female body'];er=bpy.data.objects['Lakshmi armature'];hero=next(o for o in S.objects if o.name.endswith('animated geometry'));hr=next(o for o in S.objects if o.type=='ARMATURE'and o.name.startswith('Krishna'))
tag=sys.argv[-1];full=tag.startswith('candidate');extra='extra' in tag
# Actual Krishna skin components only, including repaired wrist join and all five fingers.
hero_keep=set(range(25505,26675))|set(range(28597,29703)) # exact unchanged Far arm skin component indices
def canonical(r,sd,far):
 p=r.pose.bones
 if far:W=p[sd+'Hand'].head.copy();E=p[sd+'Forearm'].head.copy();M=p[sd+'Digit2_0'].head.copy();I=p[sd+'Digit1_0'].head.copy();L=p[sd+'Digit4_0'].head.copy();T=p[sd+'Digit0_2'].tail.copy()
 else:W=p[sd+'-hand'].head.copy();E=p[sd+'-forearm'].head.copy();M=p[sd+'-finger-3-1'].head.copy();I=p[sd+'-finger-2-1'].head.copy();L=p[sd+'-finger-5-1'].head.copy();T=p[sd+'-finger-1-3'].tail.copy()
 Y=(W-E).normalized();X=I-L;X-=Y*X.dot(Y);X.normalize();Z=X.cross(Y).normalized()
 if(T-W).dot(Z)>0:Z=-Z
 return W,X,Y,Z
def extract(obj,stage,basis,keep=None):
 ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());m=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get());W,X,Y,Z=basis
 if keep is not None:
  bm=bmesh.new();bm.from_mesh(m);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index not in keep],context='VERTS');bm.to_mesh(m);bm.free()
 for v in m.vertices:
  q=ev.matrix_world@v.co-W;v.co=(q.dot(X),q.dot(Y),q.dot(Z))
 if X.cross(Y).dot(Z)<0:m.flip_normals()
 m.update();o=bpy.data.objects.new(obj.name+' research view',m);stage.collection.objects.link(o);return o
def setup(stage):
 stage.render.engine='CYCLES';stage.cycles.samples=24;stage.cycles.use_denoising=False;stage.render.resolution_x=360;stage.render.resolution_y=500;stage.render.resolution_percentage=100;stage.render.image_settings.file_format='PNG';stage.view_settings.view_transform='Standard';stage.view_settings.look='None'
 world=bpy.data.worlds.new('Matched neutral lighting');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.13,.16,.19,1);world.node_tree.nodes['Background'].inputs[1].default_value=.18;stage.world=world
 camd=bpy.data.cameras.new('Matched physical-scale camera');camd.type='ORTHO';cam=bpy.data.objects.new('Comparison camera',camd);stage.collection.objects.link(cam);stage.camera=cam
 for n,pos,p,size in [('Key',(.7,.3,.8),35,1.1),('Fill',(-.8,.05,-.65),22,1.1),('Rim',(.25,-.5,-.8),18,.85)]:
  l=bpy.data.lights.new(n,'AREA');l.energy=p;l.shape='DISK';l.size=size;o=bpy.data.objects.new(n,l);stage.collection.objects.link(o);o.location=pos;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
 return cam
stage=bpy.data.scenes.new('Human anatomical comparison');cam=setup(stage)
def render(name,dir,scale=.49,center=Vector((0,-.055,0))):
 cam.data.ortho_scale=scale;cam.location=center+dir*.9;up=Vector((0,1,0));right=up.cross(dir).normalized();cam.rotation_mode='QUATERNION';cam.rotation_quaternion=Matrix((right,up,dir)).transposed().to_quaternion();stage.render.filepath=str(Path.cwd()/(tag+'_'+name+'.png'));bpy.context.window.scene=stage;bpy.ops.render.render(write_still=True);bpy.context.window.scene=S
cap=capture(er);hc=capture(hr)
for pose in (['flexed'] if extra else ['neutral','flexed']):
 controlled(er,pose);bpy.context.view_layer.update();basis=canonical(er,'l',False)
 names={g.index:g.name for g in el.vertex_groups};tags=('l-upper_arm','l-forearm','l-hand','l-finger-')
 keep={v.index for v in el.data.vertices if sum(g.weight for g in v.groups if names[g.group].startswith(tags))>.25}
 skin=extract(el,stage,basis,keep)
 jewelry=[extract(o,stage,basis) for o in S.objects if o.name.startswith('l aged brass bangle')]
 # Real bare anatomy; bangles separately visible in full arm view.
 for o in jewelry:o.hide_render=True
 for name,ray in ([('oblique',Vector((.75,0,.66)).normalized())] if extra else [('dorsal',Vector((0,0,1))),('palmar',Vector((0,0,-1))),('side',Vector((1,0,0)))]):
  render(pose+'_Ammamma_'+name,ray)
  if full:render(pose+'_Ammamma_'+name+'_detail',ray,.34,Vector((0,.055,-.025)) if extra else Vector((0,.024,0)))
 if full and not extra:
  for o in jewelry:o.hide_render=False
  render(pose+'_Ammamma_bangles',Vector((.35,-.04,.94)).normalized())
 for o in [skin,*jewelry]:bpy.data.objects.remove(o,do_unlink=True)
 restore(er,cap)
 if full:
  # actual Krishna native rest and known approved held pose, same scale.
  if pose=='neutral':
   if hr.animation_data:hr.animation_data.action=None
   hr.data.pose_position='POSE'
   for p in hr.pose.bones:p.matrix_basis=Matrix.Identity(4)
  else:restore(hr,hc);S.frame_set(82)
  bpy.context.view_layer.update();basis=canonical(hr,'Far',True);h=extract(hero,stage,basis,hero_keep)
  for name,ray in ([('oblique',Vector((.75,0,.66)).normalized())] if extra else [('dorsal',Vector((0,0,1))),('palmar',Vector((0,0,-1))),('side',Vector((1,0,0)))]):render(pose+'_Krishna_'+name,ray)
  bpy.data.objects.remove(h,do_unlink=True);restore(hr,hc)
restore(er,cap);restore(hr,hc)
