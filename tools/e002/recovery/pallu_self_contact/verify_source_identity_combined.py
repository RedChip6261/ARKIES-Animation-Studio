import bpy,numpy as np,json,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent;src=str(P.parent/'e002_acting_recovery/E002_D01_Face_RightArm_Coupled_4s_Candidate.blend');s=bpy.context.scene
objs=[o for o in s.objects if o.type in ('MESH','ARMATURE') and (o.name.startswith('Lakshmi') or o.name.startswith('Krishna') or o.name.endswith('animated geometry'))];mesh_objs=[o for o in objs if o.type=='MESH'];actions={}
for o in objs:
 for d in [o,o.data,getattr(o.data,'shape_keys',None)]:
  if d and d.animation_data and d.animation_data.action:actions[d.animation_data.action.name]=d.animation_data.action
mesh_names=sorted({o.data.name for o in mesh_objs});action_names=sorted(actions)
with bpy.data.libraries.load(src,link=False) as (a,b):
 b.meshes=[n for n in mesh_names if n in a.meshes];b.actions=[n for n in action_names if n in a.actions]
old_mesh={n:m for n,m in zip(mesh_names,b.meshes)};old_actions={n:m for n,m in zip(action_names,b.actions)}
def arr(m):return np.array([v.co[:] for v in m.vertices])
def keys(m):return {k.name:np.array([p.co[:]for p in k.data])for k in m.shape_keys.key_blocks}if m.shape_keys else {}
def curve(a):return [(f.data_path,f.array_index,[(tuple(k.co),tuple(k.handle_left),tuple(k.handle_right),k.interpolation)for k in f.keyframe_points])for f in a.fcurves]
rows=[]
for o in mesh_objs:
 m=o.data;b=old_mesh.get(m.name)
 if b is None:continue
 xyz=np.array_equal(arr(m),arr(b));poly=[tuple(p.vertices) for p in m.polygons]==[tuple(p.vertices)for p in b.polygons];a1=keys(m);a2=keys(b);samekeys=a1.keys()==a2.keys() and all(np.array_equal(a1[n],a2[n])for n in a1);rows.append({'object':o.name,'same_mesh_vertices':xyz,'same_polygon_topology':poly,'same_shape_keys':samekeys});assert xyz and poly and samekeys,o.name
ar=[]
for n,a in actions.items():
 old=old_actions.get(n)
 if old is None:continue
 same=curve(a)==curve(old);ar.append({'action':n,'same_fcurves_and_keyframes':same,'curves':len(a.fcurves)});assert same,n
(P/'source_identity_preservation_combined.json').write_text(json.dumps({'mesh_checks':rows,'action_checks':ar},indent=2));print('IDENTITY',len(rows),len(ar),'PASS',flush=True)
