import bpy,json
from pathlib import Path
P=Path(__file__).resolve().parent;out={}
for objname,gname in [('Lakshmi connected fitted blouse','Opening local blouse clearance'),('Lakshmi continuous woven saree ribbon','Opening paired pallu clearance')]:
 o=bpy.data.objects[objname];g=o.vertex_groups[gname];m=o.modifiers[gname]
 out[objname]={'group':gname,'strength':m.strength,'weight':{str(v.index):float(w.weight)for v in o.data.vertices for w in v.groups if w.group==g.index},'insert_before':'Fitted blouse physical thickness'if 'blouse'in objname else 'Real fabric thickness and open hem','vertices':len(o.data.vertices)}
(P/'approved_static_clearance_weights.json').write_text(json.dumps(out,indent=2))
