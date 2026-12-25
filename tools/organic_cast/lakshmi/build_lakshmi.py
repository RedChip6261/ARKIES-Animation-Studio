import bpy, math, numpy as np, pathlib, json, hashlib
from mathutils import Vector
from collections import defaultdict
P=pathlib.Path(__file__).resolve().parent; A=P/'assets'; O=P/'output'; O.mkdir(exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
v=[];gs=defaultdict(list);g=''
for l in (A/'base.obj').read_text().splitlines():
 if l.startswith('v '):v.append([float(f) for f in l.split()[1:4]])
 elif l.startswith('g '):g=l.split()[1]
 elif l.startswith('f '):gs[g].append(tuple(int(c.split('/')[0])-1 for c in l.split()[1:]))
v=np.array(v)
weights={'asian-female-old':.52,'caucasian-female-old':.30,'african-female-old':.18,'universal-female-old-minmuscle-maxweight':.18,'head-round':.16,'head-age-incr':.42,'head-fat-incr':.12}
for n,w in weights.items():
 path=A/(n+'.target')
 if not path.exists() or path.stat().st_size<100:continue
 for l in path.read_text().splitlines():
  if l and l[0].isdigit():
   i,*d=l.split();v[int(i)]+=np.array(d,float)*w
allbody=np.unique(np.array(gs['body']).ravel()); lo=v[allbody,1].min();hi=v[allbody,1].max();scale=1.52/(hi-lo)
x=v[:,0]*scale; z=(v[:,1]-lo)*scale; y=-(v[:,2]-.85)*scale
# upper body forward curvature, same transform for joint and helper geometry.
y-=np.maximum(z-.86,0)**1.6*.11
V=np.stack((x,y,z),1)
def mat(n,c,r=.8,metal=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=r;bs.inputs['Metallic'].default_value=metal;return m
skin=mat('warm weathered bronze skin',(.34,.16,.075),.72); green=mat('faded deep forest handloom',(.075,.23,.112)); border=mat('muted ochre woven edging',(.48,.27,.085)); blouse=mat('dark green cotton blouse',(.038,.12,.06)); hair=mat('silver white hair',(.62,.60,.54),.62); white=mat('eye sclera',(.68,.61,.51),.35); iris=mat('dark brown iris',(.035,.012,.006),.28); pupil=mat('pupil',(.006,.004,.003),.25); lip=mat('lip dark sienna',(.24,.078,.047),.7); brow=mat('grey brows',(.37,.33,.29)); gold=mat('aged brass',(.48,.28,.09),.35,.65)
def obj(n,verts,faces,m):
 mesh=bpy.data.meshes.new(n);mesh.from_pydata(verts,[],faces);mesh.update();o=bpy.data.objects.new(n,mesh);bpy.context.collection.objects.link(o);o.data.materials.append(m)
 for p in mesh.polygons:p.use_smooth=True
 return o
def subset(n,faces,m,off=0):
 ix=sorted(set(i for f in faces for i in f));d={i:k for k,i in enumerate(ix)};o=obj(n,V[ix],[[d[i] for i in f] for f in faces],m)
 if off:
  o.data.update()
  for vert in o.data.vertices:vert.co+=vert.normal*off
 return o
body=subset('Lakshmi unique elderly female body',gs['body'],skin)
# use actual conformed helper and select torso and upper sleeves, preserve modest coverage.
f=[]
for face in gs['helper-tights']:
 a=V[list(face)];c=a.mean(0)
 if .84<c[2]<1.37 and abs(c[0])<.24 and not (c[2]>1.28 and abs(c[0])<.065):f.append(face)
top=subset('blouse',f,blouse,.008)
skirt=subset('sari lower wrap - conformed cloth',gs['helper-skirt'],green,.016)
# tighten hem, extend to ankles, pleat volume at front
for vert in skirt.data.vertices:
 c=vert.co
 c.z=.09+(c.z-.12)*1.06
 c.x*=1.12;c.y*=1.10
 if c.y<-.02:c.y-=.009*(1+math.sin(c.x*190))
skirt.data.materials.append(border)
for poly in skirt.data.polygons:
 if sum(skirt.data.vertices[k].co.z for k in poly.vertices)/len(poly.vertices)<.14:poly.material_index=1
# wrap pallu along diagonal actual torso-front raycast.
def front(x,z):
 hit,point,_,_=body.ray_cast(Vector((x,-2,z)),Vector((0,1,0)))
 hit2,p2,_,_=top.ray_cast(Vector((x,-2,z)),Vector((0,1,0)))
 return min(point.y if hit else -.04,p2.y if hit2 else .1)
verts=[];faces=[]
for j in range(28):
 t=j/27
 for k in range(11):
  u=k/10-.5;x=-.12+.239*t+u*.145;z=.90+.388*t-u*.035
  verts.append((x,front(x,z)-.024-.003*math.sin(k*1.8),z))
for j in range(27):
 for k in range(10):
  i=j*11+k;faces.append((i,i+1,i+12,i+11))
pallu=obj('sari pleated diagonal pallu',verts,faces,green);pallu.data.materials.append(border)
for p in pallu.data.polygons:p.material_index=int(p.index%10 in (0,9))
# shoulder-tail fabric drape down back
verts=[];faces=[]
for j in range(25):
 t=j/24
 for k in range(9):
  u=k/8-.5;verts.append((.12+u*.14,t*.018+.09+.008*math.sin(k*1.9),1.29-.44*t))
for j in range(24):
 for k in range(8):
  i=j*9+k;faces.append((i,i+1,i+10,i+9))
tail=obj('pallu trailing behind left shoulder',verts,faces,green);tail.data.materials.append(border)
for p in tail.data.polygons:p.material_index=int(p.index%8 in (0,7))
# body conform scalp from own face surface, hairline lower at sides and back
hairfaces=[]
for face in gs['body']:
 a=V[list(face)];c=a.mean(0)
 if c[2]>1.465 or (c[2]>1.375 and c[1]>.017 and abs(c[0])<.082):
  hairfaces.append(face)
# Smooth radial scalp conforming to the head, with authentic swept hairline.
hverts=[];hfaces=[];rings=18;sides=64
for j in range(rings):
 t=j/(rings-1)
 for k in range(sides):
  th=math.tau*k/sides;frontness=max(0,-math.sin(th));backness=max(0,math.sin(th))
  line=1.414+.045*frontness-.053*backness+.003*math.cos(2*th)
  z=line+(1.516-line)*t
  dx,dy=math.cos(th),math.sin(th);center=Vector((0,-.021,z));ray=Vector((dx,dy,0))
  hit,pt,_,_=body.ray_cast(center+ray*.24,-ray)
  if hit:pos=pt+ray*(.004+.002*math.sin(math.pi*t))
  else:pos=center+ray*(.003+.025*(1-t))
  pos.z+=.003
  hverts.append(pos)
for j in range(rings-1):
 for k in range(sides):
  i=j*sides+k;q=j*sides+(k+1)%sides
  hfaces.append((i,q,q+sides,i+sides))
hfaces.append(tuple(range((rings-1)*sides,rings*sides)))
cap=obj('smooth swept silver scalp',hverts,hfaces,hair)

def sphere(n,at,sc,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,location=at);o=bpy.context.object;o.name=n;o.scale=sc;o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=True
 return o
headcenter=V[np.unique(np.array(gs['joint-head']).ravel())].mean(0)
bun=sphere('distinct low bun',(0,.06,1.365),(.048,.037,.035),hair)
# eyelid opening supplied by original topology; eye helpers, pupils oriented toward -Y
for side in ['l','r']:
 e=subset(side+' original eyeball',gs[f'helper-{side}-eye'],white)
 a=V[np.unique(np.array(gs[f'helper-{side}-eye']).ravel())];center=a.mean(0);fr=a[:,1].min()
 sphere(side+' warm iris',(center[0],fr-.0005,center[2]),(.0052,.002,.0054),iris)
 sphere(side+' pupil',(center[0],fr-.002,center[2]),(.0024,.001,.0025),pupil)
def curve(n,points,m,r=.0015):
 c=bpy.data.curves.new(n,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=2;s=c.splines.new('POLY');s.points.add(len(points)-1)
 for q,xyz in zip(s.points,points):q.co=(*xyz,1)
 o=bpy.data.objects.new(n,c);bpy.context.collection.objects.link(o);o.data.materials.append(m);return o
red=mat('vermilion bindi',(.40,.035,.016));sphere('bindi',(0,front(0,1.452)-.003,1.452),(.004,.0018,.004),red)
for side in [-1,1]:
 pts=[]
 for j in range(11):
  t=j/10;x=side*(.011+.039*t);z=1.431+.009*math.sin(math.pi*t);pts.append((x,front(x,z)-.002,z))
 curve('soft grey eyebrow',pts,brow,.0009)
crease=mat('subtle warm skin fold',(.23,.101,.043),.82)
for side in [-1,1]:
 for q in range(2):
  pts=[]
  for k in range(12):
   t=k/11;x=side*(.038+.015*t);z=1.407-q*.003-.007*t;pts.append((x,front(x,z)-.0003,z))
  curve('outer eye age crease',pts,crease,.0003)
 pts=[]
 for k in range(15):
  t=k/14;x=side*(.016+.015*t);z=1.389-.031*t;pts.append((x,front(x,z)-.0002,z))
 curve('nasolabial age fold',pts,crease,.00033)
# side hair strands follow actual cap top, slight directional texture
for side in [-1,1]:
 for j in range(8):
  pts=[]
  for k in range(20):
   t=k/19;ang=math.pi*.08+math.pi*.70*t;x=side*((.018+j*.004)*math.sin(ang));z=1.491-.105*t; y=.025+.055*t
   pts.append((x,y,z))
  curve('swept silver strand',pts,hair,.0011)
# bind body to a physically meaningful skeleton with deterministic 4-nearest bone weights
J={n[6:]:Vector(V[np.unique(np.array(q).ravel())].mean(0)) for n,q in gs.items() if n.startswith('joint-') and q}
for side in ['l','r']:
 j=J[side+'-hand']; e=J[side+'-elbow']; axis=(j-e).normalized()
 for k in range(2):
  at=j-axis*(.010+.006*k);bpy.ops.mesh.primitive_torus_add(major_segments=32,minor_segments=8,location=at,major_radius=.027,minor_radius=.003);o=bpy.context.object;o.name=side+' aged brass bangle';o.rotation_euler=axis.to_track_quat('Z','Y').to_euler();o.data.materials.append(gold)
armature=bpy.data.armatures.new('Lakshmi deform skeleton');rig=bpy.data.objects.new('Lakshmi armature',armature);bpy.context.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
bones={}
def bone(n,a,b,parent=None):
 if a not in J or b not in J:return
 x=armature.edit_bones.new(n);x.head=J[a];x.tail=J[b]
 if (x.tail-x.head).length<.0001:x.tail.z+=.01
 if parent in bones:x.parent=bones[parent]
 bones[n]=x
bone('pelvis','pelvis','spine-4')
last='pelvis'
for a,b in [('spine-4','spine-3'),('spine-3','spine-2'),('spine-2','spine-1'),('spine-1','neck'),('neck','head')]:bone(a,a,b,last);last=a
# head extends toward crown; use temp edit bone
x=armature.edit_bones.new('head');x.head=J['head'];x.tail=(0,J['head'].y,1.51);x.parent=bones['neck'];bones['head']=x
for side in ['l','r']:
 for n,a,b,pa in [('upper_arm','shoulder','elbow','spine-1'),('forearm','elbow','hand','upper_arm'),('hand','hand','finger-3-1','forearm'),('thigh','upper-leg','knee','pelvis'),('shin','knee','ankle','thigh'),('foot','ankle','foot-2','shin')]:bone(side+'-'+n,side+'-'+a,side+'-'+b,pa if pa in ('pelvis','spine-1') else side+'-'+pa)
 for f in range(1,6):
  for d in range(1,4):
   bone(f'{side}-finger-{f}-{d}',f'{side}-finger-{f}-{d}',f'{side}-finger-{f}-{d+1}',f'{side}-finger-{f}-{d-1}' if d>1 else side+'-hand')
bpy.ops.object.mode_set(mode='OBJECT')
# vectorized distance to segments; weights strictly normalized
deform=[b for b in armature.bones]
names=[b.name for b in deform];a=np.array([b.head_local[:] for b in deform]);b=np.array([b.tail_local[:] for b in deform]);delta=b-a;ll=(delta*delta).sum(1).clip(1e-8,None)
for o in [body,top,skirt,pallu,tail,cap,bun]:
 pts=np.array([o.matrix_world@vv.co for vv in o.data.vertices]);ng=len(pts)
 if not ng:continue
 gs2=[o.vertex_groups.new(name=n) for n in names]
 for start in range(0,ng,1200):
  p=pts[start:start+1200,None,:];t=((p-a)*delta).sum(2)/ll;ds=np.linalg.norm(p-(a+t.clip(0,1)[:,:,None]*delta),axis=2);indices=np.argsort(ds,axis=1)[:,:4]
  for row,inds in enumerate(indices):
   w=1/(ds[row,inds]+.012)**4;w/=w.sum()
   for n,mass in zip(inds,w):gs2[n].add([start+row],float(mass),'REPLACE')
 mod=o.modifiers.new('actual skin deformation','ARMATURE');mod.object=rig
# Camera scene and rendered draft. Retain neutral geometry, no fake rig motion proof.
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=False;s.render.resolution_x=600;s.render.resolution_y=800;s.render.resolution_percentage=100;s.render.threads_mode='FIXED';s.render.threads=2
s.world.color=(.24,.24,.24)
def aim(o,pt):o.rotation_euler=(Vector(pt)-o.location).to_track_quat('-Z','Y').to_euler()
for n,loc,pow,size in [('key',(2,-3,3),330,3),('fill',(-2,-2,2),140,3),('rim',(0,2,3),220,2)]:
 d=bpy.data.lights.new(n,'AREA');d.energy=pow;d.size=size;o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=loc;aim(o,(0,0,.9))
camd=bpy.data.cameras.new('review');cam=bpy.data.objects.new('review',camd);s.collection.objects.link(cam);s.camera=cam;camd.type='ORTHO';s.render.image_settings.file_format='PNG'
for name,ang,scale,target in [('front',0,1.77,.76),('threequarter',35,1.77,.76),('face',12,.37,1.405)]:
 th=math.radians(ang);cam.location=(4*math.sin(th),-4*math.cos(th),target);aim(cam,(0,0,target));camd.ortho_scale=scale;s.render.filepath=str(O/(name+'.png'));bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(O/'Lakshmi_draft.blend'))
data={'identity':'lakshmi','height_m':1.52,'body_vertices':len(body.data.vertices),'body_faces':len(body.data.polygons),'bones':len(names),'bound_vertices':len(body.data.vertices),'license':'CC0 1.0 MakeHuman assets a8bc2d54ff0ac92e78ff71431b1023eda42bf482','morph_weights':weights,'verified':'skin weights present; animated deformation not yet reviewed'}
(O/'qa.json').write_text(json.dumps(data,indent=2))
