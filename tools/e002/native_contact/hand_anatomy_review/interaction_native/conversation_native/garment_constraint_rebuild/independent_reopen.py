import bpy,numpy as np,json,hashlib,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy import sparse
P=Path(__file__).resolve().parent
src=(P/'solve_garment.py').read_text();exec(src[:src.index('frame=int(')])
a=(P/'refine_residual_anchors.py').read_text();exec(a[a.index('def geom_audit'):a.index('logs=[]')])
def actor_fingerprint():
 out={}
 for o in (body,hero,proxy):
  v,f,*_=evaluated(o);out[o.name]={'coordinates_sha256':hashlib.sha256(v.tobytes()).hexdigest(),'triangles_sha256':hashlib.sha256(f.tobytes()).hexdigest(),'vertices':len(v)}
 for o in (x for x in s.objects if x.type=='ARMATURE'and x.name.startswith(('Lakshmi','Krishna'))):
  mat=np.array([np.array(b.matrix) for b in o.pose.bones],dtype=np.float64);out[o.name]={'pose_sha256':hashlib.sha256(mat.tobytes()).hexdigest(),'bone_count':len(mat)}
 return out
frames=[28,72,176];final={}
for f in frames:
 s.frame_set(f);bpy.context.view_layer.update();q=geom_audit();h=actor_fingerprint();final[str(f)]={'geometry':q,'actors':h};print('REOPEN',f,q,flush=True)
bpy.ops.wm.open_mainfile(filepath=str(P.parent/'body_performance/E002_Opening_Rest_Motion_Candidate.blend'))
exec(src[:src.index('frame=int(')])
original={}
for f in frames:
 s.frame_set(f);bpy.context.view_layer.update();h=actor_fingerprint();original[str(f)]=h
same={str(f):final[str(f)]['actors']==original[str(f)] for f in frames}
print('ACTUAL_BODY_HERO_PROXY_VALIDATED_IDENTICAL',same,flush=True)
(P/'independent_reopen_geometry.json').write_text(json.dumps({'final':final,'original':original,'actors_bit_identical':same},indent=2))
