"""Native skeletal attachment correction and free jersey hem."""
import bpy,sys,math
from mathutils import Vector
s=bpy.context.scene;s.frame_set(1);bpy.context.view_layer.update();arm=next(o for o in s.objects if o.type=='ARMATURE')
# The supplied static cast source had rigid eyebrow/eye/top-lock groups
# attached to Pelvis. Preserve their exact reference pose while giving
# them the real Head transform through the entire animated sequence.
P=arm.pose.bones['Pelvis'].matrix@arm.data.bones['Pelvis'].matrix_local.inverted()
H=arm.pose.bones['Head'].matrix@arm.data.bones['Head'].matrix_local.inverted()
fixed=[]
for o in s.objects:
 if o.type!='MESH' or o.hide_render or len(o.vertex_groups)!=1 or o.vertex_groups[0].name!='Pelvis':continue
 if not any(n in o.name.lower()for n in ['surface fitted brow','scalp locks','source fitted']):continue
 to_arm=arm.matrix_world.inverted()@o.matrix_world
 conv=to_arm.inverted()@H.inverted()@P@to_arm
 for v in o.data.vertices:v.co=conv@v.co
 o.vertex_groups[0].name='Head';o.data.update();fixed.append(o.name)
print('Head-bound corrected overlays:',fixed,flush=True)
shirt=next(o for o in s.objects if o.type=='MESH' and 'smoothly tailored collar' in o.name.lower())
def sm(t):
 t=max(0,min(1,t));return t*t*(3-2*t)
for v in shirt.data.vertices:
 x,y,z=v.co
 # Add front/back ease and keep lateral sides near arms unchanged.
 hem=1-sm((z-1.036)/.105)
 center=1-sm((abs(x)-.09)/.08)
 v.co.y+=(.021*hem*center)*(1 if y>-.025 else -1)
shirt.data.update()
target=sys.argv[sys.argv.index('--')+1];bpy.ops.wm.save_as_mainfile(filepath=target,copy=True,compress=True)
