"""Tata Rudrayya independent native design candidate.
Official CC0 MakeHuman neutral topology + independent elderly-male morph targets.
No Krishna, Shiva, Lakshmi or legacy recolor mesh imported. Static design only.
"""
import bpy, math, json, hashlib, pathlib, collections
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=pathlib.Path(__file__).resolve().parent
S=D/'third_party'
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
verts=[]; groups={}; g='body'
for line in (S/'base.obj').read_text().splitlines():
 if line.startswith('v '): verts.append(Vector(tuple(map(float,line.split()[1:]))))
 elif line.startswith('g '):g=line[2:]
 elif line.startswith('f '):groups.setdefault(g,[]).append(tuple(int(a.split('/')[0])-1 for a in line.split()[1:]))
base=[p.copy() for p in verts]
# CC0 authored elderly male target mix. Technical target filenames describe source asset
# only; this is a fictional South Indian individual, not a demographic caricature.
WEIGHTS={'asian-male-old.target':.55,'caucasian-male-old.target':.30,'african-male-old.target':.15}
for fname,w in WEIGHTS.items():
 for line in (S/fname).read_text().splitlines():
  if line.startswith('#') or not line.strip():continue
  idx,x,y,z=line.split();verts[int(idx)]+=Vector((float(x),float(y),float(z)))*w
indices=sorted({i for f in groups['body'] for i in f})
ymin=min(verts[i].y for i in indices);ymax=max(verts[i].y for i in indices);scale=1.60/(ymax-ymin)
def centre(group):
 ids={i for f in groups[group] for i in f}
 return sum((verts[i] for i in ids),Vector())/len(ids)
shoulders={s:centre('joint-'+('l' if s==1 else 'r')+'-shoulder') for s in [-1,1]}
elbows={s:centre('joint-'+('l' if s==1 else 'r')+'-elbow') for s in [-1,1]}
def sm(a,b,x):
 t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def bell(x,m,r):return math.exp(-((x-m)/r)**2)
def to_body(p):
 return Vector((p.x*scale,-p.z*scale,(p.y-ymin)*scale))
coords=[]
for i,p0 in enumerate(verts):
 p=p0.copy(); side=1 if p.x>=0 else -1
 # independently shape narrower older waist/shoulders; preserve anatomically connected skin.
 mid=bell(p.y,1.4,2.0); p.x*=1-.035*mid
 # relax the original A-pose by a modest 18° around each actual shoulder,
 # with a smooth shoulder skin mask, not disconnected arm parts.
 sh=shoulders[side];e=elbows[side]; axis=e-sh
 t=(p-sh).dot(axis)/axis.length_squared
 w=sm(.02,.33,t)*sm(1.38,2.15,abs(p.x))*sm(.65,1.1,p.y) if p.y<6.0 else 0
 angle=-side*math.radians(18)*w
 dx,dy=p.x-sh.x,p.y-sh.y
 p.x=sh.x+math.cos(angle)*dx-math.sin(angle)*dy
 p.y=sh.y+math.sin(angle)*dx+math.cos(angle)*dy
 # mild elder stoop in pelvis-to-head continuum; foot locations unaffected.
 co=to_body(p); u=sm(.82,1.42,co.z);co.y-=.030*u;co.z-=.012*u
 # distinct stylized elder face: connected cheek/jaw/upper head, not youth with beard.
 front=sm(.045,.095,-co.y)*sm(1.35,1.40,co.z)*(1-sm(1.50,1.55,co.z))
 eyezone=bell(abs(co.x),.031,.023)*bell(co.z,1.485,.022)
 nosezone=bell(co.x,0,.018)*bell(co.z,1.455,.027)
 cheek=bell(abs(co.x),.048,.033)*bell(co.z,1.447,.038)
 jaw=bell(abs(co.x),.046,.028)*bell(co.z,1.409,.025)
 protect=1-.85*eyezone
 co.x+=math.copysign(.003*cheek-.002*jaw,co.x)*front*protect
 co.y+=.0042*nosezone*front*protect-.0030*cheek*front*protect
 coords.append(co)
def mat(n,rgb,rough=.75):
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*rgb,1)
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*rgb,1);bs.inputs['Roughness'].default_value=rough;bs.inputs['Specular IOR Level'].default_value=.20
 return m
skin=mat('Tata • warm weathered matte skin',(.30,.139,.067))
shadows=mat('Tata • crease shade',(.135,.059,.027))
white=mat('Tata • ivory worn cotton',(.56,.51,.41))
ivory=[mat('Tata • dhoti pleat tone '+str(i),c) for i,c in enumerate([(.56,.51,.41),(.46,.417,.34),(.64,.59,.48)])]
border=mat('Tata • faded stitched brass/tan edge',(.31,.26,.15))
blue=[mat('Tata • slate shoulder cloth '+str(i),c) for i,c in enumerate([(.095,.18,.24),(.075,.14,.19),(.13,.22,.27)])]
silver=[mat('Tata • salt pepper hair '+str(i),c) for i,c in enumerate([(.085,.085,.080),(.16,.155,.145),(.27,.257,.235),(.39,.37,.34)])]
sclera=mat('Tata • warm ivory sclera',(.78,.76,.68),.42)
eye_m=[mat('Tata • iris edge',(.032,.016,.008)),mat('Tata • amber brown iris',(.136,.054,.016)),mat('Tata • iris fibre',(.22,.09,.024)),mat('Tata • pupil',(.008,.005,.004)),mat('Tata • catchlight',(.9,.85,.70),.25)]
def mesh(name,vs,fs,mats,ids=None):
 me=bpy.data.meshes.new(name);me.from_pydata([tuple(v) for v in vs],[],fs);me.update()
 for m in mats:me.materials.append(m)
 for j,p in enumerate(me.polygons):p.use_smooth=True;p.material_index=ids[j] if ids else 0
 ob=bpy.data.objects.new(name,me);scene.collection.objects.link(ob);return ob
def group_mesh(name,key,mats):
 ii=sorted({i for f in groups[key] for i in f});lut={j:i for i,j in enumerate(ii)}
 return mesh(name,[coords[j] for j in ii],[tuple(lut[i] for i in f) for f in groups[key]],mats)
body=group_mesh('Tata Rudrayya • connected CC0 independently morphed elderly skin','body',[skin])
# Underlying mesh exactly one human body identity; no hidden reuse of other characters.
mods=body.modifiers.new('Static sculpt smoothing • original topology retained','SUBSURF');mods.levels=1;mods.render_levels=1
bverts=[v.co.copy() for v in body.data.vertices];bf=[tuple(f.vertices) for f in body.data.polygons]
BVH=BVHTree.FromPolygons(bverts,bf)
def hit_front(x,z,clear=.004):
 hit,n,_,_=BVH.ray_cast(Vector((x,-1,z)),Vector((0,1,0)),2)
 if hit is None:return None
 return hit+Vector((0,-clear,0))
def bnd(v):
 return Vector(tuple(min(p[i] for p in v) for i in range(3))),Vector(tuple(max(p[i] for p in v) for i in range(3)))
# CC0 actual eye helper eyeballs in neutral pose, with curved iris cap directly on their surfaces.
eye_records=[]
for side in ['l','r']:
 ob=group_mesh('Tata • connected white eye '+side,'helper-'+side+'-eye',[sclera])
 ob.modifiers.new('Polished eyelid-compatible eyeball','SUBSURF').levels=1
 mn,mx=bnd([v.co for v in ob.data.vertices]);co=(mn+mx)/2;rad=(mx-mn)/2
 def eyept(dx,dz,lift=.00014):
  q=max(.003,1-(dx/rad.x)**2-(dz/rad.z)**2)
  return Vector((co.x+dx,co.y-rad.y*math.sqrt(q)-lift,co.z+dz))
 vv=[];ff=[];ii=[];N=48;R=9;rx=min(.0095,rad.x*.75);rz=min(.0091,rad.z*.75)
 for j in range(R+1):
  t=j/R
  for k in range(N):a=k*math.tau/N;vv.append(eyept(rx*t*math.cos(a),rz*t*math.sin(a)))
 for j in range(R):
  for k in range(N):
   a=j*N+k;b=j*N+(k+1)%N;ff.append((a,b,b+N,a+N));ii.append(3 if j<4 else 0 if j==R-1 else 1+(j+k//5)%2)
 mesh('Tata • native curved neutral iris '+side,vv,ff,eye_m,ii)
 for n,(ox,oz,r) in enumerate([(-.0024,.0032,.00115),(.0028,-.0022,.00055)]):
  vv=[eyept(ox,oz,.00025)]+[eyept(ox+r*math.cos(k*math.tau/18),oz+r*math.sin(k*math.tau/18),.00025) for k in range(18)]
  mesh('Tata • iris glint '+side+str(n),vv,[(0,1+k,1+(k+1)%18) for k in range(18)],[eye_m[-1]])
 eye_records.append((side,list(co),list(rad)))
print('EYES',eye_records,flush=True)
# Native body-conforming cotton dhoti: actual sculpted radial cross section around
# body, apron folds meet belt continuously, visible continuous hem border.
hmin,hmax=bnd(bverts)
def section(z):
 pts=[p for p in bverts if abs(p.z-z)<.038 and abs(p.x)<(.17 if z>.87 else .21)]
 if not pts:return .14,.11,-.01
 mn,mx=bnd(pts)
 return max(abs(mn.x),abs(mx.x))+.016,(mx.y-mn.y)/2+.016,(mx.y+mn.y)/2
R=76;N=120;v=[];f=[];ind=[];waist=.94;hem=.19
for j in range(R+1):
 u=j/R;z=waist+(hem-waist)*u
 rx,ry,cy=section(z)
 # do not let torso/arm extremes drive cloth: garment falls from actual hips.
 rx=max(.165+.023*math.sin(math.pi*u),min(.24,rx));ry=max(.112+.026*math.sin(math.pi*u),min(.19,ry))
 for k in range(N):
  a=k*math.tau/N;front=max(0,-math.sin(a))
  fold=(.006+.011*front)*(1-abs(.14-u)*.15)*math.sin(a*9+.9*math.sin(u*3.1))
  fold+=.004*(1-u)*math.sin(a*15+u*2.9)
  zz=z+(u**5)*(.012*math.cos(a)+.008*math.sin(a*3))
  v.append(Vector(((rx+fold)*math.cos(a),cy+(ry+fold)*math.sin(a),zz)))
for j in range(R):
 for k in range(N):
  a=j*N+k;b=j*N+(k+1)%N;f.append((a,b,b+N,a+N))
  ind.append(3 if j>R-6 or j<2 else (1 if math.sin(k*math.tau/N*9+.4)<-.3 else 0 if k%5 else 2))
dhoti=mesh('Tata • continuous gravity draped ivory wrap with woven hem',v,f,ivory+[border],ind)
# Thin actual fabric thickness, inside ring not shown from camera.
so=dhoti.modifiers.new('Cotton thickness 1.8mm','SOLIDIFY');so.thickness=.0018;so.offset=0
# Native pleated front tuck to avoid flat cylinder, falls from waist and merges wrap.
vv=[];ff=[];M=28;K=17
for j in range(M+1):
 u=j/M;z=.937-(.53*u);wid=.07+.018*math.sin(math.pi*u);rx,ry,cy=section(z)
 for k in range(K+1):
  t=(k/K)*2-1;x=t*wid
  # wrap front bound derived from actual dhoti cross section; offset pleats 6–14 mm
  y=cy-max(.116,ry)*math.sqrt(max(.1,1-(x/.18)**2))-.015-.006*math.cos(t*math.pi*5)
  vv.append(Vector((x,y,z+.0015*math.sin(t*math.pi*6)*u)))
for j in range(M):
 for k in range(K):a=j*(K+1)+k;ff.append((a,a+1,a+K+2,a+K+1))
fold_ob=mesh('Tata • continuous front pleat tuck',vv,ff,ivory,[1 if k%4==0 else 0 for k in range(len(ff))])
fold_ob.modifiers.new('Cotton pleat thickness','SOLIDIFY').thickness=.0015
# Faded blue cloth across bare chest, continuous path from left back over left shoulder
# diagonally to right waist; surface points raycast on actual native male skin.
def surf(x,z,side,extra):
 orig=Vector((x,1 if side=='back' else -1,z));di=Vector((0,-1 if side=='back' else 1,0))
 hit,n,_,_=BVH.ray_cast(orig,di,2)
 if hit is None:
  near,n,_,_=BVH.find_nearest(Vector((x,.04 if side=='back' else -.04,z)),.2)
  return near+n*extra if near is not None else Vector((x,0,z))
 return hit-di*extra
# A stitched one-piece antharvastram/shoulder cloth from back tail via crest to waist.
P=[]; steps=62; width=18; faces=[];Mi=[]
for i in range(steps+1):
 t=i/steps
 if t<.40:
  u=t/.40; x=.115-.015*u;z=.59+.83*u;side='back'
  yextra=.015+.016*math.sin(math.pi*u)
 else:
  u=(t-.40)/.60;x=.10-.26*u;z=1.42-.49*u;side='front'
  yextra=.017+.010*math.sin(math.pi*u)
 for k in range(width+1):
  f=(k/width)*2-1; xx=x+f*.052; zz=z+f*.022*(1 if side=='front' else -.15)
  p=surf(xx,zz,side,yextra+.0035*math.cos(f*math.pi*3))
  # Shoulder crest smoothly turns over the actual top, preserving continuous source cloth.
  if abs(t-.40)<.045:
   near,n,_,_=BVH.find_nearest(Vector((xx,(t-.40)*(-1.8),zz)),.20)
   if near is not None:p=near+n*.012
  P.append(p)
for i in range(steps):
 for k in range(width):
  a=i*(width+1)+k;faces.append((a,a+1,a+width+2,a+width+1));Mi.append(3 if k in (0,width-1) else 1 if k%5==0 else 0)
cloth=mesh('Tata • independent continuous slate cotton shoulder cloth',P,faces,blue+[border],Mi);cloth.modifiers.new('Cotton thickness','SOLIDIFY').thickness=.0018
# Native simple cotton waist belt, hidden behind original cloth, keep lower wrap secure.
vv=[];ff=[];ii=[]
# Belt uses same exact draped upper wrap ring, not independent extremal body section.
for j in range(4):
 for k in range(N):
  q=v[(j*2)*N+k].copy(); q.x*=1.012;q.y*=1.012;vv.append(q)
for j in range(3):
 for k in range(N):a=j*N+k;b=j*N+(k+1)%N;ff.append((a,b,b+N,a+N))
mesh('Tata • tied slate belt',vv,ff,[blue[0]])
# Facial hair and receding scalp: actual surface-adhering geometry; no helmet/pasted huge beard.
def curves(name,paths,mats,r=.0008):
 cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=2;cu.resolution_u=6
 for m in mats:cu.materials.append(m)
 for i,path in enumerate(paths):
  if len(path)<2:continue
  sp=cu.splines.new('POLY');sp.points.add(len(path)-1);sp.material_index=i%len(mats)
  for j,p in enumerate(path):sp.points[j].co=(*p,1);sp.points[j].radius=.30+.70*max(0,math.sin(math.pi*j/max(1,len(path)-1)))**.4
 ob=bpy.data.objects.new(name,cu);scene.collection.objects.link(ob);return ob
# Relative centre from actual old male top bounds and eye position.
eye_z=sum(x[1][2] for x in eye_records)/2
headtop=max(p.z for p in bverts if abs(p.x)<.09)
HC=Vector((0,-.005,(headtop+eye_z)/2-.012))
# Hair on sides/back only, leave balding crown and front forehead fully readable.
def hp(th,ph,lift=.002):
 di=Vector((math.cos(th)*math.sin(ph),math.sin(th)*math.sin(ph),math.cos(ph))).normalized()
 hit,n,_,_=BVH.ray_cast(HC,di,.25)
 return hit+di*lift if hit else None
hairv=[];hairf=[];hairinds=[]
# Arc side/back from -20deg through back to 200deg (front y negative excluded).
for region in range(3):
 a0=math.radians([-22,35,114][region]);a1=math.radians([36,115,202][region]);off=len(hairv);NN=31;RR=16
 for j in range(RR):
  u=j/(RR-1)
  for k in range(NN):
   th=a0+(a1-a0)*k/(NN-1); ph=.62+.72*u+.12*math.cos(th)**2
   p=hp(th,ph,.0026+.0018*math.sin(math.pi*u)*math.sin(k*.56)**2)
   hairv.append(p if p is not None else HC+Vector((.07*math.cos(th),.06*math.sin(th),.05)))
 for j in range(RR-1):
  for k in range(NN-1):
   a=off+j*NN+k;hairf.append((a,a+1,a+NN+1,a+NN));hairinds.append(1 if k%5 in (0,1) else 2)
mesh('Tata • organically receding side/back grey hair patches',hairv,hairf,silver,hairinds)
paths=[]
for k in range(90):
 th=math.radians(-20+220*k/89);path=[]
 for j in range(12):
  u=j/11;p=hp(th+.08*u,.64+.71*u,.0042*math.sin(math.pi*u)+.0006)
  if p is not None:path.append(p)
 paths.append(path)
curves('Tata • short directional grey side strands',paths,silver[1:],.00075)
# Exact mouth/chin region from actual base, keep beard short and integrated.
# Use actual ray-projected jaw contours and independent narrow beard patches, short
# tapered strands, enough white beard to read elder without oversized pasted triangle.
chin_z=eye_z-.092
bv=[];bf2=[];bm=[];rows=22;cols=31
for j in range(rows):
 u=j/(rows-1);z=chin_z+.054*u
 w=.033+.014*math.sin(math.pi*u*.9)
 for k in range(cols):
  t=(k/(cols-1))*2-1;x=w*t
  # central top stops below mouth, sides extend higher towards cheek.
  zz=z-(.014*(1-u))+.012*abs(t)*u
  p=hit_front(x,zz,.003+.004*math.sin(math.pi*u)*max(.05,1-t*t))
  if p is None:
   q=hit_front(x,min(chin_z+.02,zz+.012),.003)
   p=q if q is not None else Vector((x,-.09,zz))
   if q is not None:p.z=zz
  bv.append(p)
for j in range(rows-1):
 for k in range(cols-1):
  a=j*cols+k;bf2.append((a,a+1,a+cols+1,a+cols));bm.append(2 if k%4 else 1)
# No rigid continuous beard plate: individual projected strand clumps below.
beardpaths=[]
for k in range(240):
 u0=(k%80)/79; row=k//80; x=-.043+.086*u0;z=chin_z+.033+row*.008+.006*math.sin(k*1.7)
 p=hit_front(x,z,.004)
 if p is None:continue
 path=[]
 for j in range(9):
  u=j/8;zz=z-.036*u;xx=x*(1-.16*u)
  q=hit_front(xx,zz,.004+.003*u)
  if q is None:
   q=path[-1]+Vector((-.0002,0,-.0016)) if path else p
  path.append(q)
 beardpaths.append(path)
curves('Tata • native tapered beard strands',beardpaths,silver[1:],.0010)
# Short natural moustache follows original lip/philtrum; ray-projected.
must=[]
for side in [-1,1]:
 for k in range(15):
  q=k/14; path=[]
  for j in range(10):
   u=j/9;x=side*(.005+.030*u);z=eye_z-.064-.006*u+q*.006
   p=hit_front(x,z,.0032)
   if p:path.append(p)
  must.append(path)
curves('Tata • restrained salt-and-pepper moustache',must,silver[1:],.00053)
# Eyebrows: older grey eyebrows on actual brow region.
bp=[]
for side,ec,_ in eye_records:
 center=Vector(ec);sgn=1 if center.x>0 else -1
 for k in range(10):
  path=[]
  for j in range(14):
   u=j/13;x=center.x+(.023*(u*2-1));z=center.z+.018+.003*math.sin(math.pi*u)+.00035*k
   p=hit_front(x,z,.0015)
   if p:path.append(p)
  bp.append(path)
curves('Tata • soft white eyebrows',bp,silver[1:],.00055)
# Subtle old healed burn marks (canon) on bare upper chest, no graphic injury.
# Sculpt small native curve traces only in projected skin; no face shader repaint.
scar_paths=[]
for k in range(4):
 path=[]
 for j in range(16):
  u=j/15;x=-.08+.022*k+.041*u;z=1.17+.007*k+.025*u+.003*math.sin(u*math.pi*3)
  p=hit_front(x,z,.00025)
  if p:path.append(p)
 scar_paths.append(path)
scar_mat=mat('Tata • old muted healed scar',(.24,.115,.059))
curves('Tata • subtle healed chest traces',scar_paths,[scar_mat],.0005)
# Canon cracked brass bell motif is a separate native prop; not fixed to hand.
bellv=[];bellf=[];rings=[(.05,.005),(.045,.015),(.034,.03),(.022,.055),(.012,.069),(.007,.079)]
# place prop outside figure in separate prop collection, hidden for turnaround.
brass=mat('Tata • weathered brass bell',(.28,.18,.058),.42)
for r,z in rings:
 for k in range(40):a=math.tau*k/40;bellv.append(Vector((.37+r*math.cos(a),r*math.sin(a),.74+z)))
for j in range(len(rings)-1):
 for k in range(40):a=j*40+k;b=j*40+(k+1)%40;bellf.append((a,b,b+40,a+40))
bellob=mesh('Tata • cracked brass bell prop base study',bellv,bellf,[brass])
bellob.hide_render=True
# Studio turntable.
scene.world=bpy.data.worlds.new('Neutral warm studio');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.14,.13,.12,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.52
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=False;scene.render.resolution_x=320;scene.render.resolution_y=560;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
def area(n,l,e,size,c):
 d=bpy.data.lights.new(n,'AREA');d.energy=e;d.shape='DISK';d.size=size;d.color=c;o=bpy.data.objects.new(n,d);scene.collection.objects.link(o);o.location=l;o.rotation_euler=(Vector((0,0,.90))-o.location).to_track_quat('-Z','Y').to_euler()
area('Warm key',(1.4,-2.25,2.6),320,2.25,(1,.83,.65));area('Neutral fill',(-1.5,-1.7,1.55),150,2.5,(.83,.89,1));area('Soft rim',(.12,1.65,2.35),180,1.4,(1,.72,.52))
cam=bpy.data.objects.new('Tata character review camera',bpy.data.cameras.new('Tata character review camera'));scene.collection.objects.link(cam);scene.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=1.86
def set_cam(angle,close=False):
 a=math.radians(angle);trg=Vector((0,-.018,eye_z-.04 if close else .80));cam.data.ortho_scale=.37 if close else 1.86
 cam.location=trg+Vector((2.65*math.sin(a),-2.65*math.cos(a),.04));cam.rotation_euler=(trg-cam.location).to_track_quat('-Z','Y').to_euler()
set_cam(0)
scene.render.filepath=str(D/'front.png');out=D/'Tata_Independent_CC0_Native_Design_REVIEW.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
report={'name':'Tata Rudrayya independent static native design review','source':'Public CC0 base.obj and three old male target delta assets; no other character mesh imported','input_sha256':{f:hashlib.sha256((S/f).read_bytes()).hexdigest() for f in ['base.obj',*WEIGHTS]},'macro_weights':WEIGHTS,'body_original_topology':[len(body.data.vertices),len(body.data.polygons)],'source_skin_connected':True,'source_stature_m':round(hmax.z-hmin.z,4),'eye_helper_records':eye_records,'native_objects':len([o for o in scene.objects if o.type in ['MESH','CURVE']]),'candidate_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'approval':False,'scope':'Static independently authored elderly male model/carved fold geometry. No armature binding, motion, cloth collision or production quality gate completed.'}
(D/'Tata_NATIVE_REPORT.json').write_text(json.dumps(report,indent=2))
# Render first full figure and separate actual face diagnostic before more views.
bpy.ops.render.render(write_still=True)
scene.render.resolution_x=400;scene.render.resolution_y=440;set_cam(0,True);scene.render.filepath=str(D/'front_face.png');bpy.ops.render.render(write_still=True)
for ang,n in [(40,'threequarter'),(90,'side')]:
 scene.render.resolution_x=320;scene.render.resolution_y=560;set_cam(ang)
 scene.render.filepath=str(D/(n+'.png'));bpy.ops.render.render(write_still=True)
print('TATA_PROOF_RENDERED',flush=True)
