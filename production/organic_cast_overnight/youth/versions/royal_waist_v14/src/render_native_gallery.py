"""Actual direct Blender Workbench gallery of all ten separate saved native
character assets, preserving independent native collections and relative scale."""
import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
roles=['karthik','karthik_follower','student','competitor','boy','child','traveller','villager','attendant','messenger']
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene;scene.render.engine='BLENDER_WORKBENCH'
source=[]
for i,role in enumerate(roles):
 p=root/'output'/role/(role+'_studio_review.blend')
 if not p.exists():raise RuntimeError('missing actual integrated native '+role)
 with bpy.data.libraries.load(str(p),link=False)as(a,b):
  names=[x for x in a.collections if x.startswith(role+' | organic candidate')]
  if len(names)!=1:raise RuntimeError((role,names))
  b.collections=names
 collection=b.collections[0];scene.collection.children.link(collection)
 arms=[x for x in collection.objects if x.type=='ARMATURE'];assert len(arms)==1
 arm=arms[0];arm.animation_data.action=None
 for pb in arm.pose.bones:pb.rotation_mode='XYZ';pb.rotation_euler=(0,0,0)
 col=i%5;row=i//5
 # each row uses identical scale relative height. Top row shifted by 2.05m.
 arm.location=(col*1.05-2.10,0,2.05*(1-row))
 source.append({'role':role,'native_asset':p.name,'collection':collection.name,'bones':len(arm.data.bones),'objects':len(collection.objects),'offset_m':list(arm.location)})
scene.render.resolution_x=1800;scene.render.resolution_y=1450;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
scene.display.shading.color_type='VERTEX';scene.display.shading.light='STUDIO';scene.display.shading.show_shadows=True;scene.display.shading.show_cavity=True;scene.display.shading.cavity_type='BOTH';scene.display.shading.background_type='WORLD';scene.world.color=(.10,.10,.10)
bpy.ops.object.camera_add(location=(0,-9,1.93));cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=5.5;cam.rotation_euler=(Vector((0,0,1.93))-cam.location).to_track_quat('-Z','Y').to_euler();scene.camera=cam
scene.render.filepath=str(root/'delivery'/'ARKIES_Youth_Ten_Actual_Blender_Native_Gallery.png')
bpy.ops.render.render(write_still=True)
(root/'delivery'/'native_gallery_qa.json').write_text(json.dumps({'renderer':'Blender 4.3.2 Workbench, native integrated sources, 10 independently loaded assets','sources':source},indent=2))
print('gallery native verified',len(source),flush=True)
