import os
"""Source-derived independent cast sculpt study. Original profile and rig retained.
Original Gaussian sculpt structure from src/portrait.js and strand styling in src/groom.js.
No Krishna mesh is copied. All operations are bounded on each role's actual native geometry.
"""
import sys,bpy,numpy as np,json,math,hashlib,pathlib
from mathutils.bvhtree import BVHTree
from mathutils import Vector
D=pathlib.Path(os.environ.get('ARKIES_FORMULA_WORKDIR',str(pathlib.Path.cwd())));N=pathlib.Path(os.environ.get('ARKIES_NATIVE_INPUT',str(pathlib.Path.cwd()/'native_inputs')));O=D/'refined';O.mkdir(exist_ok=True)
# Individual age and facial profile, derived from source native dimensions, not another face.
# (jaw taper, eye width, eye vertical, relief strength, hair rib amplitude, waist fit)
P={'family_a':(.095,.15,.075,.80,.00075,.009),'family_b':(.045,.105,.035,.96,.00085,.008),'family_c':(.065,.105,.025,.85,.00060,.008),'family_d':(.075,.13,.10,.64,.00072,.004),
'ila':(.065,.12,.075,.80,.00065,.005),'mother':(.055,.13,.05,.8,.00065,.006),'sister':(.065,.12,.06,.75,.00065,.005),'healer':(.045,.095,.04,.75,.00065,.003),'elder':(.04,.055,-.02,.85,.0005,.003),'tata':(.045,.07,-.015,.75,.00055,.003),'vishakha':(.045,.095,.03,.85,.0007,.003)}
def ga(x,c,w):return np.exp(-((x-c)/w)**2)
def sm(a,b,x):
 u=np.clip((x-a)/(b-a),0,1);return u*u*(3-2*u)
def coords(o):return np.array([v.co[:] for v in o.data.vertices],dtype=np.float32)
def sha(a):return hashlib.sha256(np.asarray(a).tobytes()).hexdigest()
def set_co(o,p):o.data.vertices.foreach_set('co',np.asarray(p,dtype='f').ravel());o.data.update()
def mesh_tree(o,p):return BVHTree.FromPolygons(p.tolist(),[tuple(f.vertices) for f in o.data.polygons],all_triangles=False,epsilon=0)
def self_count(o,p):
 tr=mesh_tree(o,p);fs=[set(f.vertices) for f in o.data.polygons];return sum(i<j and not fs[i]&fs[j] for i,j in tr.overlap(tr))
def cross(a,ap,b,bp):return len(mesh_tree(a,ap).overlap(mesh_tree(b,bp)))

def process(role):
 path=N/(role+'_native_expression_rig.blend');bpy.ops.wm.open_mainfile(filepath=str(path));scene=bpy.context.scene;scene.frame_set(scene.frame_start);bpy.context.view_layer.update();objs=[o for o in scene.objects if o.type=='MESH' and not o.hide_render];skin=next((o for o in objs if ('integrated' in o.name.lower() and 'body' in o.name.lower()) or 'connected cc0 body' in o.name.lower()),None);eyes=[o for o in objs if 'eye, lids' in o.name.lower() or 'actual convex ocular globe' in o.name.lower()];adult=any('ocular globe' in o.name.lower() for o in eyes);
 if skin is None or len(eyes)!=2: print('skip incompatible native mesh',role,[(o.name,len(o.data.vertices)) for o in objs],flush=True);return
 old={o.name:coords(o) for o in objs};arm=next((o for o in scene.objects if o.type=='ARMATURE'),None);arm_before=[(b.name,tuple(b.head_local),tuple(b.tail_local)) for b in arm.data.bones] if arm else []
 body=old[skin.name];height=float(body[:,2].max()-body[:,2].min()); e=[old[o.name] for o in eyes];ec=np.array([(q.min(0)+q.max(0))/2 for q in e]);eye_abs=float(np.mean(abs(ec[:,0])));eye_y=float(np.mean(ec[:,1]));eye_z=float(np.mean(ec[:,2]));
 # Lock sculpt station to each measured socket, crown and neck; the original
 # Weave skull has 72 unit chin-to-crown, eye station at y=22.3.
 skull_top=float(body[:,2].max());scale=max(.0018,min(.0040,(skull_top-eye_z)/(62-22.3)));chin=eye_z-(22.3+10)*scale
 profile=next((z for z in json.load(open(D/'independent_profiles.json')) if z['id']==role),None);da=profile['design'] if profile else {};pa=profile['anatomy'] if profile else {}; age=pa.get('ageMarks',{}).get('skinSag',0);child=da.get('child',False);jawt=pa.get('skull',{}).get('jawWidthM',.12)/max(.01,pa.get('skull',{}).get('widthM',.15));default=(float(np.clip(.045+.14*(.85-jawt),.025,.09)),float(np.clip(.08+.10*(da.get('eye',1)-.9),.04,.15)),.065 if child else .025-.04*age,.70+.12*age,.0006+.00025*(1-age),.004);jaw,ex,ez,relief,hair,waist=P.get(role,default);note=[]
 def warp(p):
  x,y,z=p.T.astype(float);r=np.abs(x)/scale;v=(z-eye_z)/scale+22.3;front=sm(eye_y+.06,eye_y-.013,y);head=sm(chin-.025,chin+.007,z)*sm(skull_top+.028,skull_top-.003,z)
  # Same smooth continuous object-space Gaussian technique as Sunforge portrait.morph/sculpt.
  # Local changes below eyes taper the jaw without detaching the neck; old vs young roles have separate factors.
  X=x*(1-jaw*ga(v,2.0,13.0)*front*head)
  # Source sculpt terms: cheek mound, socket, ridge, mouth/chin support. Apply only a fractional degree, never replace the CC0 face.
  d=(.92*ga(r,17,8)*ga(v,16,4)-.94*ga(r,14,8.3)*ga(v,22.3,4.4)+.55*ga(v,28,2.5)*ga(r,12,9)+.72*ga(v,-4.6,2.8)*ga(r,0,7))*scale*relief*head*front
  Y=y-d
  # Fit slightly wider expressive sockets on independent anatomy; the same map moves skin and every facial feature/shape target together.
  s=np.where(x<0,-1.,1.);xc=s*eye_abs;mask=ga(abs(x),eye_abs,max(.018,eye_abs*.64))*ga(z,eye_z,.031)*front*head
  X+=ex*(x-xc)*mask
  Z=z+ez*(z-eye_z)*mask
  return np.column_stack([X,Y,Z]).astype('f')
 for o in objs:
  q=old[o.name];name=o.name.lower();p=q.copy()
  if o==skin or name.startswith('face') or adult and any(x in name for x in ('brow','ocular globe','eyelid','moustache','beard','sideburn','head cloth','crown','ear','tilak')):
   p=warp(q)
   if o.data.shape_keys:
    for sk in o.data.shape_keys.key_blocks:
     k=np.empty(len(q)*3,'f');sk.data.foreach_get('co',k);sk.data.foreach_set('co',warp(k.reshape(-1,3)).ravel())
   else:set_co(o,p)
   # Avoid possible stale data when writing shape Basis; explicit rest synchronization.
   set_co(o,p)
  if name.startswith('hair') or 'scalp groom' in name:
   # Actual lock/rib surface detail: source groom.js tuft brightness/curvature structure,
   # applied to this role's cap rather than a copy of the Krishna hair mesh.
   nrm=np.array([v.normal[:] for v in o.data.vertices],dtype='f');x,y,z=q.T;angle=np.arctan2(x,-y);t=(z-(skull_top-.18))/.18
   phase=angle*(11 if role in ('family_c','elder','tata') else 14)+2.4*t+0.65*np.sin(3*angle)
   gain=ga(t,.62,.60)*(.55+.45*np.sin(np.pi*np.clip(t,0,1)))
   amp=hair*gain*(.65*np.cos(phase)+.35*np.cos(phase*2+.7));p=q+nrm*amp[:,None];set_co(o,p)
  if name.startswith('hair') or 'scalp groom' in name or o==skin:
   # Original sculpt uses vertex tint for brow shadow, cheek accent and lock highlights.
   # Retain actual role color palette; low-amplitude, local variation only.
   a=o.data.color_attributes.get('ARKIES_sRGB') or o.data.color_attributes.get('ARKIES_tint') or o.data.color_attributes.get('ARKIESTint')
   if a and a.domain=='POINT':
    colors=np.empty(len(q)*4,'f');a.data.foreach_get('color_srgb',colors);colors=colors.reshape(-1,4);x,y,z=q.T
    if o==skin:
     r=np.abs(x)/scale;v=(z-eye_z)/scale+22.3;f=sm(eye_y+.06,eye_y-.013,y)*sm(chin-.005,chin+.015,z)
     factor=1-.048*ga(v,22,4)*ga(r,14,10)*f-.033*ga(v,10,1.5)*ga(r,0,6)*f+.035*ga(v,15.8,3.9)*ga(r,18,7)*f
    else:factor=1+.035*np.cos(phase)+.025*ga(t,.45,.2)
    colors[:,:3]=np.clip(colors[:,:3]*factor[:,None],0,1);a.data.foreach_set('color_srgb',colors.ravel())
  note.append({'mesh':o.name,'vertices':len(q),'max_delta_mm':float(np.linalg.norm(p-q,axis=1).max()*1000),'changed_vertices':int(np.count_nonzero(np.linalg.norm(p-q,axis=1)>1e-7)),'topology_count':len(o.data.polygons)})
 # Target only connected sari waist on the two background women. Original topology preserved.
 # Baseline vs new native BVH check. Reject any positive new count; no blind claim.
 garment_info=[]
 for o in objs:
  name=o.name.lower()
  if 'connected native woven skirt' not in name or role not in ('family_a','family_c','mother','sister','ila'):continue
  q=old[o.name];x,y,z=q.T;rad=np.hypot(x,y+.01);mask=ga(z,height*.594,height*.046)*sm(.12,.19,rad);mask*=sm(height*.48,height*.55,z)*sm(height*.68,height*.63,z);direction=np.column_stack([x,y+.01,np.zeros(len(q))]);direction/=np.maximum(np.linalg.norm(direction,axis=1)[:,None],1e-6)
  candidate=q-direction*(waist*mask[:,None]); peers=[skin]+[a for a in objs if 'fitted choli' in a.name.lower()];before={'self':self_count(o,q),**{a.name:cross(o,q,a,old[a.name]) for a in peers}};accepted=False
  for factor in [1,.5,.25]:
   pp=q+(candidate-q)*factor;after={'self':self_count(o,pp),**{a.name:cross(o,pp,a,coords(a)) for a in peers}}
   if all(after[k]<=before[k] for k in before):set_co(o,pp);accepted=True;break
  garment_info.append({'mesh':o.name,'before':before,'after':after,'accepted':accepted,'max_delta_mm':float(np.max(np.linalg.norm(pp-q,axis=1))*1000) if accepted else 0})
 bpy.context.view_layer.update()
 arm_after=[(b.name,tuple(b.head_local),tuple(b.tail_local)) for b in arm.data.bones] if arm else []
 # Check shape targets are retained and driven, with selected native evaluated samples.
 shape_report={}
 if arm:
  for key in [k for k in arm.keys() if k.startswith('facial_')]:
   arm[key]=0.0;arm.update_tag();bpy.context.view_layer.update()
  for key in [k for k in arm.keys() if k.startswith('facial_')]:
   arm[key]=1.;arm.update_tag();bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();maxdelta=0.
   for o in objs:
    if not o.data.shape_keys:continue
    ev=o.evaluated_get(dg);arr=np.array([v.co[:] for v in ev.data.vertices],dtype='f');maxdelta=max(maxdelta,float(np.linalg.norm(arr-coords(o),axis=1).max()))
   shape_report[key]=maxdelta;arm[key]=0.;arm.update_tag();bpy.context.view_layer.update()
 scene['CodeZero_formula']='Sunforge portrait Gaussian continuous warp + groom relief; independent native identity retained. Review candidate, not approved.'
 scene['CodeZero_original_source_sha256']=hashlib.sha256(path.read_bytes()).hexdigest();outfile=O/(role+'_formula_refined.blend');bpy.ops.wm.save_as_mainfile(filepath=str(outfile),compress=True);report={'role':role,'source_sha256':scene['CodeZero_original_source_sha256'],'candidate_sha256':hashlib.sha256(outfile.read_bytes()).hexdigest(),'native_armature_bones_unchanged':arm_before==arm_after,'geometry_changes':note,'garment_checks':garment_info,'shape_target_max_motion_m':shape_report,'scope':'Exact native actor sources, local source-derived face/strand sculpt, original armature, shape targets and faces retained; scoped neutral garment QA only. No artistic approval or full dynamic acceptance.'};json.dump(report,open(O/(role+'_QA.json'),'w'),indent=2);print(role,'saved',sum(x['changed_vertices'] for x in note),garment_info,shape_report,flush=True)

for role in sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['family_a','family_b','family_c','family_d']:
 try:process(role)
 except Exception as e:print(role,'ERROR',repr(e),flush=True);import traceback;traceback.print_exc()
