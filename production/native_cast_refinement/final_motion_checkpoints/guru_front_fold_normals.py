import bpy,sys
o=next(o for o in bpy.context.scene.objects if o.name.startswith('Guru • supported native dhoti front fold'));o.data.flip_normals();o.data.update()
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1],copy=True,compress=True)
