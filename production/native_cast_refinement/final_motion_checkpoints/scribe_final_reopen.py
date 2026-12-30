import bpy,numpy as np,sys,pathlib,json
from mathutils import Vector
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'))
from contact_helpers import geom,tree,selfpairs
s=bpy.context.scene
obs=[next(o for o in s.objects if not o.hide_render and k in o.name.lower())for k in ['connected cc0 body','continuous fitted torso','woven continuous sash','native coherent continuous bifurcating tailored dhoti']]
objs=[next(o for o in s.objects if not o.hide_render and k in o.name.lower())for k in ['supported vertical reference placket','scribe sewn hanging document pouch','scribe real folded satchel flap','supported pouch belt loop 0','supported pouch belt loop 1']]
rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();G=[geom(o)for o in obs+objs];T=[tree(v,fs)for v,fs,e in G];c={}
 for i,o in enumerate(objs):
  c[o.name]=[len(T[i+4].overlap(t))for t in T[:4]]+[len(selfpairs(T[i+4],[set(a)for a in G[i+4][1]]))]
 joins=[[len(T[i].overlap(T[k]))for k in (2,5)]for i in (7,8)]
 row={'frame':f,'contacts':c,'intended_loop_belt_pouch_joins':joins};rows.append(row);print(row,flush=True)
pathlib.Path(sys.argv[-1]).write_text(json.dumps(rows,indent=2))
