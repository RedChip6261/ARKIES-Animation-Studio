import bpy,numpy as np,sys,pathlib,json,hashlib
from mathutils import Vector
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'))
from contact_helpers import geom,tree,selfpairs
s=bpy.context.scene;dest=pathlib.Path(sys.argv[-1]);src=pathlib.Path(bpy.data.filepath)
obj=[o for o in s.objects if not o.hide_render and o.type=='MESH' and any(k in o.name.lower()for k in ['scribe sewn hanging document pouch','scribe real folded satchel flap','scribe real hanging pouch strap'])]
for o in obj:
 ids=list(range(len(o.data.vertices)));g=o.vertex_groups.get('pelvis')
 assert g
 for a in o.vertex_groups:a.remove(ids)
 g.add(ids,1.,'REPLACE')
# The thin diagonal document cord was meant to attach a prior crossbody object, not the actual waist pouch.
cord=next(o for o in s.objects if not o.hide_render and 'scribe document cord'in o.name.lower());cord.hide_render=True;cord.hide_viewport=True
body,top,belt,lower=[next(o for o in s.objects if not o.hide_render and k in o.name.lower())for k in ['connected cc0 body','continuous fitted torso','woven continuous sash','native coherent continuous bifurcating tailored dhoti']]
rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();G=[geom(o)for o in (body,top,belt,lower,*obj)];T=[tree(v,fs)for v,fs,e in G]
 row={'frame':f,'objects':{o.name:[len(T[i+4].overlap(t))for t in T[:4]]+[len(selfpairs(T[i+4],[set(a)for a in G[i+4][1]]))]for i,o in enumerate(obj)},'strap_belt_gap_mm':{o.name:float(min(T[2].find_nearest(Vector(v))[3]for v in G[i+4][0][::2])*1000) for i,o in enumerate(obj)if 'strap' in o.name.lower()}}
 rows.append(row);print(row,flush=True)
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
dest.with_suffix('.json').write_text(json.dumps({'source_sha':hashlib.sha256(src.read_bytes()).hexdigest(),'result_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'rows':rows},indent=2))
