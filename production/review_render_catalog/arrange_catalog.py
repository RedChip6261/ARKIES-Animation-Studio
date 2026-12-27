import bpy,math
from mathutils import Vector
from pathlib import Path
S=bpy.context.scene
objs=sorted([o for o in bpy.data.objects if o.type=='MESH'],key=lambda o:o.name)
assert len(objs)==35
for i,o in enumerate(objs):
 o.hide_set(False);o.hide_render=False;o.location=((i%7)*2.2,0,(4-i//7)*2.3)
# gallery is strictly object transforms; underlying local meshes unchanged
bpy.ops.object.camera_add(location=(6.6,-24,5.6))
camera=bpy.context.object
camera.rotation_euler=(Vector((6.6,0,5.6))-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.type='ORTHO';camera.data.ortho_scale=16.2;S.camera=camera
S.render.engine='BLENDER_WORKBENCH';S.display.shading.light='STUDIO';S.display.shading.color_type='VERTEX';S.display.shading.show_shadows=True;S.display.shading.show_cavity=True;S.display.shading.cavity_type='BOTH';S.display.shading.background_type='WORLD'
S.world.color=(.12,.16,.20)
S.render.resolution_x=1600;S.render.resolution_y=1240;S.render.resolution_percentage=100
bpy.ops.object.select_all(action='DESELECT')
for scr in bpy.data.screens:
 for area in scr.areas:
  if area.type=='VIEW_3D':
   area.spaces.active.region_3d.view_perspective='CAMERA'
S['review_warning']='RED unapproved construction gallery; local meshes independent and preserved. No animation use. Select a role collection/object and isolate.'
S.render.image_settings.file_format='PNG'; S.render.filepath=str(Path('../delivery/Native_Draft_Gallery_Blender.png').resolve())
bpy.ops.wm.save_as_mainfile(filepath=str(Path('ARKIES_35_WIP_Construction_Meshes.blend').resolve()),compress=True)
bpy.ops.render.render(write_still=True)
print('gallery',len(objs),S.render.filepath)
