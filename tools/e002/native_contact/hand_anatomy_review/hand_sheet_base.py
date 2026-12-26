import bpy,math,sys,json,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
s=bpy.context.scene;s.frame_set(1);bpy.context.view_layer.update();r=next(o for o in s.objects if o.type=='ARMATURE');body=next(o for o in s.objects if o.name.startswith('Lakshmi unique'));rig=r;rig.animation_data_clear()
for b in r.pose.bones:b.rotation_mode='QUATERNION';b.matrix_basis=Matrix.Identity(4)
if body.data.shape_keys:body.data.shape_keys.animation_data_clear();[setattr(k,'value',0) for k in body.data.shape_keys.key_blocks if k.name!='Basis']
col=next(c for c in s.collection.children if c.name.startswith('Independent Lakshmi'));keep={o.name for o in col.objects}
for o in s.objects:
 if o.type not in ('LIGHT','CAMERA') and o.name not in keep:o.hide_render=True
for o in list(s.objects):
 if o.type=='LIGHT':bpy.data.objects.remove(o,do_unlink=True)
B=r.data.bones;P=r.pose.bones;sd='l';W=B[sd+'-hand'].head_local.copy();M=B[sd+'-finger-3-1'].head_local.copy();I=B[sd+'-finger-2-1'].head_local.copy();Q=B[sd+'-finger-5-1'].head_local.copy();Y=(M-W).normalized();X=I-Q;X-=Y*X.dot(Y);X.normalize();Z=X.cross(Y).normalized();center=W+Y*.025
print('THUMB',float((B['l-finger-1-3'].tail_local-W).dot(Z)),'BASIS',list(X),list(Y),list(Z),flush=True)
s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.35,.43,.48,1);s.world.node_tree.nodes.get('Background').inputs[1].default_value=.55
def light(name,loc,energy,size,color):
 d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.size=size;d.color=color;o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(center-o.location).to_track_quat('-Z','Y').to_euler()
light('Hand sheet soft key',center+Z*1.0+X*.4-Y*.25,130,.7,(1,.84,.70));light('Hand sheet fill',center-Z*.8-X*.2,85,.6,(.75,.86,1));light('Hand sheet rim',center+Y*.65+X*.5,60,.6,(1,.92,.79))
cam=s.camera;cam.animation_data_clear();cam.data.animation_data_clear();cam.rotation_mode='QUATERNION';cam.data.type='ORTHO';cam.data.ortho_scale=.32;s.render.resolution_x=320;s.render.resolution_y=320;s.render.resolution_percentage=100;s.cycles.samples=8;s.cycles.use_denoising=False;s.render.image_settings.file_format='PNG'
s.view_layers[0].use_pass_normal=True;s.view_layers[0].use_pass_diffuse_color=True;s.use_nodes=True;n=s.node_tree.nodes;n.clear();l=s.node_tree.links;rl=n.new('CompositorNodeRLayers');b=n.new('CompositorNodeBilateralblur');b.iterations=2;b.sigma_color=.055;b.sigma_space=1.3;mix=n.new('CompositorNodeMixRGB');mix.inputs[0].default_value=.5;l.new(rl.outputs['Normal'],mix.inputs[1]);l.new(rl.outputs['DiffCol'],mix.inputs[2]);l.new(mix.outputs[0],b.inputs['Determinator']);l.new(rl.outputs['Image'],b.inputs['Image']);o=n.new('CompositorNodeComposite');l.new(b.outputs['Image'],o.inputs['Image'])
def camera(ray):
 cam.location=center+ray.normalized()*.8;direction=(center-cam.location).normalized();up=Y-direction*Y.dot(direction);up.normalize();right=direction.cross(up).normalized();basis=Matrix((right,up,-direction)).transposed();cam.rotation_quaternion=basis.to_quaternion()
def render(name,ray):
 camera(ray);s.render.filepath=str(Path.cwd()/f'{name}.png');bpy.context.view_layer.update();bpy.ops.render.render(write_still=True)
if __name__=='__main__':
 for name,ray in [('minusZ',-Z),('plusZ',Z),('side',X)]:render('baseline_'+name,ray)
