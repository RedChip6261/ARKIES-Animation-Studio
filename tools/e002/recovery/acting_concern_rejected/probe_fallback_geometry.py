import sys, json, numpy as np
from pathlib import Path
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P));from concern_fallback_native import *
rows=[]
for ff in [28,43,64]:
 data=pose(ff);sv,sf,*_=evaluated(proxy);pv,pf,*_=evaluated(cloth);bv,bf,*_=evaluated(shirt);hv,hf,*_=evaluated(hero);vv,ff0,*_=evaluated(body);sb=bvh(sv,sf);pb=bvh(pv,pf);bb=bvh(bv,bf);hb=bvh(hv,hf);data.update({'shirt_skin':len(bb.overlap(sb)),'pallu_skin':len(pb.overlap(sb)),'shirt_hero':len(bb.overlap(hb)),'pallu_hero':len(pb.overlap(hb)),'actor':len(bvh(vv,ff0).overlap(hb)),'shirt_self_local':self_local(bv,bf),'pallu_old_local':self_local(pv,pf),'pallu_new_roi':self_local(pv,pf,center=np.array([-.026,-.161,.918]),r=.085),'layer_local':count_pairs(pv,pf,bb)[1],'layer_global':len(pb.overlap(bb))});rows.append(data);print('FALLBACK',data,flush=True);(P/'concern_fallback_geometry_probe.json').write_text(json.dumps(rows,indent=2))
