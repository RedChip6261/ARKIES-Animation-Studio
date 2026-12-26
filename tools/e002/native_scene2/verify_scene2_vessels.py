import bpy,json,sys,numpy as np
from pathlib import Path
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'motion/pour_contact'));from vessel_pose import mesh,bvh
s=bpy.context.scene;s.frame_set(1);bpy.context.view_layer.update()
objs={k:bpy.data.objects[n]for k,n in {'cup':'Buttermilk cup','pitcher':'Pouring pitcher','milk':'Buttermilk inside cup','lip':'Pitcher lip','handle':'Pitcher handle','stool':'Buttermilk work stool','stand':'Scene2 heirloom portrait stand top','lamp':'Scene2 small clay diya'}.items()}
M={k:mesh(o)for k,o in objs.items()};B={k:bvh(*z)for k,z in M.items()};top=float(M['stool'][0][:,2].max());standtop=float(M['stand'][0][:,2].max())
row={'stool_top_z':top,'cup_base_support_mm':1000*(float(M['cup'][0][:,2].min())-top),'pitcher_base_support_mm':1000*(float(M['pitcher'][0][:,2].min())-top),'milk_span_mm':1000*float(np.ptp(M['milk'][0][:,2])),'cup_milk_pairs':len(B['cup'].overlap(B['milk'])),'cup_pitcher_pairs':len(B['cup'].overlap(B['pitcher'])),'cup_pitcher_lip_pairs':len(B['cup'].overlap(B['lip'])),'cup_pitcher_handle_pairs':len(B['cup'].overlap(B['handle'])),'lamp_base_support_mm':1000*(float(M['lamp'][0][:,2].min())-standtop)}
(P/'scene2_vessel_support_qa.json').write_text(json.dumps(row,indent=2));print('S2 VESSELS',row,flush=True)
