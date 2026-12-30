import bpy,numpy as np,sys
s=bpy.context.scene;old=next(o for o in s.objects if o.hide_render and 'scribe real hanging pouch strap -1'in o.name.lower());print([(a.name,a.domain,a.data_type,len(a.data))for a in old.data.color_attributes]);a=old.data.color_attributes.get('ARKIESTint');assert a
p=np.empty(len(a.data)*4,np.float32);a.data.foreach_get('color',p);c=np.median(p.reshape(-1,4),axis=0);print('pigment',c)
for o in s.objects:
 if not o.hide_render and 'supported pouch belt loop'in o.name.lower():
  a=o.data.color_attributes.new(name='ARKIESTint',type='FLOAT_COLOR',domain='POINT');a.data.foreach_set('color',np.tile(c,(len(a.data),1)).astype('f').ravel());o.data.update()
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1],copy=True,compress=True)
