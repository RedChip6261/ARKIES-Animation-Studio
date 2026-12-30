import bpy,numpy as np,sys,pathlib,json,hashlib
from mathutils import Vector
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'))
from contact_helpers import geom,tree
s=bpy.context.scene;dest=pathlib.Path(sys.argv[-1]);src=pathlib.Path(bpy.data.filepath)
obs=[next(o for o in s.objects if not o.hide_render and k in o.name.lower())for k in ('connected cc0 body','continuous fitted torso','native connected shoulder and long mantle')]
ds=[o for o in s.objects if not o.hide_render and 'preserved outer'in o.name]
cs=[o for o in s.objects if not o.hide_render and 'connected cloak woven toggle'in o.name]
s.frame_set(1);dg=bpy.context.evaluated_depsgraph_get();newmesh=[bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)for o in ds]
frames=[[]for o in ds];rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();D=[geom(o)for o in ds];T=[tree(v,fs)for o in obs for v,fs,e in [geom(o)]];C=[tree(v,fs)for o in cs for v,fs,e in [geom(o)]]
 # Seat the exact original ring/disc together onto woven hidden supports. Prefer no fabric penetration beyond deliberate toggle joining.
 best=None
 for shift in np.arange(0,.0221,.00075):
  VV=[v+[0,shift,0] for v,fs,e in D];TS=[tree(v,fs)for v,(_,fs,e)in zip(VV,D)]
  hits=[sum(len(t.overlap(o))for t in TS)for o in T];joins=[sum(len(t.overlap(o))for t in TS)for o in C]
  near=min(min(o.find_nearest(Vector(x))[3]for x in v[::8]) for v in VV for o in C)
  rank=(hits[0]+hits[1], 0 if sum(joins)>0 else 1, hits[2], -min(sum(joins),4), near, shift)
  if best is None or rank<best[0]:best=(rank,VV,hits,joins,shift,float(near*1000))
  if not sum(hits) and sum(joins)>0:break
 _,VV,hits,joins,shift,near=best
 for o,v in zip(frames,VV):o.append(v)
 rows.append({'frame':f,'shift_mm':shift*1000,'body_top_cloth':hits,'toggle_joins':joins,'min_toggle_gap_mm':near});print(rows[-1],flush=True)
for o in ds:o.hide_render=True;o.hide_viewport=True
for o,m,poses in zip(ds,newmesh,frames):
 m.vertices.foreach_set('co',poses[0].astype('f').ravel());m.update();p=bpy.data.objects.new(o.name.replace('preserved outer','supported outer'),m);s.collection.objects.link(p);p.shape_key_add(name='Basis')
 for f,v in enumerate(poses[1:],2):
  k=p.shape_key_add(name=f'Native supported emblem {f:03}');k.data.foreach_set('co',v.astype('f').ravel())
  for t,w in ((f-1,0.),(f,1.),(f+1,0.)):k.value=w;k.keyframe_insert(data_path='value',frame=t)
  k.value=0
 for fc in p.data.shape_keys.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
dest.with_suffix('.json').write_text(json.dumps({'source_sha':hashlib.sha256(src.read_bytes()).hexdigest(),'result_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'rows':rows},indent=2))
