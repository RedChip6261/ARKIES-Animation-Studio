"""Exact original-sheet stature calibration from individually authored WIP references.
Uniform root transforms only; no generic head/body geometry replacement. Krishna/Shiva and held Lakshmi untouched.
Native source dimensions and role costume/rig/relative physique preserved, with actual measured stature after scaling.
"""
import bpy,sys,json,numpy as np,hashlib,pathlib
from mathutils import Vector
D=pathlib.Path('/tmp/cast_quality/fast');O=D/'identity_height_v1';O.mkdir(exist_ok=True);M=json.load(open(D/'original_sheets/CAST_REVIEW_MANIFEST.json'));profiles={r['id']:r['designProposal']for r in M['roles'] if r.get('designProposal')};profiles.update({z['id']:z for r in M['roles']for z in r.get('proposals',[])})
def verts(o):return np.array([o.matrix_world@v.co for v in o.data.vertices],dtype='f')
def measure(role,objs):
 q=[]
 for o in objs:
  n=o.name.lower()
  if role=='chinni' or ('body' in n and ('cc0'in n or 'integrated'in n))or role=='lakshmi'and ('01 • body'in n or '10 • sculpt'in n):q.append(verts(o))
 p=np.concatenate(q);return float(p[:,2].min()),float(p[:,2].max())
def main(r):
 if r in ('krishna','shiva','lakshmi'):return
 target=profiles[r]['cm']/100.;p=D/'wardrobe_v3'/f'{r}_formula_final.blend';j=D/'wardrobe_v3'/f'{r}_wardrobe_QA.json';
 if not p.exists() or not j.exists() or not json.load(open(j))['accepted_geometry']:p=D/'eye_formula_trials'/f'{r}_formula_final.blend'
 if r=='chinni':p=D/'refined/chinni_formula_refined.blend'
 bpy.ops.wm.open_mainfile(filepath=str(p));s=bpy.context.scene;bpy.context.view_layer.update();objs=[o for o in s.objects if o.type=='MESH' and not o.hide_render];mn,mx=measure(r,objs);height=mx-mn;factor=target/height
 if abs(height-target)<.005:print(r,'already within 5mm',height,target,flush=True);return
 roots=[o for o in s.objects if o.type in ('MESH','ARMATURE','EMPTY')and o.parent is None];orig={o.name:hashlib.sha256(np.array([v.co[:]for v in o.data.vertices],dtype='f').tobytes()).hexdigest() for o in objs};
 for o in roots:o.scale*=factor;o.location*=factor
 bpy.context.view_layer.update();lo,hi=measure(r,objs)
 for o in roots:o.location.z-=lo
 bpy.context.view_layer.update();lo,hi=measure(r,objs);assert abs((hi-lo)-target)<.0001,(r,hi-lo,target);unchanged=all(hashlib.sha256(np.array([v.co[:]for v in o.data.vertices],dtype='f').tobytes()).hexdigest()==orig[o.name]for o in objs);scene=s;scene['CodeZero_reference_stature']='Exact original WIP character sheet stature, role-owned model root scale; relative physique, native mesh and rig preserved.';out=O/(r+'_formula_final.blend');bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True);report={'role':r,'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'candidate_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'original_sheet_height_cm':target*100,'measured_height_before_cm':height*100,'measured_height_after_cm':(hi-lo)*100,'root_scale_factor':factor,'actual_all_local_mesh_geometry_unchanged':unchanged,'scope':'Actual stature matches original WIP sheet target; does not assert correct head/face/physique proportions or user approval.'};json.dump(report,open(O/(r+'_stature_QA.json'),'w'),indent=2);print(r,round(height*100,3),'->',round((hi-lo)*100,3),'mesh exact',unchanged,flush=True)
for r in sys.argv[sys.argv.index('--')+1:]:
 try:main(r)
 except Exception as e:print(r,'ERROR',repr(e),flush=True);import traceback;traceback.print_exc()
