import bpy,numpy as np,sys,pathlib,json
from mathutils import Vector
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'))
from contact_helpers import geom,tree,selfpairs
s=bpy.context.scene;o=next(o for o in s.objects if 'native connected shoulder and long mantle'in o.name and not o.hide_render)
others=[a for a in s.objects if a!=o and a.type=='MESH' and not a.hide_render and not any(k in a.name.lower() for k in ('floor','ground','backdrop','shadow','reference plane','connected cc0 body','continuous fitted torso','native coherent woven continuous sash','native coherent single lower robe'))]
rows=[]
for f in (1,13,25,37,49):
 s.frame_set(f);bpy.context.view_layer.update();v,fs,e=geom(o);t=tree(v,fs);contacts={};closures={}
 T=[]
 for a in others:
  q,g,_=geom(a)
  if not len(q)or np.any(q.max(0)<v.min(0))or np.any(q.min(0)>v.max(0)):continue
  tr=tree(q,g);c=len(t.overlap(tr))
  if c:contacts[a.name]=c
  if 'woven toggle'in a.name or 'preserved outer'in a.name or 'supported outer'in a.name:T.append((a.name,q,tr))
 for i,(na,q,tr)in enumerate(T):
  for nb,r,tt in T[i+1:]:
   if 'preserved outer' in na or 'preserved outer' in nb:
    closures[f'{na}|{nb}']={'overlap':len(tr.overlap(tt)),'min_gap_mm':float(min(tt.find_nearest(Vector(x))[3]for x in q[::2])*1000)}
 rows.append({'frame':f,'contacts':contacts,'closure_contacts':closures});print(rows[-1],flush=True)
pathlib.Path(sys.argv[-1]).write_text(json.dumps(rows,indent=2))
