"""Fallback exact-sheet trouser construction: an independent cloth shell from the owner's existing role-owned anatomical leg topology, not another character.
Use source Sunforge continuous diagonal pleat/eased compression formula, preserve natural crotch and exact native skin rig weights.
"""
import bpy,numpy as np,math,sys,json,pathlib,hashlib,collections
from mathutils.bvhtree import BVHTree
D=pathlib.Path('/tmp/cast_quality/fast');OUT=D/'reference_wardrobe';OUT.mkdir(exist_ok=True)
def sm(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def ga(x,c,w):return np.exp(-((x-c)/w)**2)
def rgb(s):s=s.lstrip('#');return np.array([int(s[i:i+2],16)/255 for i in (0,2,4)])
def main(role):
 p=D/'eye_formula_trials'/f'{role}_formula_final.blend';bpy.ops.wm.open_mainfile(filepath=str(p));s=bpy.context.scene;skin=next(o for o in s.objects if o.type=='MESH'and 'integrated' in o.name.lower()and 'body' in o.name.lower());arm=next(o for o in s.objects if o.type=='ARMATURE');objs=[o for o in s.objects if o.type=='MESH' and not o.hide_render];old=[o for o in objs if any(k in o.name.lower()for k in ('continuous axial quad skirt','modest lower leg cotton','fitted waist edging','fitted cloth belt'))];upper=next(o for o in objs if 'fitted choli' in o.name.lower());skirt=next(o for o in old if 'skirt' in o.name.lower());body=np.array([v.co[:]for v in skin.data.vertices],dtype='f');normal=np.array([v.normal[:]for v in skin.data.vertices],dtype='f');faces0=[tuple(f.vertices)for f in skin.data.polygons];T=BVHTree.FromPolygons(body.tolist(),faces0,all_triangles=False,epsilon=0);height=float(body[:,2].max()-body[:,2].min());floor=float(body[:,2].min());bottom=floor+height*.085;waist=float(max(v.co.z for v in skirt.data.vertices));unit=height/560;groupmap={g.index:g.name for g in skin.vertex_groups};pal=next(x['design']['colors']for x in json.load(open(D/'independent_profiles.json'))if x['id']==role);lower_color=rgb(pal[0]);upper_color=rgb(pal[1]);trim=rgb(pal[2]);
 # Actual anatomical candidate region: native own pelvis/thigh/shin, never arm/hand faces even at same height.
 permitted=np.array([sum(g.weight for g in v.groups if any(k in groupmap[g.group].lower()for k in ('pelvis','spine','thigh','shin','foot','leg','hip')))>.70 for v in skin.data.vertices]);faces=[]
 for f in faces0:
  ix=np.array(f);z=body[ix,2]
  if permitted[ix].all() and np.mean(z)>bottom and np.mean(z)<waist and np.all(abs(body[ix,0])<height*.22):faces.append(f)
 ix=sorted(set(v for f in faces for v in f));remap={j:i for i,j in enumerate(ix)};F=[tuple(remap[j]for j in f)for f in faces];q=body[ix];n=normal[ix];side=np.where(q[:,0]<0,-1,1);t=np.clip((q[:,2]-bottom)/(waist-bottom),0,1);H=54+249*t
 # Leg-axis center from real native rig joints; no guessed character height or clone.
 cx=np.zeros(len(q));cy=np.zeros(len(q));
 for ss,nm in [(-1,'r-'),(1,'l-')]:
  th=arm.data.bones[nm+'thigh'];sh=arm.data.bones[nm+'shin'];fo=arm.data.bones[nm+'foot'];z=q[:,2];j=np.where(side==ss)[0];a=np.clip((z[j]-fo.head_local.z)/(sh.head_local.z-fo.head_local.z),0,1);b=np.clip((z[j]-th.tail_local.z)/(th.head_local.z-th.tail_local.z),0,1);lc=np.array(fo.head_local)+(np.array(sh.head_local)-np.array(fo.head_local))*a[:,None];uc=np.array(th.tail_local)+(np.array(th.head_local)-np.array(th.tail_local))*b[:,None];blend=sm(sh.head_local.z-height*.05,sh.head_local.z+height*.05,z[j]);c=lc*(1-blend[:,None])+uc*blend[:,None];cx[j]=c[:,0]*(1-sm(.68,.97,t[j]));cy[j]=c[:,1]
 th=np.arctan2(q[:,0]-cx,-(q[:,1]-cy));X=np.sin(th);Z=np.cos(th);F0=sm(61,96,H)*sm(290,250,H);phase=H/10.5+2.97*X*side+1.72*Z+.69*np.sin(2*th-.003*H);diag=np.sin(phase)+.42*np.sin(2*phase-.72);cf=np.sin(6*th+side*H*.0264)+.42*np.cos(th*9+side*H*.047);slope=(1-sm(177,251,H))*2.03*diag+sm(177,251,H)*1.75*cf;drape=F0*(slope+.51*cf)*unit
 # Actual cloth shell topology retains the body's connected bifurcation. Ease the outer fabric and keep the actual inseam clearance narrow.
 inner=sm(.1,.0,np.abs(q[:,0]))*sm(.15,.8,-n[:,0]*side);sets=[set(f)for f in F];trials=[];selected=None
 for ease in [.018,.014,.010,.007,.005]:
  outward=(ease*(.75+.45*np.sin(math.pi*t))+drape)* (1-.82*inner);outward=np.maximum(.0018,outward);delta=n*outward[:,None];factors=np.ones(len(q));
  # Local clamp only failing native intersections; maintain bounded positive cloth standoff.
  for k in range(12):
   P=q+delta*factors[:,None];C=BVHTree.FromPolygons(P.tolist(),F,all_triangles=False,epsilon=0);cross=C.overlap(T);selfpairs=[(a,b)for a,b in C.overlap(C)if a<b and not sets[a]&sets[b]];bad=set()
   for a,b in cross:bad.update(sets[a])
   for a,b in selfpairs:bad.update(sets[a]);bad.update(sets[b])
   trials.append({'ease_mm':ease*1000,'iteration':k,'body_cross':len(cross),'self':len(selfpairs),'local_clamp_vertices':len(bad)})
   if not bad:selected=P;break
   ids=np.array(sorted(bad),dtype=int);factors[ids]=np.maximum(.18,factors[ids]*.58)
  if selected is not None:break
  print(role,'ease',ease,'end',trials[-1],flush=True)
 if selected is None:json.dump({'role':role,'accepted':False,'trials':trials},open(OUT/(role+'_shell_QA.json'),'w'),indent=2);return
 # One connected bifurcation and its actual open waist/ankle boundary loops, not loose floating panels.
 edgecounts=collections.Counter(tuple(sorted((f[j],f[(j+1)%len(f)])))for f in F for j in range(len(f)));boundary=[e for e,c in edgecounts.items()if c==1];adj=collections.defaultdict(set)
 for x,y in boundary:adj[x].add(y);adj[y].add(x)
 seen=set();loops=[]
 for j in adj:
  if j in seen:continue
  st=[j];seen.add(j);v=[]
  while st:
   i=st.pop();v.append(i)
   for n0 in adj[i]:
    if n0 not in seen:seen.add(n0);st.append(n0)
  loops.append(len(v))
 # Same actor's actual native weight support for each new fabric vertex, all weights unchanged from its source skin topology.
 m=bpy.data.meshes.new('Native continuous bifurcated source-pleat cloth shell');m.from_pydata(selected.tolist(),[],F);m.update();o=bpy.data.objects.new('Wardrobe • exact-sheet independent bifurcating trousers',m);s.collection.objects.link(o);m.materials.append(skirt.data.materials[0]);shade=(1+F0*(.068*np.minimum(slope,.21)+.016*cf-.13*ga(diag,-.99,.29)-.06*ga(cf,-1.1,.24)))*(1-.105*np.maximum(0,-X*side));C=np.tile(np.r_[lower_color,1.],(len(ix),1));C[:,:3]*=shade[:,None];C[(t<.055)&(t>.025),:3]=trim;C[:,:3]=np.clip(C[:,:3],0,1);col=m.color_attributes.new(name='ARKIES_sRGB',type='FLOAT_COLOR',domain='POINT');col.data.foreach_set('color_srgb',C.astype('f').ravel());
 for f in m.polygons:f.use_smooth=True
 groups={g.index:o.vertex_groups.new(name=g.name)for g in skin.vertex_groups};
 for i,k in enumerate(ix):
  for g in skin.data.vertices[k].groups:groups[g.group].add([i],g.weight,'REPLACE')
 o.parent=arm;md=o.modifiers.new('Exact same-role native cloth weights','ARMATURE');md.object=arm
 for z in old:z.hide_render=True;z.hide_viewport=True
 # Original character sheet has brown/green tunic and light/tan trousers; preserve actual authored identity and skin.
 c=upper.data.color_attributes.get('ARKIES_sRGB');a=np.empty(len(upper.data.vertices)*4,'f');c.data.foreach_get('color_srgb',a);a=a.reshape(-1,4);lum=np.mean(a[:,:3],axis=1);shade=np.clip(lum/max(.01,np.median(lum)),.72,1.24);a[:,:3]=np.clip(upper_color*shade[:,None],0,1);c.data.foreach_set('color_srgb',a.ravel());
 path=OUT/(role+'_formula_final.blend');bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True);report={'role':role,'accepted':True,'parent_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'candidate_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'actual_original_sheet_palette':pal,'native_trouser_vertices':len(ix),'native_trouser_faces':len(F),'boundary_loops':loops,'old_wrong_skirt_sections_retained_hidden':[x.name for x in old],'body_cross':0,'nonadjacent_self':0,'trials':trials,'scope':'Source-fold shell on own native body topology, exact own source vertex weights. Actual neutral skin/self clearance. Global motion and artistic approval pending.'};json.dump(report,open(OUT/(role+'_shell_QA.json'),'w'),indent=2);print(role,'ACCEPTED',len(ix),len(F),'boundary',loops,flush=True)
for r in sys.argv[sys.argv.index('--')+1:]:
 try:main(r)
 except Exception as e:print(r,'ERROR',repr(e),flush=True);import traceback;traceback.print_exc()
