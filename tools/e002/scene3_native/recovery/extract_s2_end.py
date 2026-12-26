import bpy as b,json
s=b.context.scene;s.frame_set(137);b.context.view_layer.update()
data={'rigs':{},'shape_keys':{},'cup':{}}
for rig in [o for o in s.objects if o.type=='ARMATURE']:
 data['rigs'][rig.name]={p.name:{'basis':[list(r) for r in p.matrix_basis], 'world':[list(r) for r in rig.matrix_world@p.matrix]} for p in rig.pose.bones}
for o in s.objects:
 if o.type=='MESH' and o.data.shape_keys:
  data['shape_keys'][o.name]={k.name:k.value for k in o.data.shape_keys.key_blocks if k.name!='Basis'}
for name in ['Buttermilk cup','Buttermilk inside cup']:
 o=b.data.objects[name];data['cup'][name]={'world':[list(r) for r in o.matrix_world],'basis':[list(r) for r in o.matrix_basis]}
with open('s2_terminal_state.json','w') as f:json.dump(data,f)
print(len(data['rigs']),len(data['shape_keys']))
