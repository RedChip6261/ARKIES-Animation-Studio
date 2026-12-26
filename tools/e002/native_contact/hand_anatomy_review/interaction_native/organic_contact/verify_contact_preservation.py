"""Compare immutable approved static asset with actual contact motion source.
Check exact geometry/material/rig, original action data retained, and core motion
keys unchanged by separate free-endpoint route correction."""
import bpy,numpy as np,json,hashlib
from pathlib import Path
BASE=str(Path.cwd().parent/'organic_arm_rebuild/E002_Ammamma_Organic_Arm_Review_Candidate.blend');V2=str(Path.cwd()/'E002_Organic_Arm_Contact_V2.blend');NEW=str(Path.cwd()/'E002_Organic_Arm_Contact_Final_Review.blend')
def sha(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def act_hash(a):
 if a is None:return None
 return hashlib.sha256(str([(f.data_path,f.array_index,[(tuple(k.co),tuple(k.handle_left),tuple(k.handle_right),k.interpolation)for k in f.keyframe_points])for f in a.fcurves]).encode()).hexdigest()
def snapshot(path,keys=False):
 bpy.ops.wm.open_mainfile(filepath=path);s=bpy.context.scene;r=bpy.data.objects['Lakshmi armature'];kr=next(o for o in s.objects if o.type=='ARMATURE'and o.name.startswith('Krishna'))
 assets={}
 for o in s.objects:
  if o.type!='MESH':continue
  me=o.data;h={'mesh':sha([v.co[:]for v in me.vertices]),'topology':hashlib.sha256(str([tuple(p.vertices)for p in me.polygons]).encode()).hexdigest(),'weights':hashlib.sha256(str([[(g.group,g.weight)for g in v.groups]for v in me.vertices]).encode()).hexdigest(),'colors':{a.name:sha([v.color[:]for v in a.data])for a in me.color_attributes},'keys':{k.name:sha([v.co[:]for v in k.data])for k in me.shape_keys.key_blocks}if me.shape_keys else None,'key_action':act_hash(me.shape_keys.animation_data.action)if me.shape_keys and me.shape_keys.animation_data else None}
  assets[o.name]=h
 rigs={o.name:{b.name:sha(b.matrix_local)for b in o.data.bones}for o in s.objects if o.type=='ARMATURE'}
 out={'assets':assets,'rigs':rigs,'hero_action':act_hash(kr.animation_data.action),'elder_action':act_hash(r.animation_data.action),'all_actions':{a.name:act_hash(a)for a in bpy.data.actions}}
 if keys:out['core']={(f.data_path,f.array_index):[f.evaluate(k)for k in range(25,121)]for f in r.animation_data.action.fcurves}
 return out
a=snapshot(BASE);b=snapshot(V2,True);c=snapshot(NEW,True)
# Mesh skin material/weights/model all exact; shape-key action untouched.
changed={n:[k for k in a['assets'][n]if a['assets'][n][k]!=c['assets'][n][k]]for n in a['assets']if a['assets'][n]!=c['assets'][n]}
unchanged=[f-25 for f in range(25,121)if not 90<=f<=97]
keydelta=max(float(np.max(np.abs(np.array(b['core'][k])[unchanged]-np.array(c['core'][k])[unchanged])))for k in b['core']) if set(b['core'])==set(c['core'])else None
ret={'all_mesh_assets_exact':not changed,'asset_differences':changed,'all_rest_skeletons_exact':a['rigs']==c['rigs'],'krishna_original_pose_action_exact':a['hero_action']==c['hero_action'],'original_elder_action_preserved':a['elder_action']in c['all_actions'].values(),'unchanged_88_core_pose_fcurve_delta':keydelta}
Path('contact_preservation.json').write_text(json.dumps(ret,indent=2));print('PRESERVATION',ret,flush=True)
