import bpy,numpy as np,sys,pathlib,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'))
from contact_helpers import geom,tree,selfpairs
s=bpy.context.scene
cloak=next(o for o in s.objects if not o.hide_render and 'native connected shoulder and long mantle'in o.name);h,r=[next(o for o in s.objects if not o.hide_render and 'Supported rear 'in o.name and k in o.name.lower())for k in ('coiffure','ribbon')];other=next(o for o in s.objects if not o.hide_render and o.name=='Wind headcloth trailing ribbon 1')
body=next(o for o in s.objects if 'connected cc0 body'in o.name.lower());top=next(o for o in s.objects if 'continuous fitted torso'in o.name.lower() and not o.hide_render)
rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();a=[geom(o)for o in (cloak,h,r,other,body,top)];t=[tree(v,fs)for v,fs,e in a]
 oldh=next(o for o in s.objects if o.hide_render and 'integrated rear coiffure'in o.name.lower() and 'supported' not in o.name.lower())
 oldr=next(o for o in s.objects if o.hide_render and o.name=='Wind headcloth trailing ribbon -1')
 # Evaluate actual archived sources despite render-hidden flag; inherited hair/ribbon contacts explicitly compared.
 old=[geom(o)for o in (oldh,oldr)];ot=[tree(v,fs)for v,fs,e in old]
 row={'frame':f,'new_cloak_contacts':[len(t[0].overlap(t[i]))for i in (1,2,3)],'new_hair_ribbon':[len(t[1].overlap(t[2])),len(t[1].overlap(t[3]))],'old_hair_ribbon':[len(ot[0].overlap(ot[1])),len(ot[0].overlap(t[3]))],'new_body_top':[len(t[i].overlap(t[j]))for i in (1,2)for j in (4,5)],'old_body_top':[len(ot[i].overlap(t[j]))for i in (0,1)for j in (4,5)],'new_self':[len(selfpairs(t[i],[set(x)for x in a[i][1]]))for i in (1,2)]}
 rows.append(row);print(row,flush=True)
pathlib.Path(sys.argv[-1]).write_text(json.dumps(rows,indent=2))
