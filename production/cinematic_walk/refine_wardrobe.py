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
pelvis=shirt.vertex_groups.get('Pelvis')
for v in shirt.data.vertices:
 x,y,z=v.co
 hem=1-sm((z-1.039)/.115)
 radial=Vector((x,y+.025,0))
 if radial.length>1e-8:radial.normalize()
 # A free fabric edge below the waistband, not a jagged body intersection.
 v.co+=radial*(.035*hem)
 v.co.z-=.022*hem
 if pelvis and hem>.001:
  weights=[(g.group,g.weight)for g in v.groups]
  for g,w in weights:
   if g!=pelvis.index:shirt.vertex_groups[g].add([v.index],w*(1-hem),'REPLACE')
  old=next((w for g,w in weights if g==pelvis.index),0.)
  pelvis.add([v.index],old+(1-old)*hem,'REPLACE')
shirt.data.update()
target=sys.argv[sys.argv.index('--')+1];bpy.ops.wm.save_as_mainfile(filepath=target,copy=True,compress=True)
