import bpy,math,sys,pathlib
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(a[0]);out.mkdir(parents=True,exist_ok=True);s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=64;s.cycles.use_denoising=False;s.render.resolution_x=540;s.render.resolution_y=720;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
# Physically lit native scene review: broad golden key, neutral rim and cool reflected fill. No filtering of rendered source images.
s.world.use_nodes=True;bg=s.world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.18,.23,.32,1);bg.inputs['Strength'].default_value=.28
def area(name,loc,target,power,size,col):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=col;o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
area('Studio large warm key',(-.60,-.82,.88),(0,0,.22),9,.72,(1,.82,.62))
area('Studio soft reflected fill',(.58,-.50,.48),(0,0,.23),4,.65,(.76,.86,1))
area('Studio rim',(.18,.55,.65),(0,0,.25),7,.55,(1,.72,.48))
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.001));o=bpy.context.object;o.name='Review ground';m=bpy.data.materials.new('Warm sandstone stage');m.diffuse_color=(.32,.22,.16,1);o.data.materials.append(m)
cam=s.camera;cam.data.type='ORTHO';cam.data.ortho_scale=.60
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
for f in map(int,a[1:]):
 s.frame_set(f);bpy.context.view_layer.update();cam.location=(.48,-1.12,.38);cam.rotation_euler=(Vector((0,0,.22))-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(out/f'frame_{f:03d}.png');bpy.ops.render.render(write_still=True)
