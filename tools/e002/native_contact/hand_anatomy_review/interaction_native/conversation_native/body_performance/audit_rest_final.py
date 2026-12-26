import bpy,json,math,numpy as np
from pathlib import Path
P=Path(__file__).resolve().parent;exec((P/'audit_body_v2.py').read_text().split('\nrows=[]')[0])
s.frame_set(15);bpy.context.view_layer.update();a=audit()
hero_names={g.index:g.name for g in hero.vertex_groups}
def hids(prefixes,threshold=.50):
 return [v.index for v in hero.data.vertices if any(hero_names[g.group].startswith(prefixes)and g.weight>threshold for g in v.groups)]
farids=hids(('FarHand','FarDigit'));legids=hids(('FarThigh','FarShin','Pelvis'));coreids=hids(('Chest','Pelvis','FarThigh','NearThigh','FarShin','NearShin'))
kv,kf=mesh(hero);hf=kf[np.all(np.isin(kf,farids),axis=1)];lf=kf[np.all(np.isin(kf,legids),axis=1)];cf=kf[np.all(np.isin(kf,coreids),axis=1)]
hb=bvh(kv,hf);lb=bvh(kv,lf);cb=bvh(kv,cf)
a.update({'hero_hand_to_core':len(hb.overlap(cb)),'hero_hand_to_far_leg':len(hb.overlap(lb)),'hero_hand_far_leg_min_gap_mm':1000*min(lb.find_nearest(kv[k].tolist())[3]for k in farids),'head_gap_mm':1000*(r.pose.bones['head'].head-r.pose.bones['neck'].tail).length,'source_frame':15})
(P/'rest_final_independent_audit.json').write_text(json.dumps(a,indent=2));print('FINAL_REST',a)
