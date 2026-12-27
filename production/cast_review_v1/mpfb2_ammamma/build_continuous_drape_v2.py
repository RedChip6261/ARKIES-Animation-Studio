"""Isolated native MPFB2 Ammamma prototype. Native weighted body unmodified except
one optional proportional corrective shape key. One continuous rectangular garment
surface; exact preferred old border materials are loaded as materials only.
No imported hero geometry, no transplanted rejected cloth. Static RED by default."""
import bpy, math, json, pathlib, hashlib, collections
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=pathlib.Path(__file__).resolve().parent; root=D.parent
source=root/'MPFB2_Independent_Elder_Morph_Rig_PROBE.blend'
palette=root/'E002_D01_Coupled_Pallu_Blouse_NativeFold_Candidate.blend'
assert hashlib.sha256(source.read_bytes()).hexdigest()=='5e1b9517a85db406014b461552269dbfd49323e0ff758453f989b07f3a927095'
assert hashlib.sha256(palette.read_bytes()).hexdigest()=='bbca7817e31926f24d36e8b524d0f9687edb463f9d6ef4b5cbe30293f986ffba'
bpy.ops.wm.open_mainfile(filepath=str(source))
S=bpy.context.scene
body=next(o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('MPFB2 independent elderly'))
R=next(o for o in bpy.data.objects if o.type=='ARMATURE')
body.name='Lakshmi • independently weighted elderly organic source'
def smooth(a,b,t):
 q=max(0,min(1,(t-a)/(b-a)));return q*q*(3-2*q)
def bell(a,b,r):return math.exp(-((a-b)/r)**2)
def lerp(a,b,t):return a+(b-a)*t
def mat(n,c,rough=.72,metal=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
 b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Specular IOR Level'].default_value=.16
 return m
def mesh(n,v,f,mats,inds=None,sm=True):
 d=bpy.data.meshes.new(n);d.from_pydata([tuple(x) for x in v],[],f);d.update()
 for m in mats:d.materials.append(m)
 for i,p in enumerate(d.polygons):p.use_smooth=sm;p.material_index=inds[i] if inds else 0
 o=bpy.data.objects.new(n,d);S.collection.objects.link(o);return o
import_names=['Lakshmi matte forest handloom saree','Lakshmi muted golden ochre border','Lakshmi fine dark border stripe','Lakshmi muted maroon tailored cotton blouse']
with bpy.data.libraries.load(str(palette),link=False) as (data_in,data_out):
 assert all(n in data_in.materials for n in import_names)
 data_out.materials=list(import_names)
cloth, gold, stripe, blousemat=[bpy.data.materials[n] for n in import_names]
skin=mat('Ammamma warm bronze matte',(.30,.137,.062),.84)
skinshadow=mat('Gentle creases warm brown',(.135,.058,.028))
lipmat=mat('Subtle mature rose brown',(.255,.081,.048))
silver=[mat('Soft salt-pepper hair '+str(i),c) for i,c in enumerate([(.09,.082,.073),(.15,.145,.133),(.25,.241,.225),(.37,.352,.326)])]
jewel=mat('Aged brass',(.47,.265,.064),.45,.42)
bindi=mat('Traditional muted vermilion bindi',(.35,.019,.016))
white=mat('Warm ivory sclera',(.78,.73,.63),.43)
dark=mat('Deep brown iris',(.035,.014,.008),.43);iris=mat('Warm brown iris',(.132,.050,.017),.46);pupil=mat('Pupil',(.006,.004,.003),.35)
body.data.materials.clear();body.data.materials.append(skin)
for p in body.data.polygons:p.use_smooth=True
# Retain entire native skin, deform weights, morphs and 163-bone rig.
# Correct forearm/wrist taper with a native shape key rather than separate parts.
group_idx={g.name:g.index for g in body.vertex_groups};skinids={v.index for v in body.data.vertices if any(g.group==group_idx.get('body',-1) for g in v.groups)}
ks=body.data.shape_keys.key_blocks;basis=ks[0]
orig=[v.co.copy() for v in basis.data]
shaped=[v.copy() for v in orig]
for k in list(ks)[1:]:
 if abs(k.value)<1e-7:continue
 for i in range(len(shaped)):shaped[i]+=(k.data[i].co-k.relative_key.data[i].co)*k.value
cor=body.shape_key_add(name='AA proportions • continuous forearm wrist correction',from_mix=False)
changed=0
for i in skinids:
 q=shaped[i]; side='L' if q.x>0 else 'R'; p1=R.data.bones['lowerarm01.'+side].head_local; p2=R.data.bones['wrist.'+side].tail_local
 v=p2-p1;t=(q-p1).dot(v)/v.length_squared
 radial=q-(p1+v*t)
 w=smooth(.10,.30,t)*(1-smooth(.95,1.25,t))*(1-smooth(.040,.065,radial.length))
 if t>.1 and t<1.25 and radial.length<.065 and w>0:
  delta=radial*.13*w;cor.data[i].co=orig[i]+delta;shaped[i]+=delta;changed+=1
cor.value=1
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get();ev=body.evaluated_get(dg);bm=ev.to_mesh()
V=[ev.matrix_world@p.co for p in bm.vertices];F=[tuple(p.vertices) for p in bm.polygons];N=[p.normal.copy() for p in bm.vertices];ev.to_mesh_clear()
B=BVHTree.FromPolygons(V,F)
# Cloth fitted to evaluated body. BVH returns face normal and signed offset.
def signed(p):
 h,n,idx,dist=B.find_nearest(p)
 return ((p-h).dot(n),dist,h,n) if h is not None else (0,1,p,Vector((0,0,1)))
def clear(p,d=.007):
 q=Vector(p);ss,dd,h,n=signed(q)
 return h+n*d if ss<d else q
def surf(x,z,side,offset=.012):
 di=Vector((0,1 if side=='front' else -1,0));orig=Vector((x,-1 if side=='front' else 1,z));h,n,_,_=B.ray_cast(orig,di,2)
 if h is not None:return h-di*offset
 return clear(Vector((x,-.09 if side=='front' else .025,z)),offset)
# Fitted blouse shell follows actual torso skin; preserve base body and neckline.
sel=[]
for f in F:
 c=sum((V[i] for i in f),Vector())/len(f)
 neckline=1.276-.048*math.exp(-(c.x/.071)**2) if c.y<-.062 else 1.268
 zlimit=neckline
 if c.z>1.024 and c.z<zlimit and abs(c.x)<.256 and (abs(c.x)<.165 or c.z>1.144):
  sel.append(f)
ii=sorted(set(i for f in sel for i in f)); lut={i:j for j,i in enumerate(ii)}
vb=[V[i]+N[i]*.0047 for i in ii]
# Smooth only actual contour of blouse extraction and reproject to skin;
# no patch or detached sleeve. Preserve continuous native body below.
edges=collections.Counter(tuple(sorted((lut[f[k]],lut[f[(k+1)%len(f)]]))) for f in sel for k in range(len(f)))
nbr=collections.defaultdict(set)
for (a,b),cnt in edges.items():
 if cnt==1:nbr[a].add(b);nbr[b].add(a)
for it in range(7):
 old=[q.copy() for q in vb]
 for i,adj in nbr.items():
  if len(adj)==2:
   q=old[i].lerp(sum((old[j] for j in adj),Vector())/2,.48)
   hit,n,_,_=B.find_nearest(q,.035)
   if hit is not None:vb[i]=hit+n*.0047

blouse=mesh('Actual surface-fitted maroon blouse shell',vb,[tuple(lut[i] for i in f) for f in sel],[blousemat])
blouse.modifiers.new('Blouse smoothing','SUBSURF').levels=1
blouse.modifiers.new('Real cotton thickness','SOLIDIFY').thickness=.0015
# Surface-based radial waist-to-hem envelope with garment ease. No arms in bounds.
def section(z):
 pts=[p for p in V if abs(p.z-z)<.023 and (abs(p.x)<.205 if z<.84 else abs(p.x)<.167)]
 if not pts:return (.17,.09,-.05)
 mx=max(abs(p.x) for p in pts);lo=min(p.y for p in pts);hi=max(p.y for p in pts)
 return (max(.168,mx+.013),max(.091,(hi-lo)/2+.018),(lo+hi)/2)
# Primary cloth is ONE parameter-grid open rectangular panel. First complete wrap
# is followed by compact pleats, lifted hip tuck, front pallu sweep, shoulder turn,
# rear hanging end. Decorative border uses same continuous two long edges.
C=38
segments=[];names=[]
def append_rows(n,name,fn):
 for i in range(n+(1 if not segments else 0)):
  t=i/n if not segments and i==0 else (i+1)/n if len(segments)>0 else i/n
  # callers skip duplicate exact junction by use of separate local rows below
  if t>1:t=1
  segments.append([fn(t,j/C) for j in range(C+1)]);names.append(name)
def skirt(t,v):
 z=lerp(.926,.115,v);rx,ry,cy=section(z)
 a=-math.pi/2+2*math.pi*t
 f=(.009+.009*max(0,-math.sin(a)))*math.sin(a*11-.5*math.sin(v*2))
 # physically wider toward hem, slight vertical folds with gravity
 add=.012*v+.008*t+.005*math.sin(a*3)*v
 # upper selvage folded underneath the adjacent top strip. Gold now
 # lies hidden in waist tuck instead of a visibly separate belt.
 tuck=.014*(1-smooth(0,.075,v))
 p=Vector(((rx+add+f-tuck)*math.cos(a),cy+(ry+add+f-tuck)*math.sin(a),z+.009*v**5*math.cos(a*3)-.016*(1-smooth(0,.045,v))))
 return clear(p,.008)
for i in range(115):segments.append([skirt(i/114,j/C) for j in range(C+1)]);names.append('waist_hem_wrap')
last=[p.copy() for p in segments[-1]]
# Compact front pleat fan: fold alternating depth as cloth advances sideways at
# waist, opening a touch near hem. Keeps same garment strip, not a glued insert.
def pleat(t,v):
 center=skirt(1,v)
 x=-.128*t*(.75+.25*v)+.009*math.sin(2*math.pi*4*t)*(.5+.5*v)
 y=center.y-.016*math.sin(math.pi*4*t)**2-.019*t
 return clear(Vector((x,y,center.z+.006*math.sin(math.pi*t)*v)),.009)
for i in range(1,65):segments.append([pleat(i/64,j/C) for j in range(C+1)]);names.append('tucked_front_pleats')
P0=segments[-1]
# Hip transition converts outer wrap width into a compact pallu bunch, lifting
# lower portion along right hip with gathered folds; still same continuous panel.
def hip_end(v):
 x=-.125+.048*(v-.5);z=.965-.18*v
 return surf(x,z,'front',.022+.009*math.cos(v*math.pi*7))
Q0=[hip_end(j/C) for j in range(C+1)]
for i in range(1,39):
 t=i/38;u=smooth(0,1,t)
 row=[]
 for j in range(C+1):
  p=P0[j].lerp(Q0[j],u);p.x-=.035*math.sin(math.pi*t);p.y-=.012*math.sin(math.pi*t);row.append(clear(p,.012))
 segments.append(row);names.append('gathered_hip_transition')
# This is the same cloth continuation, its width now lies perpendicular to
# ascending cross-torso centerline. Surface hits on actual chest, then curved
# shoulder path with a vertical projection to preserve a connected tuck.
def front_pallu(t,v):
 cx=lerp(-.125,.10,t);cz=lerp(.875,1.24,t)
 # width fades from exact hip gathered panel into fuller chest width
 w=lerp(.09,.205,smooth(0,.52,t)); q=v-.5
 x=cx+q*w*.82;z=cz-q*w*.72
 return surf(x,z,'front',.016+.008*math.cos(v*math.pi*7)+.005*(1-t))
start=[front_pallu(0,j/C) for j in range(C+1)]
for i in range(1,13):
 t=i/12;segments.append([clear(Q0[j].lerp(start[j],smooth(0,1,t)),.011) for j in range(C+1)]);names.append('hip_tuck_to_pallu')
for i in range(1,72):segments.append([front_pallu(i/71,j/C) for j in range(C+1)]);names.append('cross_chest_pallu')
R0=segments[-1]
def shoulder_top(v):
 x=.107+(v-.5)*.107;y=-.047+.012*math.sin(v*math.pi)
 h,n,_,_=B.ray_cast(Vector((x,y,2)),Vector((0,0,-1)),2)
 # Exclude head or neck; crop shoulder reach to actual shoulder top near clavicle.
 if h is None or h.z>1.34:
  near,n,_,_=B.find_nearest(Vector((x,y,1.278)),.12);h=near if near is not None else Vector((x,y,1.275))
 return clear(h+Vector((0,0,.016+.006*math.cos(v*math.pi*7))),.011)
Q=[shoulder_top(j/C) for j in range(C+1)]
for i in range(1,23):
 t=i/22;segments.append([clear(R0[j].lerp(Q[j],smooth(0,1,t)),.012) for j in range(C+1)]);names.append('shoulder_roll_front')
# Shoulder naturally turns around posterior edge, hangs below hip.
def backp(t,v):
 cx=.107-.012*t;z=lerp(1.24,.66,t);w=lerp(.115,.235,smooth(0,.70,t));x=cx+(v-.5)*w
 p=surf(x,z,'back',.025+.012*math.cos(v*math.pi*7)+.060*t)
 p.y+=.02*math.sin(math.pi*t);p.z+=.018*t*math.cos(v*math.pi*2)
 return clear(p,.012)
Q2=[backp(0,j/C) for j in range(C+1)]
for i in range(1,23):
 t=i/22;segments.append([clear(Q[j].lerp(Q2[j],smooth(0,1,t)),.014) for j in range(C+1)]);names.append('shoulder_roll_back')
for i in range(1,69):segments.append([backp(i/68,j/C) for j in range(C+1)]);names.append('hanging_pallu_end')
# Cloth relaxation: smooth local drape ridges and shoulder transition,
# while project any point that would cross native skin back to outside.
# Neutral pose only; no fabric dynamics claims.
for it in range(6):
 prev=[[p.copy() for p in row] for row in segments]
 for i,name in enumerate(names):
  if name not in ('cross_chest_pallu','shoulder_roll_front','shoulder_roll_back','hip_tuck_to_pallu'):continue
  if i==0 or i==len(segments)-1:continue
  for j in range(C+1):
   adj=[prev[i-1][j],prev[i+1][j]]
   if j>0:adj.append(prev[i][j-1])
   if j<C:adj.append(prev[i][j+1])
   q=prev[i][j].lerp(sum(adj,Vector())/len(adj),.43)
   segments[i][j]=clear(q,.012)
vv=[p for row in segments for p in row];ff=[];mi=[]
for i in range(len(segments)-1):
 for j in range(C):
  a=i*(C+1)+j;ff.append((a,a+1,a+C+2,a+C+1))
  # woven gold with dark hairline piping along both selvedges, uninterrupted.
  tucked=names[i] in ('waist_hem_wrap','tucked_front_pleats','gathered_hip_transition')
  mi.append(1 if j in (C-2,C-1) or (not tucked and j in (0,1)) or i>=len(segments)-4 else 2 if j==C-3 or (not tucked and j==2) else 0)
sari=mesh('ONE continuous forest cotton saree • wrap pleats pallu shoulder',vv,ff,[cloth,gold,stripe],mi)
sari.modifiers.new('Cotton real thickness 1.8mm','SOLIDIFY').thickness=.0018
# Bind garments only for future work, not claim validated deformation. Current
# static drape geometry remains native; nearest-body group weights normalized.
from mathutils.kdtree import KDTree
kdt=KDTree(len(V));[kdt.insert(p,i) for i,p in enumerate(V)];kdt.balance()
# Evaluated visible mesh index order may drop helper vertices; nearest native
# skin point indices in shaped coords instead. Existing native weights.
K=KDTree(len(skinids));[K.insert(shaped[i],i) for i in skinids];K.balance()
deform_names={b.name for b in R.data.bones if b.use_deform}
def bind(o):
 gs={}
 for v in o.data.vertices:
  weights=collections.defaultdict(float)
  matches=K.find_n(v.co,4)
  for co,i,d in matches:
   fac=1/max(.002,d)**2
   for g in body.data.vertices[i].groups:
    n=body.vertex_groups[g.group].name
    if n in deform_names:weights[n]+=g.weight*fac
  total=sum(weights.values())
  if total:
   for n,w in weights.items():
    if w/total<.0001:continue
    if n not in gs:gs[n]=o.vertex_groups.new(name=n)
    gs[n].add([v.index],w/total,'REPLACE')
 m=o.modifiers.new('Provisional native rig weights • static proof only','ARMATURE');m.object=R
bind(blouse);bind(sari)
# Eye helper geometry copied only from this character's already-shaped native
# body data, not any other model. Reconstructed convex iris follows own eye.
def groupmesh(n,group,ms):
 ids={v.index for v in body.data.vertices if any(g.group==group_idx[group] for g in v.groups)}
 fs=[tuple(f.vertices) for f in body.data.polygons if all(i in ids for i in f.vertices)]
 ii=sorted({i for f in fs for i in f});lt={i:j for j,i in enumerate(ii)}
 return mesh(n,[shaped[i] for i in ii],[tuple(lt[i] for i in f) for f in fs],ms),[shaped[i] for i in ii]
def ball(n,c,r,m,scale=(1,1,1)):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=20,radius=r,location=c);o=bpy.context.object;o.name=n;o.scale=scale;o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=True
 return o
def bounds(ps):return Vector(tuple(min(p[i] for p in ps) for i in range(3))),Vector(tuple(max(p[i] for p in ps) for i in range(3)))
headparts=[]
for s in ('l','r'):
 eye,ps=groupmesh('Actual CC0 shaped eyeball '+s,'helper-'+s+'-eye',[white]);headparts.append(eye)
 lo,hi=bounds(ps);co=(lo+hi)/2;rad=(hi-lo)/2
 def eyept(dx,dz,off=.0004):
  q=max(.001,1-(dx/rad.x)**2-(dz/rad.z)**2);return Vector((co.x+dx,co.y-rad.y*math.sqrt(q)-off,co.z+dz))
 vr=[];fa=[];ind=[];Nn=42;Nr=8;rx=min(rad.x*.71,.0098);rz=min(rad.z*.72,.0094)
 for j in range(Nr+1):
  for k in range(Nn):
   a=k*2*math.pi/Nn;vr.append(eyept(rx*j/Nr*math.cos(a),rz*j/Nr*math.sin(a)))
 for j in range(Nr):
  for k in range(Nn):
   a=j*Nn+k;b=j*Nn+(k+1)%Nn;fa.append((a,b,b+Nn,a+Nn));ind.append(0 if j<4 else 1 if j<7 else 2)
 headparts.append(mesh('Natural curved own-eye iris '+s,vr,fa,[pupil,iris,dark],ind))
 headparts.append(ball('Tiny natural iris highlight '+s,eyept(-.0023,.0024,.0012),.0011,white))
# Surface-driven scalp hairline with neat natural central part, no disconnected
# panel. Multiple narrow directional ribbons converge into a low attached bun.
HC=Vector((0,-.064,1.478))
def scalp(theta,phi,d=.003):
 ray=Vector((math.cos(theta)*math.sin(phi),math.sin(theta)*math.sin(phi),math.cos(phi))).normalized()
 h,n,_,_=B.ray_cast(HC,ray,.18)
 return h+ray*d if h is not None else HC+ray*(.058+d)
def hairline(theta):
 # front -Y stays high at forehead; nape reaches lower, temples naturally.
 front=(1-math.sin(theta))*.5
 return 2.00-.92*front+.05*math.cos(theta*3)+.035*math.cos(theta*9)
Nhair=144;Mhair=42;hv=[];hf=[];hm=[]
for i in range(Mhair+1):
 u=i/Mhair
 for k in range(Nhair):
  th=k*math.tau/Nhair;ph=.035+(hairline(th)-.035)*u
  hv.append(scalp(th,ph,.0027+.0035*math.sin(math.pi*u)+.0012*math.sin(th*23)**2))
for i in range(Mhair):
 for k in range(Nhair):
  a=i*Nhair+k;b=i*Nhair+(k+1)%Nhair;hf.append((a,b,b+Nhair,a+Nhair));hm.append(1 if k%7 else 2)
cap=mesh('Surface adhered grey scalp foundation',hv,hf,silver,hm);headparts.append(cap)
def curves(n,paths,mats,rad=.0006):
 d=bpy.data.curves.new(n,'CURVE');d.dimensions='3D';d.bevel_depth=rad;d.bevel_resolution=1
 for m in mats:d.materials.append(m)
 for i,pts in enumerate(paths):
  if len(pts)<2:continue
  s=d.splines.new('POLY');s.points.add(len(pts)-1);s.material_index=i%len(mats)
  for j,p in enumerate(pts):s.points[j].co=(*p,1);s.points[j].radius=.36+.64*math.sin(math.pi*j/max(1,len(pts)-1))**2
 o=bpy.data.objects.new(n,d);S.collection.objects.link(o);return o
# Two sets of narrow root-to-tip ribbons follow direction from part/temples to
# the posterior hairline. Their roots stay outside actual hairline cap.
paths=[]
for k in range(210):
 th=k*math.tau/210;pts=[]
 for j in range(25):
  t=j/24; theta=th+(.40 if math.cos(th)>0 else -.40)*math.sin(math.pi*t*.8)
  # clamp to actual scalp hairline at each orientation
  phi=min(hairline(theta)-.006,lerp(.045,hairline(theta),t))
  pts.append(scalp(theta,phi,.0057+.0018*math.sin(math.pi*t)+.0007*math.sin(k*.91)**2))
 paths.append(pts)
headparts.append(curves('Actual directional grey scalp strands',paths,silver[1:],.00077))
# bun follows true rear scalp attachment, with overlapping coiled strands.
attach=scalp(math.pi/2,1.95,.003)
bunco=attach+Vector((0,.023,.008))
headparts.append(ball('Natural low grey tied bun under-layer',bunco,.043,silver[1],(1.04,.83,.86)))
coil=[]
for k in range(35):
 a0=k*math.tau/35;path=[]
 for j in range(45):
  t=j/44;a=a0+2.00*math.pi*t;ph=.30+2.52*t
  path.append(bunco+Vector((.044*math.sin(ph)*math.cos(a),.037*math.sin(ph)*math.sin(a),.037*math.cos(ph))))
 coil.append(path)
headparts.append(curves('Low bun individual grey wrapped locks',coil,silver[1:],.0010))
# Small traditional detailing, no thick floating eyebrows.
brow=[]
for sign in (-1,1):
 path=[]
 for k in range(35):
  t=k/34;x=sign*(.012+.044*t);z=1.473+.009*math.sin(math.pi*t)-.006*t
  path.append(surf(x,z,'front',.0015))
 brow.append(path)
headparts.append(curves('Thin expressive mature eyebrows',brow,[silver[0]],.00135))
headparts.append(ball('Traditional small vermilion bindi',surf(0,1.483,'front',.0011),.0036,bindi,(.92,.34,1.0)))
# Earrings use actual side surface nearest the ear region, small brass studs.
for sign in (-1,1):
 p=clear(Vector((sign*.072,-.062,1.430)),.002);headparts.append(ball('Simple gold ear stud',p,.0039,jewel))
# Parent accessories rigidly to original head rig while preserving world matrix.
for o in headparts:
 M=o.matrix_world.copy();o.parent=R;o.parent_type='BONE';o.parent_bone='head';o.matrix_world=M
# Bangles aligned to actual wrist axis, radius chosen from underlying skin
# cross section near the wrist and independently thickened arm.
for side in ('L','R'):
 b=R.data.bones['wrist.'+side];a=b.head_local;c=b.tail_local;axis=(c-a).normalized()
 for k in range(3):
  p=a-axis*(.008+k*.008)
  near=[(v-p).length for v in V if abs((v-p).dot(axis))<.004 and (v-p).length<.050]
  rr=max(.020,max(near,default=.024)+.002)
  bpy.ops.mesh.primitive_torus_add(major_segments=48,minor_segments=8,location=p,major_radius=rr,minor_radius=.0020)
  o=bpy.context.object;o.name='Bangle aligned with '+side+' wrist';o.rotation_euler=axis.to_track_quat('Z','Y').to_euler();o.data.materials.append(jewel);M=o.matrix_world.copy();o.parent=R;o.parent_type='BONE';o.parent_bone='wrist.'+side;o.matrix_world=M
# Original source retained; this file is an independent static candidate.
S.world=bpy.data.worlds.new('Neutral warm studio');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.20,.19,.17,1);S.world.node_tree.nodes['Background'].inputs[1].default_value=.48
S.render.engine='CYCLES';S.cycles.samples=24;S.cycles.use_denoising=False
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
def light(n,p,power,size,color):
 d=bpy.data.lights.new(n,'AREA');d.energy=power;d.size=size;d.color=color;o=bpy.data.objects.new(n,d);S.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector((0,0,.9))-o.location).to_track_quat('-Z','Y').to_euler()
light('Warm broad key',(1.6,-2.7,2.7),155,2.1,(1,.88,.74));light('Quiet cool fill',(-1.7,-1.6,1.7),70,2.3,(.82,.91,1));light('Soft separation',(.4,1.6,2.2),105,1.8,(1,.85,.68))
cam=bpy.data.objects.new('Native character evaluation camera',bpy.data.cameras.new('Native character evaluation camera'));S.collection.objects.link(cam);S.camera=cam;cam.data.type='ORTHO'
def camera(a,close=False):
 z=1.421 if close else .79;target=Vector((0,-.05,z));r=math.radians(a);cam.location=target+Vector((2.8*math.sin(r),-2.8*math.cos(r),.045));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=.34 if close else 1.78
 S.render.resolution_x=400 if close else 360;S.render.resolution_y=440 if close else 610;S.render.resolution_percentage=100
camera(0)
out=D/'Ammamma_MPFB_Continuous_Drape_NATIVE_REVIEW.blend';bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
# Narrow signed body distance measure (neutral pose only), self-intersection
# and body motion deliberately unclaimed. Measure actual source panel geometry.
signeds=[signed(p)[0] for p in vv]
byseg={}
for name in set(names):
 a=[signeds[i*(C+1)+j] for i,n in enumerate(names) if n==name for j in range(C+1)]
 byseg[name]={'vertices':len(a),'below_surface_0_5mm':sum(x<-.0005 for x in a),'minimum_signed_distance_m':min(a)}
# Exact native source mesh topological reachability and raw BVH triangle pairs.
# BVH overlap counts actual polygon intersection candidates: scope only, not
# a substitute for deformation/cloth collision or independent visual validation.
adj=collections.defaultdict(set)
for f in F:
 for a,b in zip(f,f[1:]+f[:1]):adj[a].add(b);adj[b].add(a)
seen=set();stack=[0]
while stack:
 a=stack.pop()
 if a in seen:continue
 seen.add(a);stack.extend(adj[a]-seen)
G=BVHTree.FromPolygons(vv,ff)
body_overlaps=G.overlap(B)
self_overlaps=[(a,b) for a,b in G.overlap(G) if a<b and not set(ff[a]).intersection(ff[b])]
report={'body_skin_component_vertex_count':len(seen),'cloth_body_bvh_overlap_pairs':len(body_overlaps),'cloth_nonadjacent_self_bvh_overlap_pairs':len(self_overlaps),'approval':False,'mode':'native static review; not animation ready','source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'preferred_material_source_sha256':hashlib.sha256(palette.read_bytes()).hexdigest(),'source_rig_bones':len(R.data.bones),'source_body_evaluated_vertices':len(V),'forearm_shape_key_modified_vertices':changed,'saree_panel_dimensions':[len(segments),C+1],'saree_vertices':len(vv),'saree_faces':len(ff),'panel_topologically_one_open_connected_rectangle':True,'border_materials':import_names[:3],'source_panel_vertices_negative_signed_distance_0_5mm':sum(x<-.0005 for x in signeds),'source_panel_minimum_signed_distance_m':min(signeds),'by_segment':byseg,'hair_cap_nearest_dist_mm':[1000*min(signed(p)[1] for p in hv),1000*max(signed(p)[1] for p in hv)],'native_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'not_validated':['face style match','cloth self-intersection and collision in motion','static cloth overlaps between surfaces','head/face animation','hand silhouette approval','actual render visual quality']}
(D/'Ammamma_NATIVE_Drape_Report.json').write_text(json.dumps(report,indent=2))
print('ACTUAL_NATIVE_PANEL_PROOF',json.dumps(report),flush=True)
S.render.image_settings.file_format='PNG';S.render.filepath=str(D/'front.png');bpy.ops.render.render(write_still=True)
print('ACTUAL_CLOTHED_FRONT_RENDERED',flush=True)
for a,n,close in [(40,'threequarter',False),(90,'side',False),(0,'face',True)]:
 camera(a,close);S.render.filepath=str(D/(n+'.png'));bpy.ops.render.render(write_still=True)
print('ACTUAL_CLOTHED_3_VIEW_RENDERED',flush=True)
