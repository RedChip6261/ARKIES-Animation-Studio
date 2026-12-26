import bpy,json,numpy as np
from pathlib import Path
P=Path(__file__).resolve().parent;exec((P/'audit_body_v2.py').read_text().split('\nrows=[]')[0])
hero_names={g.index:g.name for g in hero.vertex_groups}
def hids(prefixes,threshold=.50):
 return [v.index for v in hero.data.vertices if any(hero_names[g.group].startswith(prefixes)and g.weight>threshold for g in v.groups)]
farids=hids(('FarHand','FarDigit'));legids=hids(('FarThigh','FarShin','Pelvis'));coreids=hids(('Chest','Pelvis','FarThigh','NearThigh','FarShin','NearShin'))
def rest_audit():
 a=audit();kv,kf=mesh(hero);hf=kf[np.all(np.isin(kf,farids),axis=1)];lf=kf[np.all(np.isin(kf,legids),axis=1)];cf=kf[np.all(np.isin(kf,coreids),axis=1)]
 hb=bvh(kv,hf);lb=bvh(kv,lf);cb=bvh(kv,cf)
 a.update({'hero_hand_to_core':len(hb.overlap(cb)),'hero_hand_to_far_leg':len(hb.overlap(lb)),'hero_hand_far_leg_min_gap_mm':1000*min(lb.find_nearest(kv[k].tolist())[3]for k in farids),'head_gap_mm':1000*(r.pose.bones['head'].head-r.pose.bones['neck'].tail).length})
 return a
rows=[]
for f in [1,15,28,50,72,88,100,108,128,129,146,155,176,191,192,198,207,216]:
 s.frame_set(f);bpy.context.view_layer.update();a=rest_audit();rows.append({'frame':f,**a});print('OPEN_REPLAY',f,a['full_actor'],a['skin_blouse'],a['skin_saree'],a['hero_hand_to_core'],a['hero_hand_far_leg_min_gap_mm'],a['head_gap_mm'],a['saree_blouse'],flush=True)
(P/'opening_rest_motion_replay.json').write_text(json.dumps(rows,indent=2))
