"""Native Blender facial and continuity replay. Scope: facial motion, fixed arm chain,
speaker separation, unchanged source key data/rest joints. No all-episode Q/A claim."""
import bpy,sys,numpy as np,json,hashlib,math
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent))
from native_krishna import get_components
s=bpy.context.scene; hero=bpy.data.objects['E002 / 008 • animated geometry'];elder=bpy.data.objects['Lakshmi unique elderly female body'];hr=bpy.data.objects['Krishna actual source native rig'];er=bpy.data.objects['Lakshmi armature'];p=get_components(hero,'01 krishna / portrait');e=get_components(hero,'01 krishna / expression')
sk=hero.data.shape_keys.key_blocks; ek=elder.data.shape_keys.key_blocks; au=json.loads((P/'conversation_native_authoring.json').read_text());N=s.frame_end
def SHA(v):return hashlib.sha256(np.array(v,dtype='<f4').tobytes()).hexdigest()
def xyz(data):return [v.co[:]for v in data]
assert all(SHA(xyz(sk[k].data))==v for k,v in au['old_hero_keys'].items())
assert all(SHA(xyz(ek[k].data))==v for k,v in au['old_elder_keys'].items())
assert all(SHA(np.array(r.data.bones[n].matrix_local))==digest for r in (hr,er)for n,digest in au['rest_rig_hashes'][r.name].items())
def coords(obj):
 q=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());m=q.to_mesh();v=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get("co",v);q.to_mesh_clear();return v.reshape(-1,3)
def center_mesh(o):
 return sum((o.matrix_world@v.co for v in o.data.vertices),Vector((0,0,0)))/len(o.data.vertices)
def transform(r,name):return r.matrix_world@r.pose.bones[name].matrix@r.data.bones[name].matrix_local.inverted()
def deform_world(mat,arr):return np.array([tuple(mat@Vector(x))for x in arr])
src=np.array(xyz(sk['Basis'].data));M0=src[e[12]].copy(); E0=np.array(xyz(ek['Basis'].data))
# Actual known elder jaw key affected region only; evaluate oral shape range in head-rest coordinates.
jawdelta=np.array(xyz(ek['Measured jaw opening'].data))-E0
ej=np.where(np.linalg.norm(jawdelta,axis=1)>.0015)[0]
speechNames=['jaw','round','wide','close','dental']
elderNames=['Measured jaw opening','Rounded vowel mouth','Wide vowel mouth','Bilabial lip closure','Tongue/dental mouth']
rows=[];arm0=None
for f in range(1,N+1):
 s.frame_set(f)
 vv=coords(hero);ve=coords(elder);H=transform(hr,'Head');E=transform(er,'head')
 hlocal=deform_world(H.inverted(),vv[e[12]]);elocal=deform_world(E.inverted(),ve[ej])
 hmouth=float(np.ptp(hlocal[:,2])*1000);emov=float(np.max(np.linalg.norm(elocal-E0[ej],axis=1))*1000)
 hvals=[sk['D01_D02 • '+n].value for n in speechNames]; evals=[ek[n].value for n in elderNames]
 arms={r.name:{b.name: list(r.matrix_world@b.head) for b in r.pose.bones if (('arm' in b.name.lower() or 'hand' in b.name.lower() or 'digit' in b.name.lower() or 'finger' in b.name.lower() or 'foot' in b.name.lower()) and 'head' not in b.name.lower())}for r in(hr,er)}
 if arm0 is None:arm0=arms
 maxdrift=max(np.linalg.norm(np.array(arms[r][k])-np.array(arm0[r][k])) for r in arms for k in arms[r])*1000
 # All actual hand and foot coordinates remain fixed through this intentionally quiet face-only test.
 row=dict(frame=f,t=round((f-1)/24,6),hero_mouth_height_mm=round(hmouth,5),elder_mouth_motion_mm=round(emov,5),hero_speech=[round(x,5)for x in hvals],elder_speech=[round(x,5)for x in evals],hero_blink=round(sk['D01_D02 • blink'].value,5),elder_blink=round(ek['Natural eyelid blink'].value,5),arm_foot_max_drift_mm=round(float(maxdrift),6))
 rows.append(row)
 if f%24==0:print('AUDIT',f,'mouth',round(hmouth,2),round(emov,2),'armdrift',maxdrift,flush=True)
# The speaker curves remain zero when other speaks and outside exact audio intervals.
manifest=json.loads((P/'conversation_visemes.json').read_text());cues=manifest['cues'];bad=[]
for row in rows:
 t=row['t']
 for actor in ('hero','elder'):
  active=any(c['actor']==actor and c['start_review_s']-1e-6<=t<=c['end_review_s']+1e-6 for c in cues)
  if not active and max(row[actor+'_speech'])>1e-5:bad.append((row['frame'],actor))
assert not bad,bad
summary=dict(frame_count=len(rows),source_prior_key_data_match=True,source_rest_rig_match=True,
   hero_mouth_height_range_mm=[min(r['hero_mouth_height_mm']for r in rows),max(r['hero_mouth_height_mm']for r in rows)],
   elder_jaw_region_motion_range_mm=[min(r['elder_mouth_motion_mm']for r in rows),max(r['elder_mouth_motion_mm']for r in rows)],
   arm_foot_max_drift_mm=max(r['arm_foot_max_drift_mm']for r in rows),inactive_speaker_curve_leak_count=len(bad),scope='Native evaluated facial vertices/curves and fixed limb points, not comprehensive face-mesh self intersection or episode collision certification.')
(P/'conversation_replay_qa.json').write_text(json.dumps(dict(summary=summary,frames=rows),indent=2));print(json.dumps(summary,indent=2))
