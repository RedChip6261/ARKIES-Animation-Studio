"""Original approved thread checkpoint and assets remain intact across isolated vessel actions."""
import bpy,sys,hashlib,json,numpy as np
from pathlib import Path
SRC=str(Path('../organic_contact/E002_Organic_Arm_Contact_Final_Review.blend').resolve());target=str(Path(sys.argv[-1]).resolve())
def sha(a):return hashlib.sha256(np.asarray(a,dtype='<f4').tobytes()).hexdigest()
def act(a):return hashlib.sha256(str([(f.data_path,f.array_index,[(tuple(k.co),tuple(k.handle_left),tuple(k.handle_right),k.interpolation)for k in f.keyframe_points])for f in a.fcurves]).encode()).hexdigest()if a else None
def snap(path):
 bpy.ops.wm.open_mainfile(filepath=path);s=bpy.context.scene;assets={};rigs={};actions={a.name:act(a)for a in bpy.data.actions};old={}
 for o in s.objects:
  if o.type=='MESH':
   m=o.data;assets[o.name]={'vertices':sha([v.co[:]for v in m.vertices]),'topology':hashlib.sha256(str([tuple(p.vertices)for p in m.polygons]).encode()).hexdigest(),'weights':hashlib.sha256(str([[(g.group,g.weight)for g in v.groups]for v in m.vertices]).encode()).hexdigest(),'colors':{a.name:sha([a0.color[:]for a0 in a.data])for a in m.color_attributes},'keys':{k.name:sha([v.co[:]for v in k.data])for k in m.shape_keys.key_blocks}if m.shape_keys else None}
   if m.shape_keys and m.shape_keys.animation_data and m.shape_keys.animation_data.action:old['shape:'+o.name]=act(m.shape_keys.animation_data.action)
  elif o.type=='ARMATURE':
   rigs[o.name]={b.name:sha(b.matrix_local)for b in o.data.bones};old[o.name]=act(o.animation_data.action)if o.animation_data else None
 return assets,rigs,actions,old
A,R,T,O=snap(SRC);B,S,U,P=snap(target);diff={n:[k for k in A[n]if A[n][k]!=B.get(n,{}).get(k)]for n in A if A[n]!=B.get(n)};allowed={'Buttermilk inside cup':['keys']};unexpected={n:d for n,d in diff.items()if d!=allowed.get(n)};missing=[n for n,h in O.items()if h and h not in U.values()];out={'approved_source_sha256':hashlib.sha256(open(SRC,'rb').read()).hexdigest(),'target_sha256':hashlib.sha256(open(target,'rb').read()).hexdigest(),'all_original_mesh_asset_positions_topology_weights_colors_exact':not unexpected,'asset_diffs':diff,'unexpected_asset_diffs':unexpected,'rest_rigs_exact':R==S,'original_thread_actions_present':not missing,'missing_original_actions':missing,'new_meshes':sorted(set(B)-set(A))};json.dump(out,open(Path(target).stem+'_preservation.json','w'),indent=2);print(out,flush=True)
