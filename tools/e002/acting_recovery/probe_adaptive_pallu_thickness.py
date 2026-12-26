import bpy,numpy as np,json
from pathlib import Path
from scipy.spatial import cKDTree
P=Path(__file__).resolve().parent;exec((P/'coherent_solver_defs.py').read_text())
centers=[]
for frame in [36,40]:
 q=json.loads((P/f'body_self_classification_f{frame}.json').read_text())
 centers.extend(x['center']for x in q['details'])
s.frame_set(36);bpy.context.view_layer.update();base,*_=evaluated(cloth,0)
assert len(base)==len(cloth.data.vertices),(len(base),len(cloth.data.vertices))
d,_=cKDTree(np.array(centers)).query(base);w=np.clip((.045-d)/.026,0,1);w=w*w*(3-2*w)
g=cloth.vertex_groups.new(name='Local compressed pallu fold physical thickness');sol=cloth.modifiers[-1];assert sol.type=='SOLIDIFY';sol.vertex_group=g.name;sol.thickness_vertex_group=0.0
rows=[]
for ratio in [1.0,.70,.50,.35]:
 for i,a in enumerate(1-(1-ratio)*w):g.add([i],float(a),'REPLACE')
 for f in [36,40]:
  s.frame_set(f);bpy.context.view_layer.update();v,ff,*_=evaluated(cloth);pv,pf,*_=evaluated(proxy);bv,bf,*_=evaluated(shirt);hb,hf,*_=evaluated(hero);bb=bvh(v,ff);row={'frame':f,'ratio':ratio,'min_mm':2.3*float(np.min(1-(1-ratio)*w)),'pallu_skin':len(bb.overlap(bvh(pv,pf))),'pallu_hero':len(bb.overlap(bvh(hb,hf))),'old_local_self':self_local(v,ff),'new_roi_self':self_local(v,ff,center=np.array([-.026,-.161,.918]),r=.085),'layer_local':count_pairs(v,ff,bvh(bv,bf))[1],'layer_global':len(bb.overlap(bvh(bv,bf)))}
  print('THICKNESS',row,flush=True);rows.append(row)
 (P/'body_adaptive_thickness_probe.json').write_text(json.dumps(rows,indent=2))
 if all(x['pallu_skin']==x['pallu_hero']==x['old_local_self']==x['new_roi_self']==x['layer_local']==0 for x in rows[-2:]):
  s['REVIEW_SCOPE']='Local true compressed fold thickness body motion study; must audit every native frame again'
  bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_D01_Coupled_Body_AdaptiveThickness_Candidate.blend'),compress=True)
  print('THICKNESS_SCOPED_PASS',ratio,flush=True);break
