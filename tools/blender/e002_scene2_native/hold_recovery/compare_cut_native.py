import numpy as np,json,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent
a,b=(json.loads((p/(n+'_Cut_Exact_World.json')).read_text())for n in ('S2','S3'))
def compare(A,B):
 A,B=np.array(A),np.array(B);R=A[:3,:3].T@B[:3,:3]
 return {'position_delta_mm':float(np.linalg.norm(A[:3,3]-B[:3,3])*1000),'angle_delta_deg':float(np.degrees(np.arccos(np.clip((np.trace(R)-1)/2,-1,1)))),'S2_world':A.tolist(),'S3_world':B.tolist()}
result={}
for k,x in a['objects'].items():
 if k not in b['objects']:result[k]={'missing_in_scene3':True};continue
 y=b['objects'][k];result[k]={'object':compare(x['world_matrix'],y['world_matrix'])}
 for n,M in x.get('bone_world',{}).items():
  if n in y.get('bone_world',{}):result[k][n]=compare(M,y['bone_world'][n])
cup='Buttermilk cup';hero=next(k for k in a['objects']if k.startswith('Krishna actual'))
A,B=(np.linalg.inv(np.array(q['objects'][hero]['bone_world']['FarHand']))@np.array(q['objects'][cup]['world_matrix'])for q in (a,b))
result['cup_relative_hero_farhand']=compare(A,B)
result['milk_z_span_m']={t:q['objects']['Buttermilk inside cup']['mesh_z_span']for t,q in [('S2',a),('S3',b)]}
result['acceptance']='RED, before merge: substantial elder/head pose discontinuity and failed visual opening framing. Exact S2 cut held source verified; S3 must match or introduce justified transition.'
result['actual_frames']={'S2':a['frame'],'S3':b['frame']}
result['cut_source_sha256']={n:hashlib.sha256((p/n).read_bytes()).hexdigest()for n in ('E002_S2_NoSip_Exact_Hold_18_137.blend','E002_S3_Kitchen_Layout_Candidate.blend')}
(p/'scene2_scene3_CUT_QA_RED.json').write_text(json.dumps(result,indent=2))
print(json.dumps({k:v for k,v in result.items()if k in ('cup_relative_hero_farhand','milk_z_span_m','cut_source_sha256')},indent=2))
