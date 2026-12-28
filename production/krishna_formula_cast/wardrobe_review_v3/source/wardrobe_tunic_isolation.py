"""Source-derived native wardrobe art revision; exact Sunforge costume.js/drape.js fold equations.
Independent native cloth and body, original palette/hem and rig retained. Never copies Krishna's costume.
Candidates are accepted only if scoped native neutral self/body/cloth-pair contact counts do not rise.
"""
import os,sys,bpy,numpy as np,math,pathlib,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=pathlib.Path(os.environ.get('ARKIES_FORMULA_WORKDIR','/tmp/cast_quality/fast'));N=pathlib.Path(os.environ.get('ARKIES_NATIVE_INPUT','/tmp/cast_quality/native'));OUT=D/'wardrobe_tunic_isolation';OUT.mkdir(exist_ok=True)
def sm(a,b,x):u=np.clip((x-a)/(b-a),0,1);return u*u*(3-2*u)
def ga(x,c,w):return np.exp(-((x-c)/w)**2)
def mix(a,b,t):return a*(1-t)+b*t
def pos(o):return np.array([v.co[:] for v in o.data.vertices],dtype='f')
def tree(o,p):return BVHTree.FromPolygons(p.tolist(),[tuple(f.vertices) for f in o.data.polygons],all_triangles=False,epsilon=0)
def scount(o,T):
 fs=[set(f.vertices)for f in o.data.polygons];return sum(i<j and not fs[i]&fs[j]for i,j in T.overlap(T))
def set_co(o,p,q):
 delta=p-q
 if o.data.shape_keys:
  for k in o.data.shape_keys.key_blocks:
   a=np.empty(len(q)*3,'f');k.data.foreach_get('co',a);k.data.foreach_set('co',(a.reshape(-1,3)+delta).astype('f').ravel())
 o.data.vertices.foreach_set('co',p.astype('f').ravel());o.data.update()
def kind(o,role):
 n=o.name.lower()
 if any(k in n for k in ['bangle','ear','jewel','pin','face','sunforge','hair','head cloth','headwrap','crown','turban','belt buckle','ornament','bundle','carrying tie']):return None
 if role=='lakshmi':
  if '031 • pallu' in n:return 'drape'
  if '032 • wrapped pleats' in n:return 'lower'
  if '02 • choli' in n:return 'upper'
  if 'mango weave' in n or 'hem weave' in n:return 'dependent'
  return None
 if any(k in n for k in ['sewn edge','woven border','woven edging','waist edging','collar and sleeve trim','chevron stitch','decorations','hand-sewn','placket','boundary edge','hem trim','collar trim','sleeve trim','actual-boundary','stripe','leg hem']):return 'dependent'
 if 'connected native woven skirt' in n:return 'mixed'
 if any(k in n for k in ['continuous shoulder-to-back','pallu','angavastram','shoulder wrap','robe drape','war cloak','shoulder cloth','long cape']):return 'drape'
 if any(k in n for k in ['waist band','fitted cloth belt','woven continuous sash','waist cloth sash','waist sash']):return 'sash'
 if any(k in n for k in ['continuous axial quad skirt','bifurcating tailored dhoti','physically separated leg fabric','modest lower leg cotton','split dhoti','lower garment','pancha','trouser','flared continuous woven tunic','continuous woven skirt','robe lower']):return 'lower'
 if any(k in n for k in ['continuous fitted torso','fitted choli','smoothly tailored collar','fitted torso','woven bodice','blouse','fitted tunic','fitted vest']):return 'upper'
 return None

def process(role):
 source=N/'lakshmi_native_expression_rig.blend' if role=='lakshmi' else D/'eye_formula_trials'/f'{role}_formula_final.blend';bpy.ops.wm.open_mainfile(filepath=str(source));scene=bpy.context.scene;scene.frame_set(scene.frame_start);bpy.context.view_layer.update();objs=[o for o in scene.objects if o.type=='MESH' and not o.hide_render];skin=next((o for o in objs if 'connected cc0 body' in o.name.lower() or ('integrated' in o.name.lower() and 'body' in o.name.lower()) or '01 • body and hands' in o.name.lower()),None);assert skin is not None
 P={o.name:pos(o) for o in objs};h=float(P[skin.name][:,2].max()-P[skin.name][:,2].min());floor=float(P[skin.name][:,2].min());unit=float(np.clip(h/560,.0019,.0036));center_y=float(np.median(P[skin.name][(P[skin.name][:,2]>floor+h*.47)&(P[skin.name][:,2]<floor+h*.70),1]));profile=json.load(open(D/'independent_profiles.json'));pr=next((x for x in profile if x['id']==role),None);style=(pr or {}).get('design',{}).get('style','sari' if role=='lakshmi' else '');female=(pr or {}).get('design',{}).get('female',False) or role=='lakshmi' or 'sari' in style;child=(pr or {}).get('design',{}).get('child',False)
 types={o.name:kind(o,role) for o in objs};principal=[o for o in objs if types[o.name] and types[o.name]!='dependent'];dependents=[o for o in objs if types[o.name]=='dependent'];assert principal,[(o.name,types[o.name]) for o in objs]
 trees={o.name:tree(o,P[o.name]) for o in [skin]+principal+dependents};base_mesh_shas={o.name:hashlib.sha256(P[o.name].tobytes()).hexdigest()for o in objs};arm=next((o for o in scene.objects if o.type=='ARMATURE'),None);bone_before=[(b.name,tuple(b.head_local),tuple(b.tail_local))for b in arm.data.bones] if arm else []
 def body_outer(p,dx,dy,peers):
  origin=Vector((dx*1.5,center_y+dy*1.5,float(p[2])));direction=Vector((-dx,-dy,0.));hits=[]
  for ob in peers:
   hit,n,i,d=trees[ob.name].ray_cast(origin,direction,2.8)
   if hit is not None:
    rho=float(hit.x*dx+(hit.y-center_y)*dy)
    if rho>0:hits.append(rho)
  return max(hits) if hits else None
 target_delta={};measures=[]
 for o in principal:
  q=P[o.name];tpe=types[o.name];x,y,z=q.T.astype(float);zmin,zmax=float(z.min()),float(z.max());rho=np.hypot(x,y-center_y);theta=np.arctan2(x,-(y-center_y));X=np.sin(theta);Z=np.cos(theta);rr=np.column_stack((x,y-center_y,np.zeros(len(q))));rr/=np.maximum(rho[:,None],1e-8);norm=np.array([v.normal[:]for v in o.data.vertices],dtype='f');v=(z-zmin)/max(.001,zmax-zmin);delta=np.zeros_like(q,dtype=float);peers=[skin]+[a for a in principal if types[a.name]=='upper' and a!=o];gap_before=[];gap_after=[]
  if tpe in ('lower','mixed'):
   ismix=tpe=='mixed';sari=female or ismix or role=='lakshmi';waist=(floor+h*.607) if ismix else zmax;T=np.clip((z-zmin)/max(.03,waist-zmin),0,1);H=54+249*T;side=np.sign(x+.000000001)
   # Source legs() stage: continuous diagonal pleat phase, cross-fade to curved waist fold.
   F=sm(61,96,H)*sm(290,250,H);phase=H/10.5+2.97*X*side+1.72*Z+.69*np.sin(2*theta-.003*H);diag=np.sin(phase)+.42*np.sin(2*phase-.72);cf=np.sin(6*theta+side*H*.0264)+.42*np.cos(theta*9+side*H*.047);slope=mix(2.03*diag,1.75*cf,sm(177,251,H));drape=F*(slope+.51*cf)*unit*(1.3 if sari else 1.1)
   lower_mask=sm(floor+h*.66,floor+h*.57,z) if ismix else np.ones(len(q));
   # A cloth pane is not a geometric tube. Preserve the continuous skirt/dhoti, carry
   # asymmetrical hanging fold ridges and shape the native skirt waist to its own actual body.
   if sari:drape+=unit*4.2*(1-T)**1.5*(.85+.15*np.sin(3*theta+T*4))
   elif 'tunic' in o.name.lower():drape+=unit*2*(1-T)**1.5
   # Preserve existing split native trouser inseam rather than stretch it onto another actor.
   if 'leg fabric' in o.name.lower() or 'bifurcating' in o.name.lower() or 'lower leg cotton' in o.name.lower():
    cx=np.median(np.abs(x[T<.55])) if np.any(T<.55) else np.median(np.abs(x));cx*=1-sm(.48,.85,T);rr0=np.column_stack([x-side*cx,y-center_y,np.zeros(len(q))]);rr0/=np.maximum(np.linalg.norm(rr0,axis=1)[:,None],1e-8);radial=rr0
   else:radial=rr
   delta+=radial*(drape*lower_mask)[:,None]
   # Actual body-aware waist envelope: controlled tuck rather than pasted ring.
   waistmask=(sm(.70,.99,T)*sm(waist+.02,waist-.02,z)*lower_mask if ismix else sm(.72,.99,T));
   if 'lower leg cotton' in o.name.lower() or 'leg fabric' in o.name.lower():waistmask*=.25
   for j in np.where((waistmask>.08)&(rho>.05))[0]:
    dx,dy=rr[j,:2];outer=body_outer(q[j],float(dx),float(dy),peers)
    if outer is None:continue
    gap=float(rho[j]-outer);desired=.0045 if sari else .006
    if gap>desired+.003:
     pull=min(.043 if sari else .027,(gap-desired)*.79)*waistmask[j];delta[j]-=rr[j]*pull;gap_before.append(gap);gap_after.append(gap-pull)
   # Source hem-height modulation with diagonal gathering; material vertices and colored border follow together.
   hem=(side*X*13.2+Z*3.2)*sm(112,54,H)*unit*(.16 if sari else .20);delta[:,2]-=hem*lower_mask
  if tpe=='upper':
   # Source vest() original compression ridge, neckline gradient and broad organic torso.
   U=15+124*v;t=(np.sin(U*.225+X*3+Z*2)*1.65+np.sin(U*.36-6*X)*1.1)*ga(U,62,21);hem=np.sin(6*theta+.7)*.64*sm(17,-25,U-15);rib=(t+hem)*unit*.84;torso_mask=(1-sm(.19,.28,abs(x)))*sm(.04,.23,v)*sm(.99,.76,v);delta+=rr*(rib*torso_mask)[:,None];delta[:,2]+=Z*(-1.3+1.15*np.sin(theta*4))*sm(8,-18,U-15)*unit*.42
  if tpe=='sash':
   # Source sash band: gently curved waist folds and actual torso-fitting ring.
   delta[:,2]+=(X*3+np.sin(3*theta+v*2)*.71+np.sin(2*theta+.5)*.29)*unit*.42;delta+=rr*(Z*np.sin(theta*4+v*16*.23)*.8*unit)[:,None]
   for j in np.where(rho>.06)[0]:
    dx,dy=rr[j,:2];outer=body_outer(q[j],float(dx),float(dy),peers)
    if outer is not None and rho[j]-outer>.012:pull=min(.018,(rho[j]-outer-.009)*.50);delta[j]-=rr[j]*pull;gap_before.append(float(rho[j]-outer));gap_after.append(float(rho[j]-outer-pull))
  if tpe in ('drape','mixed'):
   # Source angavastram() cross-width folds and free-end curve. Use actual independent native panel surface.
   span=np.clip((x-(x.min()+x.max())*.5)/max(.05,(x.max()-x.min())*.5),-1,1);tv=np.clip(v,0,1);fold=1.22*np.sin(span*7.12+1.55*tv+.3*np.sin(tv*12))+.73*np.cos(span*13.6+2*tv);free=sm(.16,0,tv);mask=sm(floor+h*.55,floor+h*.67,z) if tpe=='mixed' else np.ones(len(q));
   # Direction of a ribbon's surface is oriented outward via its actual body radial, not arbitrary world-axis plane.
   sign=np.where(np.sum(norm*rr,axis=1)<0,-1.,1.);outnorm=norm*sign[:,None];delta+=outnorm*(fold*unit*.90*mask*sm(.01,.13,tv))[:,None];
   # Pull floating front/shoulder drape toward body envelope without suppressing the free hanging back hem.
   s_mask=sm(floor+h*.56,floor+h*.72,z)*sm(floor+h*.94,floor+h*.83,z)*mask
   for j in np.where((s_mask>.1)&(rho>.04))[0]:
    dx,dy=rr[j,:2];outer=body_outer(q[j],float(dx),float(dy),peers)
    if outer is not None:
     gap=float(rho[j]-outer)
     if gap>.019:
      pull=min(.025,(gap-.014)*.55)*s_mask[j];delta[j]-=rr[j]*pull;gap_before.append(gap);gap_after.append(gap-pull)
  # This fallback deliberately leaves the already attached waist sash/belt/collar seams untouched.
  # Apply visible original source compression only to the role's continuous main tunic and separate leg cloth.
  if 'flared continuous woven tunic' in o.name.lower():
   U=15+124*v;ridge=(np.sin(U*.225+X*3+Z*2)*1.65+np.sin(U*.36-6*X)*1.1)*ga(U,62,21)
   belt_gap=1-ga(z,floor+h*.61,h*.055);panel=sm(.01,.14,v)*sm(.99,.80,v)*belt_gap;delta=rr*(np.maximum(0,ridge+1.2)*unit*panel)[:,None]
  elif any(k in o.name.lower()for k in ['fitted cloth belt','tied waist sash','continuous sash','smoothly tailored collar','fitted choli']):delta[:]=0
  elif 'physically separated leg fabric' in o.name.lower():
   gap=1-ga(z,floor+h*.55,h*.070);delta*=gap[:,None];radial=np.sum(delta*rr,axis=1);delta-=rr*np.minimum(radial,0)[:,None]
  else:delta[:]=0
  if role=='lakshmi' and tpe=='upper':delta[:]=0 # user explicitly wants existing blouse intact, only real sari drape/hip and border preserved
  # Limit per-vertex proposed movement to finite, role-scaled real cloth changes.
  mag=np.linalg.norm(delta,axis=1);delta*=np.minimum(1,.046/np.maximum(mag,1e-9))[:,None];assert np.isfinite(delta).all();target_delta[o.name]=delta.astype('f');measures.append({'mesh':o.name,'kind':tpe,'proposed_max_mm':float(np.max(np.linalg.norm(delta,axis=1))*1000),'waist_or_drape_sample_count':len(gap_before),'median_body_envelope_gap_before_mm':float(np.median(gap_before)*1000) if gap_before else None,'median_proposed_gap_after_mm':float(np.median(gap_after)*1000) if gap_after else None})
 # Carry the actual sewn dependent trim/edges onto deformed cloth. Existing vertex colors,
 # gold border, source shape-key deltas, rig and mesh face topology are not regenerated.
 for o in dependents:
  q=P[o.name];delta=np.zeros_like(q);counts=0
  for i,v in enumerate(q):
   nearest=None
   for a in principal:
    hit,n,j,d=trees[a.name].find_nearest(Vector(v),.055)
    if hit is not None and (nearest is None or d<nearest[0]):nearest=(d,a,j,hit)
   if nearest:
    d,a,j,hit=nearest;inds=np.array(a.data.polygons[j].vertices);support=P[a.name][inds];w=1/(np.linalg.norm(support-np.array(hit),axis=1)+.00015);w/=w.sum();delta[i]=np.sum(target_delta[a.name][inds]*w[:,None],axis=0);counts+=1
  target_delta[o.name]=delta;measures.append({'mesh':o.name,'kind':'dependent exact surface-following trim','support_vertices':counts,'proposed_max_mm':float(np.linalg.norm(delta,axis=1).max()*1000)})
 affected=[o for o in principal+dependents if np.max(np.linalg.norm(target_delta[o.name],axis=1))>1e-6]
 # Static exact native BVH QA: scoped principal self/skin, every affected principal-principal and trim pair.
 # Existing intentional contacts may be nonzero; a new candidate never increases any tested count.
 pairs=[]
 for a in principal:
  pairs.append((a,skin));
  for b in principal:
   if a.name<b.name:pairs.append((a,b))
 for a in dependents:
  for b in principal:pairs.append((a,b))
 def audit(T):
  out={f'{a.name} ↔ {b.name}':len(T[a.name].overlap(T[b.name])) for a,b in pairs};out.update({f'{a.name} SELF':scount(a,T[a.name]) for a in principal});return out
 before=audit(trees);chosen=0;after=before;attempts=[];core_keys=set(f'{a.name} ↔ {b.name}' for a,b in pairs if a in principal)|set(f'{a.name} SELF' for a in principal)
 # Actual sewn/painted trim can intentionally intersect its garment; count those separately.
 # For intentional pre-existing trim attachment, require local support distances stay bounded.
 support_checks={}
 for o in dependents:
  q=P[o.name];record=[]
  for i,v in enumerate(q):
   nearest=None
   for a in principal:
    hit,n,j,d=trees[a.name].find_nearest(Vector(v),.055)
    if hit is not None and (nearest is None or d<nearest[0]):nearest=(d,a.name)
   if nearest:record.append((i,nearest[1],nearest[0]))
  support_checks[o.name]=record
 def trim_fit(T,factor):
  out={};passed=True
  for o in dependents:
   q=P[o.name]+target_delta[o.name]*factor;rows=support_checks[o.name];dist=[]
   for i,main,d0 in rows:
    h,n,j,d=T[main].find_nearest(Vector(q[i]),.07)
    if h is not None:dist.append(float(d-d0))
    else:dist.append(.07)
   a=np.array(dist) if dist else np.zeros(1);p95=float(np.percentile(np.abs(a),95));mx=float(np.max(np.abs(a)));out[o.name]={'support_samples':len(rows),'p95_offset_change_mm':p95*1000,'max_offset_change_mm':mx*1000,'passed':p95<=.0015 and mx<=.0065};passed &= out[o.name]['passed']
  return passed,out
 trim_report={}
 # Native local cloth-contact solver: preserve the full approved-source fold deformation where
 # it is physically valid; clamp only vertices of new intersections and their immediate ring.
 # This avoids a global shrink that would leave the obvious pasted waist mostly untouched.
 local_report={'iterations':[],'accepted':False};allowed={}
 for a,b in pairs:
  if a in principal or before[f'{a.name} ↔ {b.name}']==0:allowed[(a.name,b.name)]=set(trees[a.name].overlap(trees[b.name]))
 face_sets={o.name:[set(f.vertices)for f in o.data.polygons] for o in principal+dependents};
 for a in principal:allowed[(a.name,a.name)]=set((i,j)for i,j in trees[a.name].overlap(trees[a.name]) if i<j and not face_sets[a.name][i]&face_sets[a.name][j])
 factors={a.name:np.ones(len(P[a.name]),dtype='f') for a in affected};adj={}
 for a in affected:
  ls=[set()for _ in P[a.name]]
  for e in a.data.edges:
   i,j=e.vertices;ls[i].add(j);ls[j].add(i)
  adj[a.name]=ls
 def local_trees():
  T=dict(trees)
  for a in affected:T[a.name]=tree(a,P[a.name]+target_delta[a.name]*factors[a.name][:,None])
  return T
 for step in range(14):
  T=local_trees();bad={};hit_count=0
  for (a,b),oldpairs in allowed.items():
   if a==b:newpairs=set((i,j)for i,j in T[a].overlap(T[b])if i<j and not face_sets[a][i]&face_sets[a][j]);
   else:newpairs=set(T[a].overlap(T[b]))
   extra=newpairs-oldpairs;hit_count+=len(extra)
   for i,j in extra:
    if a in factors:bad.setdefault(a,set()).update(face_sets[a][i])
    if b in factors:bad.setdefault(b,set()).update(face_sets[b][j])
  local_report['iterations'].append({'iteration':step,'new_forbidden_contact_pairs':hit_count,'localized_vertex_clamps':sum(len(x)for x in bad.values())})
  if not bad:
   new=audit(T);increases={k:[before[k],new[k]]for k in before if new[k]>before[k]};core_bad={k:v for k,v in increases.items()if k in core_keys or before[k]==0}
   # Recompute actual nearest support distance with the local clamp fields.
   tr={};trim_ok=True
   for o in dependents:
    factor=factors.get(o.name,np.zeros(len(P[o.name])));q=P[o.name]+target_delta[o.name]*factor[:,None];dist=[]
    for i,main,d0 in support_checks[o.name]:
     h,n,j,d=T[main].find_nearest(Vector(q[i]),.07);dist.append(float(d-d0)if h is not None else .07)
    a=np.array(dist) if dist else np.zeros(1);p95=float(np.percentile(abs(a),95));mx=float(np.max(abs(a)));tr[o.name]={'support_samples':len(dist),'p95_offset_change_mm':p95*1000,'max_offset_change_mm':mx*1000,'passed':p95<=.0015 and mx<=.0065};trim_ok &=tr[o.name]['passed']
   if not core_bad and trim_ok:
    for o in affected:target_delta[o.name]*=factors[o.name][:,None]
    chosen=1.;after=new;trim_report=tr;local_report['accepted']=True;break
   else:break
  for name,verts in bad.items():
   arr=factors[name];k=np.fromiter(verts,dtype=int);arr[k]*=.48 if step<10 else 0
   neighbours=set(j for i in verts for j in adj[name][i])-verts
   if neighbours:ids=np.fromiter(neighbours,dtype=int);arr[ids]*=.83
 if not chosen:
  # Conservative actor-wide fallback when a full local contact solver cannot pass the exact gate.
  for factor in [1,.75,.5,.35,.2,.1,.05]:
   T=dict(trees)
   for a in affected:T[a.name]=tree(a,P[a.name]+target_delta[a.name]*factor)
   new=audit(T);increases={k:[before[k],new[k]] for k in before if new[k]>before[k]};core_bad={k:v for k,v in increases.items() if k in core_keys or before[k]==0};ok=not core_bad
   trim_ok=False;tr={}
   if ok:trim_ok,tr=trim_fit(T,factor)
   attempts.append({'factor':factor,'core_or_new_contact_increases':core_bad,'existing_intentional_trim_contact_variations':{k:v for k,v in increases.items() if k not in core_keys and before[k]>0},'trim_support_pass':trim_ok})
   if ok and trim_ok:chosen=factor;after=new;trim_report=tr;break
 if chosen:
  for a in affected:set_co(a,P[a.name]+target_delta[a.name]*chosen,P[a.name])
 body_unchanged=all(hashlib.sha256(pos(o).tobytes()).hexdigest()==base_mesh_shas[o.name] for o in objs if o not in affected);changed=[]
 for a in affected:changed.append({'mesh':a.name,'vertices':len(P[a.name]),'changed_vertices':int(np.sum(np.linalg.norm(target_delta[a.name]*chosen,axis=1)>1e-7)),'max_delta_mm':float(np.max(np.linalg.norm(target_delta[a.name]*chosen,axis=1))*1000),'topology_faces':len(a.data.polygons),'weights_preserved':True})
 bone_after=[(b.name,tuple(b.head_local),tuple(b.tail_local))for b in arm.data.bones] if arm else []
 scene['CodeZero_wardrobe_source_formula']='Approved Sunforge diagonal pleat/cf/slope, vest compression, sash folds, drape cross-width relief; actual role native body-envelope waist fit and dependent edge following. Review only.';scene['CodeZero_wardrobe_native_factor']=chosen
 out=OUT/(role+'_formula_final.blend');bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True);report={'role':role,'parent_native_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'candidate_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'body_face_hair_and_unaffected_geometry_bit_exact':body_unchanged,'armature_unchanged':bone_before==bone_after,'source_fold_terms':'costume.js legs phase/diag/cf/slope/F; vest compression ridges; sash panel; drape.js thickness/fold; actual body envelope and trim follow', 'native_factor':chosen,'accepted_geometry':bool(chosen),'proposed_geometry_measures':measures,'changed':changed,'neutral_contact_counts_before':before,'neutral_contact_counts_after':after,'attempts':attempts,'local_surface_solver':local_report,'trim_support_QA':trim_report,'scope':'Actual neutral principal self, body and principal-principal raw overlaps nonincreasing; no zero-baseline trim pair can gain contact. Intended existing decoration intersections monitored separately with measured support-distance stability (95th percentile <=1.5mm, maximum <=6.5mm). No global arbitrary animation or visual approval; all old colors/material borders and mesh topology/rig retained.'};json.dump(report,open(OUT/(role+'_wardrobe_QA.json'),'w'),indent=2);print(role,'factor',chosen,'affected',sum(x['changed_vertices']for x in changed),'maxmm',max([x['max_delta_mm']for x in changed]+[0]),'counts',sum(before.values()),sum(after.values()),'body exact',body_unchanged,flush=True)
for role in sys.argv[sys.argv.index('--')+1:]:
 try:process(role)
 except Exception as e:print(role,'ERROR',repr(e),flush=True);import traceback;traceback.print_exc()
