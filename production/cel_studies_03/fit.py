import bpy as b,os,sys,numpy as np
from mathutils.bvhtree import BVHTree
s=b.context.scene
o=next(o for o in s.objects if o.name.startswith('031'))
body=next(o for o in s.objects if o.name.startswith('01 '))
s.frame_set(1)
# Resolve tucked edge against the animated skin surface rather than translating the whole sash.
g=o.vertex_groups.new(name='Waist clearance')
ids=[v.index for v in o.data.vertices if .69<v.co.z<1.03 and v.co.x<.17 and v.co.y>-.025]
g.add(ids,1,'REPLACE')
mod=o.modifiers.new('Waist slide','SHRINKWRAP')
mod.target=body;mod.vertex_group=g.name;mod.wrap_method='NEAREST_SURFACEPOINT';mod.wrap_mode='OUTSIDE';mod.offset=.003
def measure():
 dg=b.context.evaluated_depsgraph_get()
 return len(BVHTree.FromObject(body,dg).overlap(BVHTree.FromObject(o,dg)))
for off in [.003,.006,.010]:
 mod.offset=off;b.context.view_layer.update()
 print('Hits',off,measure(),flush=True)
 if not measure():break
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('final/r3/lakshmi.blend'),compress=True,copy=True)
