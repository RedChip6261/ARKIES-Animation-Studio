import bpy,numpy as np,sys,pathlib,json
from mathutils import Vector
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'))
from contact_helpers import geom,tree
s=bpy.context.scene;D=[o for o in s.objects if not o.hide_render and 'supported outer'in o.name];C=[o for o in s.objects if not o.hide_render and 'connected cloak woven toggle'in o.name];O=[next(o for o in s.objects if not o.hide_render and k in o.name.lower())for k in ['connected cc0 body','continuous fitted torso','native connected shoulder and long mantle']]
rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();ds=[geom(o)for o in D];dt=[tree(v,fs)for v,fs,e in ds];ct=[tree(v,fs)for o in C for v,fs,e in [geom(o)]];ot=[tree(v,fs)for o in O for v,fs,e in [geom(o)]]
 hits=[sum(len(t.overlap(o))for t in dt)for o in ot];joins=[sum(len(t.overlap(o))for t in dt)for o in ct];row={'frame':f,'body_top_cloth_join':hits,'woven_toggle_joins':joins};rows.append(row);print(row,flush=True)
pathlib.Path(sys.argv[-1]).write_text(json.dumps(rows,indent=2))
