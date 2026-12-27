"""Native Ammamma design-only candidate, isolated from rejected Episode 2 source.
New organic head sculpt field, directional hair shell and 28 sculpted locks,
integrated bun and neutral stylized iris caps. All below-neck mesh/garment/hand
geometry and source actions are preserved. No animation-ready approval.
"""
import bpy, math, json, hashlib, pathlib, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=pathlib.Path(__file__).resolve().parent
src=pathlib.Path(sys.argv[sys.argv.index('--')+1])
print('SOURCE_SHA',hashlib.sha256(src.read_bytes()).hexdigest(),flush=True)
bpy.ops.wm.open_mainfile(filepath=str(src))
s=bpy.context.scene; col=next(c for c in bpy.data.collections if c.name.startswith('Independent Lakshmi'))
body=bpy.data.objects['Lakshmi unique elderly female body']; rig=bpy.data.objects['Lakshmi armature']
panel=bpy.data.objects['Lakshmi organic swept lock panels']; orig_key=body.data.shape_keys.key_blocks
basis=[v.co.copy() for v in orig_key[0].data]
def smooth(a,b,v):
 t=max(0,min(1,(v-a)/(b-a)));return t*t*(3-2*t)
def bell(x,m,r):return math.exp(-((x-m)/r)**2)
def fingerprint(o):
 if o.type!='MESH':return None
 return hashlib.sha256(aes(o)).hexdigest()
def aes(o):
 return '\n'.join('%0.8f,%0.8f,%0.8f'%tuple(v.co) for v in o.data.vertices).encode()
other_hash={o.name:fingerprint(o) for o in col.objects if o.type=='MESH' and o!=body}
topo_before=(len(body.data.vertices),len(body.data.edges),len(body.data.polygons))
adj=[[] for _ in basis]
for e in body.data.edges:
 a,b=e.vertices;adj[a].append(b);adj[b].append(a)
# Sculpt an independent elderly anime-inspired face, not a shader-only adjustment.
# Smooth pouches/folds in actual connected mesh while keeping eyelid, nose tip, mouth,
# jaw/neck continuity. Add cheek fullness and a slightly smaller/softer nose projection.
smooth_coords=[v.copy() for v in basis]
weights=[]
for co in basis:
 x,y,z=co
 frontal=smooth(.005,.060,-y)*smooth(1.348,1.373,z)*(1-smooth(1.465,1.487,z))
 eyezone=bell(abs(x),.031,.022)*bell(z,1.432,.018)
 mouthzone=bell(x,0,.038)*bell(z,1.382,.017)
 nosezone=bell(x,0,.022)*bell(z,1.414,.025)
 weights.append(frontal*(1-.93*max(eyezone,mouthzone))*(1-.82*nosezone))
for k in range(10):
 new=[]
 for i,co in enumerate(smooth_coords):
  if not adj[i] or weights[i]<.0001:new.append(co);continue
  avg=sum((smooth_coords[j] for j in adj[i]),Vector())/len(adj[i])
  new.append(co.lerp(avg,.23*weights[i]))
 smooth_coords=new
disps=[]
region={'below_1_348_unchanged':True,'max_m':0,'head_vertices_changed':0}
for i,co in enumerate(basis):
 x,y,z=co
 frontal=smooth(1.348,1.366,z)*(1-smooth(1.483,1.504,z))*smooth(.008,.052,-y)
 cheek=bell(abs(x),.046,.027)*bell(z,1.410,.030)
 lower=bell(abs(x),.036,.031)*bell(z,1.376,.029)
 nose=bell(x,0,.019)*bell(z,1.412,.023)
 ear=bell(abs(x),.080,.015)*bell(z,1.407,.035)
 # Protect both eye apertures and lower lip where shape keys need original rim placement.
 protect=1-.93*max(bell(abs(x),.031,.024)*bell(z,1.431,.019),bell(x,0,.036)*bell(z,1.382,.014))
 off=(smooth_coords[i]-co)
 # fuller connected malar plane, less bony/hard jaw, reduced nose tip prominence.
 off+=Vector((math.copysign(.0038,x)*cheek*frontal*protect,
              (-.0049*cheek+.0051*nose+.0011*lower)*frontal*protect,
              .0048*lower*frontal*protect))
 # Subtle bilateral ear lobes softened, not detached.
 if z>1.37 and abs(x)>.066:
  off.x-=math.copysign(.0025,x)*ear
 if z<=1.348:off=Vector((0,0,0))
 if off.length>.0135:off=off.normalized()*.0135
 if off.length>1e-7:region['head_vertices_changed']+=1
 region['max_m']=max(region['max_m'],off.length)
 disps.append(off)
# apply exactly the same coordinate sculpt to basis and each existing relative facial shape.
for key in orig_key:
 for i,off in enumerate(disps):
  if off.length_squared>1e-14:key.data[i].co+=off
body.data.update()
assert topo_before==(len(body.data.vertices),len(body.data.edges),len(body.data.polygons))
assert max((v.length for i,v in enumerate(disps) if basis[i].z<=1.348),default=0)<1e-12
skin_rest=[v.co.copy() for v in orig_key[0].data]
skin=BVHTree.FromPolygons(skin_rest,[tuple(p.vertices) for p in body.data.polygons])
# Keep source asset and actions but hide old groom as new independent sculpted shell replaces it.
for n in ['smooth swept silver scalp','distinct low bun','Lakshmi organic swept lock panels','Lakshmi attached silver strands and wisps','Lakshmi directional sculpted silver flyaway locks']:
 o=bpy.data.objects.get(n)
 if o:o.hide_render=True; o.hide_viewport=True
# Native palette material, not texture pasted over scalp.
def mat(n,rgba,rough=.70):
 m=bpy.data.materials.new(n);m.diffuse_color=(*rgba,1);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*rgba,1);bs.inputs['Roughness'].default_value=rough;bs.inputs['Specular IOR Level'].default_value=.20
 return m
hm=[mat('AA Native hair • '+n,c) for n,c in [('root graphite',(.088,.089,.090)),('dark silver',(.151,.153,.155)),('cool silver',(.224,.227,.227)),('soft glint',(.31,.308,.302)),('light wisp',(.42,.405,.37))]]
def new_mesh(n,verts,faces,mats,inds=None):
 mesh=bpy.data.meshes.new(n);mesh.from_pydata([tuple(v) for v in verts],[],faces);mesh.update()
 for matx in mats:mesh.materials.append(matx)
 for j,p in enumerate(mesh.polygons):
  p.use_smooth=True
  if inds:p.material_index=inds[j]
 o=panel.copy();o.data=mesh;o.name=n;o.animation_data_clear()
 for mod in list(o.modifiers):o.modifiers.remove(mod)
 o.hide_render=False;o.hide_viewport=False;col.objects.link(o)
 return o
CENTER=Vector((0,-.027,1.447))
def boundary(theta):
 front=(1-math.sin(theta))*.5
 side=abs(math.cos(theta))
 # front widowless softly irregular hairline; temple and back descend to nape.
 return 1.88-.63*front + .034*math.sin(theta*3+.5)+.018*math.sin(theta*7) + .07*side + .065*math.exp(-((math.cos(theta))/.24)**2)*front
def scalp_point(theta,phi,lift=0):
 ray=Vector((math.cos(theta)*math.sin(phi),math.sin(theta)*math.sin(phi),math.cos(phi))).normalized()
 hit,n,idx,dist=skin.ray_cast(CENTER,ray,.25)
 if hit is None:
  hit=CENTER+Vector((ray.x*.086,ray.y*.092,ray.z*.092))
 # Use outward radial rather than abrupt face polygon normal, prevents crown spikes.
 thick=.0018+.0030*(math.cos(phi*.83)**2)+.00035*math.sin(theta*5+phi*4)**2
 return hit+ray*(thick+lift)
# Single continuous organic scalp shell: no planar cap/trapezoids, custom hairline taper.
N=120; R=34; verts=[scalp_point(0,0,.001)]; faces=[]; mids=[]
for j in range(1,R+1):
 u=j/R
 for k in range(N):
  th=2*math.pi*k/N
  v=scalp_point(th,max(.003,boundary(th)*u))
  verts.append(v)
for k in range(N):faces.append((0,1+(k+1)%N,1+k));mids.append(1)
for j in range(R-1):
 for k in range(N):
  a=1+j*N+k;b=1+j*N+(k+1)%N;c1=b+N;d=a+N
  faces.append((a,b,c1,d));mids.append(1 if j<R-5 else 0)
shell=new_mesh('AA Native sculpted scalp shell • review',verts,faces,hm,mids)
# Native overlapping clumps: each is a swept width/crest/taper surface along skull.
# Orient toward nape progressively, retaining visible longitudinal silver clumps
# rather than horizontal striping. No UV texture or copied hair cap.
V=[]; F=[]; M=[]; NC=30; S=32; W=9
# Off-centre side-swept locks follow the forehead-to-nape part and fan outward.
# This geometry avoids the previous crown-to-fringe radial bangs.
def side_sweep(k,u,v=0,lift=0):
 side=-1 if k<15 else 1; k=k%15
 beta0=-1.20+2.83*k/14
 beta=beta0+.46*u*math.sin(max(0,1-(beta0+1.2)/3)*math.pi/2)
 beta+=v*.122*(.55+.45*math.sin(math.pi*u)**.42)
 alpha=.035+1.22*u
 # towards back the lock winds around crown towards the bun,
 # front locks gently end at temple, not dangling over forehead.
 direction=Vector((side*math.sin(alpha),math.sin(beta)*math.cos(alpha),math.cos(beta)*math.cos(alpha))).normalized()
 th=math.atan2(direction.y,direction.x);phi=math.acos(max(-1,min(1,direction.z)))
 ph=boundary(th)
 if phi>ph:phi=ph
 return scalp_point(th,phi,lift)
for k in range(NC):
 offset=len(V)
 for i in range(S):
  u=i/(S-1)
  for j in range(W):
   a=(j/(W-1))*2-1
   crest=max(0,1-a*a)**1.1
   lift=(.00045+(.0021+.0006*math.sin(k*.77))*crest)*math.sin(math.pi*u)**.75
   V.append(side_sweep(k,u,a,lift))
 for i in range(S-1):
  for j in range(W-1):
   a=offset+i*W+j
   F.append((a,a+1,a+W+1,a+W))
   M.append((2 if j in (2,3,4,5) else 1) if k%5 else (2 if j in (3,4) else 1))
locks=new_mesh('AA Native thirty sweep clumps • editable geometry',V,F,hm,M)
# Directional visible silver strands sculpted as actual narrow 3D curves on the sweep surfaces.
def curve_attach(name,paths,mats,width=.0005):
 cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=8;cu.bevel_depth=width;cu.bevel_resolution=2
 for m in mats:cu.materials.append(m)
 for ix,path in enumerate(paths):
  sp=cu.splines.new('POLY');sp.points.add(len(path)-1);sp.material_index=1 if ix%4 else 0
  for j,co in enumerate(path):
   sp.points[j].co=(*co,1);sp.points[j].radius=.22+.78*math.sin(math.pi*j/max(1,len(path)-1))**.40
 o=bpy.data.objects['Lakshmi attached silver strands and wisps'].copy();o.data=cu;o.name=name;o.animation_data_clear()
 for mo in list(o.modifiers):o.modifiers.remove(mo)
 o.hide_render=False;o.hide_viewport=False;col.objects.link(o);return o
paths=[]
for k in range(NC):
 for frac in [-.40,.05,.47]:
  pth=[]
  for i in range(28):
   u=.06+.88*i/27
   pth.append(side_sweep(k,u,frac,.00265*math.sin(math.pi*u)**.75+.00022))
  paths.append(pth)
hair_strands=curve_attach('AA Native longitudinal individual silver ridges',paths,[hm[2],hm[3]],.00037)
# New low bun: connected lobed ellipsoid plus coil strands; overlap with nape shell.
BC=Vector((0,.063,1.371)); RX,RY,RZ=.044,.037,.031
def bun_point(a,b,lift=0):
 lob=1+.055*math.sin(6*a+2.8*b)+.033*math.sin(4*b-3*a)
 v=Vector((RX*lob*math.cos(a)*math.sin(b),RY*lob*math.sin(a)*math.sin(b),RZ*lob*math.cos(b)))
 return BC+v+v.normalized()*lift
vv=[]; ff=[]; ii=[]; Q=64; K=29
for j in range(K):
 b=.001+math.pi*.999*j/(K-1)
 for k in range(Q):vv.append(bun_point(k*math.tau/Q,b))
for j in range(K-1):
 for k in range(Q):
  a=j*Q+k;b=j*Q+(k+1)%Q;ff.append((a,b,b+Q,a+Q));ii.append(1+(k//5+j//4)%2)
bun=new_mesh('AA Native connected low sculpted bun',vv,ff,hm,ii)
bp=[]
for k in range(16):
 path=[]
 for j in range(38):
  u=j/37;b=.14+(math.pi-.28)*u
  a=k*math.tau/16+1.8*u
  path.append(bun_point(a,b,.0009))
 bp.append(path)
curve_attach('AA Native bun interleaved ridge coils',bp,[hm[2],hm[3]],.00070)
# Replace only iris/pupil caps for neutral design review; actual original eyelid and
# white spherical eye geometry untouched. New caps hug original eye's ellipsoid.
eyemat=[mat('AA iris outer',(.045,.025,.018)),mat('AA iris chestnut',(.19,.085,.031)),mat('AA iris warm reflection',(.35,.17,.058)),mat('AA pupil',(.012,.008,.007)),mat('AA soft eye catchlight',(.92,.88,.73),.28)]
eye_report=[]
for side in ['r','l']:
 eyeb=bpy.data.objects[side+' original eyeball']
 for oldname in [side+' warm iris',side+' pupil']:
  old=bpy.data.objects[oldname];old.hide_render=True;old.hide_viewport=True
 xyz=[v.co for v in eyeb.data.vertices];mn=Vector(tuple(min(v[i] for v in xyz) for i in range(3)));mx=Vector(tuple(max(v[i] for v in xyz) for i in range(3)))
 center=(mn+mx)/2;rad=(mx-mn)/2
 verts=[];faces=[];inds=[]; nr=9; na=64
 def point(x,z):
  q=max(.005, 1-(x/rad.x)**2-(z/rad.z)**2)
  return Vector((center.x+x,center.y-rad.y*math.sqrt(q)-.00018,center.z+z))
 for ring in range(nr+1):
  u=ring/nr
  for j in range(na):a=math.tau*j/na; verts.append(point(.0098*u*math.cos(a),.0102*u*math.sin(a)))
 for ring in range(nr):
  for j in range(na):
   k=ring*na+j;l=ring*na+(j+1)%na;faces.append((k,l,l+na,k+na))
   inds.append(3 if ring<4 else 0 if ring==nr-1 else 1+(j//7+ring)%2)
 io=new_mesh('AA neutral iris lens '+side,verts,faces,eyemat,inds)
 # New very small reflective shapes, native curved geometry on the lens.
 for spot,(ox,oz,r) in enumerate([(-.0034,.0042,.00155),(.0034,-.0032,.00072)]):
  spv=[point(ox,oz)+Vector((0,-.00012,0))];spf=[]
  for j in range(24):
   a=j*math.tau/24;spv.append(point(ox+r*math.cos(a),oz+r*.8*math.sin(a))+Vector((0,-.00012,0)))
  for j in range(24):spf.append((0,1+j,1+(j+1)%24))
  new_mesh('AA eye glint '+side+str(spot),spv,spf,[eyemat[-1]])
 eye_report.append({'side':side,'original_eyeball_bounds':[list(mn),list(mx)],'iris_diameter_mm':[19.6,20.4]})
# Art direction finishes: soft cel shading without changing approved saree border geometry.
skinmat=body.data.materials[0]
for node in skinmat.node_tree.nodes:
 if node.type=='BUMP':node.inputs['Strength'].default_value=.016
 if node.type=='VALTORGB' and len(node.color_ramp.elements)>=2:
  node.color_ramp.elements[0].color=(.92,.91,.88,1)
  node.color_ramp.elements[1].color=(1,.99,.96,1)
 if node.type=='MIX_RGB' and node.blend_type=='MULTIPLY':node.inputs[0].default_value=.25
# Visible brow and age details retained, but softened thin actual curves, keep age readable.
for ob in col.objects:
 if ob.type=='CURVE' and ob.name.startswith(('Fine lower eye crease','Soft smile fold')):
  ob.data.bevel_depth*=.55
# No change to prior garment/hands/base objects. Existing mesh fingerprint check.
unchanged=all(fingerprint(bpy.data.objects[n])==h for n,h in other_hash.items() if bpy.data.objects.get(n))
assert unchanged
# Save exact candidate with original scene/actions before temporary isolated diagnostics.
s.frame_set(16);bpy.context.view_layer.update()
out=D/'Ammamma_Native_Stylized_Sculpt_V2_REVIEW.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
report={'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'candidate_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'body_connected_topology':list(topo_before),'all_original_other_mesh_coordinates_unchanged':unchanged,'face_sculpt':region,'shape_keys_preserved':[k.name for k in orig_key],'new_hair_shell_mesh':[len(verts) for verts in [shell.data.vertices]],'new_hair_clumps':NC,'hair_clump_vertices':len(V),'new_bun_vertices':len(vv),'eye_iris':eye_report,'approval':False,'scope':'Native standalone static character stylization review only. Hair/iris newly constructed; no animation-motion validation, source rig and existing garments preserved.'}
(D/'sculpt_report.json').write_text(json.dumps(report,indent=2))
# Temporary clean model-view scene. Do not save temporary hidden actors/lights or static pose.
keep={o.name for o in col.objects}
for o in s.objects:
 if o.type not in ('CAMERA','LIGHT') and o.name not in keep:
  o.animation_data_clear();o.hide_render=True
for o in s.objects:
 if o.type=='LIGHT':o.hide_render=True
# Neutral original facial expression values (temporary sheet only).
if body.data.shape_keys.animation_data:body.data.shape_keys.animation_data_clear()
for key in orig_key:
 if key.name!='Basis':key.value=0
for name,value in [('Connected upper lid aperture • anatomical rim',.80),('Warm reassurance expression',.55),('Bilabial lip closure',.55),('Tender listening • connected brow lip corners',.14)]:
 if name in orig_key:orig_key[name].value=value
s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.25,.27,.30,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.85
def area(name,loc,energy,size,color):
 d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.shape='DISK';d.size=size;d.color=color;o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=loc;return o
bpy.context.view_layer.update()
hbone=rig.pose.bones['head'];T=rig.matrix_world@hbone.matrix@hbone.bone.matrix_local.inverted()
target=T@Vector((0,-.02,1.429))
for nm,ofs,en,sz,color in [('AA key',(.4,-1.35,.9),155,1.8,(1,.90,.79)),('AA fill',(-.7,-1.12,.20),100,2.0,(.83,.90,1)),('AA rim',(0,1.1,1.30),115,1.4,(1,.82,.65))]:
 o=area(nm,target+(T.to_3x3()@Vector(ofs)),en,sz,color);o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
camera=bpy.data.objects.new('AA review camera',bpy.data.cameras.new('AA review camera'));s.collection.objects.link(camera);s.camera=camera
camera.data.type='ORTHO';camera.data.ortho_scale=.36
s.render.engine='CYCLES';s.cycles.samples=32;s.cycles.use_denoising=False;s.render.resolution_x=420;s.render.resolution_y=520;s.render.resolution_percentage=100;s.render.use_sequencer=False
s.render.image_settings.file_format='PNG';s.render.film_transparent=False
for label,ang in [('front_close_v2',0)]:
 a=math.radians(ang);dr=(T.to_3x3()@Vector((math.sin(a),-math.cos(a),.02))).normalized()
 camera.location=target+dr*1.0;camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
 s.render.filepath=str(D/(label+'.png'));bpy.ops.render.render(write_still=True);print('RENDERED',label,flush=True)
