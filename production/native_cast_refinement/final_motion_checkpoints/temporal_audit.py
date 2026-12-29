import bpy,numpy as np,sys,pathlib,json
s=bpy.context.scene;a=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(a[0]);arm=next(o for o in s.objects if o.type=='ARMATURE');pelvis=arm.pose.bones['pelvis'];objs={o.get('coherent_role'):o for o in s.objects if o.get('coherent_role') and not o.hide_render}
def coords(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();v=np.array([ev.matrix_world@p.co for p in m.vertices]);ev.to_mesh_clear();return v
prev=None;rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();p=np.array(arm.matrix_world@pelvis.head);cur={k:coords(o)-p for k,o in objs.items()}
 if prev:
  d={k:np.linalg.norm(v-prev[k],axis=1)*1000 for k,v in cur.items()};r={'frame':f,'delta_mm':{k:{'mean':float(x.mean()),'p99':float(np.percentile(x,99)),'max':float(x.max())} for k,x in d.items()}};rows.append(r)
 prev=cur
out.write_text(json.dumps({'rows':rows,'scope':'actual pelvis-relative change between native gait poses'},indent=2))
