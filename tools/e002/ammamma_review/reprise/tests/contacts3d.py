"""Measure handoff and liquid clearance on the same layout used by the MP4."""
from pathlib import Path
import numpy as np,json
from handoff import handoff,CUP,K
from third import make,MILK
rows=[]
for f in range(2261,2401):
 s,p=handoff(f-1200)
 head=p[s[K]][:21861];cup=p[s[CUP]]
 assert np.isfinite(head).all() and np.isfinite(cup).all()
 z=float(head[:,2].min()-cup[:,2].max())
 mid=(cup.max(0)+cup.min(0))*.5
 radius=np.linalg.norm(cup-mid,axis=1).max()
 gap=float(np.linalg.norm(head-mid,axis=1).min()-radius)
 rows.append([f,round(z*1000,3),round(gap*1000,3)])
samples=[]
for f in (43,301,580,616,830,1100):
 s,p,c=make(f)
 mat=p[s[CUP]];m=p[s[MILK]]
 mid=(mat.max(0)+mat.min(0))*.5
 hand=p[s[K]][21861:29703]-mid
 near=hand[np.linalg.norm(hand[:,:2],axis=1)<.037]
 dz=near[:,2]-(m[0,2]-mid[2])
 samples.append(dict(frame=f+2400,vertices_tested=len(dz),nearest_abs_distance_to_milk_plane_mm=round(float(np.min(np.abs(dz))*1000),4)))
result=dict(frames=len(rows),columns=['frame','lowest_head_group_minus_highest_cup_mm','nearest_head_vertex_to_cup_bounding_sphere_mm'],lowest_vertical_gap=min(rows,key=lambda x:x[1]),smallest_sphere_gap=min(rows,key=lambda x:x[2]),table=rows,arm_and_hand_vertices_over_cup_circle=samples)
Path('qa/handoff.json').write_text(json.dumps(result))
print(result['frames'],result['lowest_vertical_gap'],result['smallest_sphere_gap'],min(i['nearest_abs_distance_to_milk_plane_mm']for i in samples))
