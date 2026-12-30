import bpy,sys,pathlib
s=bpy.context.scene
m=bpy.data.materials['Guru reference • undyed handloom cotton']
for o in s.objects:
 if o.type=='MESH' and not o.hide_render and ('native coherent continuous bifurcating tailored dhoti' in o.name.lower() or 'natural gathered front dhoti tuck' in o.name.lower()):
  print(o.name,[x.name for x in o.data.materials])
  for i in range(len(o.data.materials)):o.data.materials[i]=m
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1],copy=True,compress=True)
