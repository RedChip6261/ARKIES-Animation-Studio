"""Replace conspicuous geometric placeholders with original functional landmark props in actual family scenes."""
import bpy,json,hashlib,pathlib,sys,math
from mathutils import Vector
B=pathlib.Path(__file__).resolve().parents[1];fam=sys.argv[sys.argv.index('--')+1];assert fam in ('canal','fortress_gate','observatory','ancestral');R=B/'families'/fam
qa=json.loads((R/'QA.json').read_text());s=bpy.context.scene;meshdata=json.loads((R/'ThreeMesh.json').read_text());meta=json.loads((B.parent/'places_recovery/generated/metadata'/(qa['representative_occurrence']+'_Place.json')).read_text());f={i['id']:i for i in meta['layout']['features']};G={}
def pos(a):return a['x']+a['w']/2-6,4-a['y']-a['h']/2
def add(k,m,v,fs):
 key=k+' | '+m;a,b=G.setdefault(key,[[],[]]);off=len(a);a.extend(v);b.extend(tuple(x+off for x in p) for p in fs)
def box(k,m,x,y,z,w,d,h):
 add(k,m,[(x+i*w/2,y+j*d/2,z+t*h) for t in (0,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def rod(k,m,a,b,r,n=12):
 a,b=Vector(a),Vector(b);d=(b-a).normalized();u=d.cross(Vector((1,0,0)) if abs(d.x)<.9 else Vector((0,1,0))).normalized();v=d.cross(u);pts=[tuple(p+r*(math.cos(i*math.tau/n)*u+math.sin(i*math.tau/n)*v)) for p in (a,b) for i in range(n)]
 add(k,m,pts,[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
def ring(k,m,center,normal,R,r,n=32):
 c=Vector(center);d=Vector(normal).normalized();u=d.cross(Vector((1,0,0)) if abs(d.x)<.9 else Vector((0,1,0))).normalized();v=d.cross(u);pts=[]
 for i in range(n):
  a=i*math.tau/n;rad=math.cos(a)*u+math.sin(a)*v
  for j in range(8):
   b=j*math.tau/8;pts.append(tuple(c+(R+r*math.cos(b))*rad+r*math.sin(b)*d))
 add(k,m,pts,[(i*8+j,((i+1)%n)*8+j,((i+1)%n)*8+(j+1)%8,i*8+(j+1)%8) for i in range(n) for j in range(8)])
def remove(prefix):
 for o in list(s.objects):
  if o.name.startswith(prefix):bpy.data.objects.remove(o,do_unlink=True)
 meshdata['meshes']=[g for g in meshdata['meshes'] if not g['group'].startswith(prefix)]
def getmat(m):
 q=bpy.data.materials.get('Place PBR | '+m)
 if not q:q=bpy.data.materials.new('Landmark addition | '+m);q.diffuse_color={'wood':(.20,.11,.05,1),'wood_hi':(.36,.20,.085,1),'stone':(.32,.32,.28,1),'stone_dark':(.15,.15,.13,1),'plaster':(.47,.37,.25,1),'dark':(.06,.075,.10,1),'bronze':(.22,.12,.065,1),'gold':(.48,.26,.095,1),'stone_pale':(.5,.46,.35,1)}.get(m,(.3,.27,.22,1))
 return q
if fam=='canal':
 remove('P07 Boat position');a=f['P07'];xx,yy=pos(a);w,d=a['w'],a['h'];N=40;M=7;v=[]
 # Continuous open hull surface (outer skin), pointed bow and stern. Bottom intersects water,
 # top gunwale above it; thickness is actual modifier, not a floating solid wooden rectangle.
 for j in range(M+1):
  t=j/M;z=-.065+.31*t
  for i in range(N):
   ang=math.tau*i/N;sy=math.cos(ang);sx=math.sin(ang)*(1-.25*abs(sy));fac=.35+.65*t
   v.append((xx+w*.5*sx*fac,yy+d*.5*sy*(.8+.2*t),z+.052*abs(sy)**4))
 fs=[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for j in range(M) for i in range(N)]
 fs.append(tuple(range(N-1,-1,-1)));add('P07 Boat hull continuous open wooden skin','wood',v,fs)
 for i in range(N):
  a0=v[M*N+i];a1=v[M*N+(i+1)%N];rod('P07 Boat connected gunwale','wood_hi',a0,a1,.026,8)
 for dy in (-.38,0,.38):box('P07 Boat seat','wood_hi',xx,yy+dy,.15,w*.78,.15,.045)
 box('P07 Boat floor boards','wood_hi',xx,yy,.022,w*.43,d*.65,.045)
elif fam=='fortress_gate':
 remove('P04 Gate barrier');a=f['P04'];xx,yy=pos(a);w,d,h=a['w'],a['h'],a['height'];front=yy-d*.5
 # Connected twin wooden leaves; aligned with original piers. Two leaves separated by a narrow true seam.
 for sign in (-1,1):
  center=xx+sign*w/4;leafw=w/2-.024
  for j in range(10):
   x=center-leafw/2+(j+.5)*leafw/10
   box('P04 Gate individually fitted planks','wood',x,yy,0,leafw/10-.004,d*.82,h)
  for zz in (.38,1.42,2.20):
   box('P04 Gate horizontal iron bands','dark',center,front-.016,zz,leafw,.048,.12)
   for j in range(5):
    x=center-leafw*.42+j*leafw*.21
    rod('P04 Gate metal bolt heads','bronze',(x,front-.046,zz+.06),(x,front-.070,zz+.06),.033,10)
  ring('P04 Gate bronze pull rings','bronze',(xx+sign*.26,front-.08,1.25),(0,1,0),.11,.022)
 box('P04 Gate upper timber lintel','wood_hi',xx,yy,h,w+.06,d+.10,.15)
elif fam=='observatory':
 remove('P03 Sight-axis instrument');a=f['P03'];xx,yy=pos(a);w,d=a['w'],a['h'];z=.25
 # Functional-looking bronze sight axis for stellar observations. Length/position exact;
 # two supporting feet, raised longitudinal rail, visible circular sight and graduated outer arc.
 for off in (-d*.35,d*.35):
  box('P03 Sight axis stone footing','stone',xx,yy+off,z,w,d*.11,.13)
  rod('P03 Sight axis bronze support','bronze',(xx,yy+off,z+.13),(xx,yy+off,z+.52),.08)
 rod('P03 Sight axis precision rail','bronze',(xx,yy-d*.47,z+.53),(xx,yy+d*.47,z+.53),.055)
 for off in (-d*.38,d*.34):
  ring('P03 Sight axis circular aiming aperture','bronze',(xx,yy+off,z+.87),(0,1,0),.27,.029)
  for dx in (-.19,.19):rod('P03 Sight axis ring support','bronze',(xx+dx,yy+off,z+.67),(xx,yy+off,z+.52),.026)
 ring('P03 Sight axis central graduated circle','gold',(xx,yy,z+.58),(1,0,0),.39,.024)
 for i in range(24):
  t=i*math.tau/24;rod('P03 Sight axis engraved graduation','dark',(xx,yy+.36*math.cos(t),z+.58+.36*math.sin(t)),(xx,yy+.40*math.cos(t),z+.58+.40*math.sin(t)),.009,6)
else:
 a=f['P03'];xx,yy=pos(a);front=yy-a['h']/2-.018;w=a['w'];h=a['height']
 # Original abstract stone relief motif, no unverified cultural icon or text. Preserve slab.
 for xx2 in (xx-w*.43,xx+w*.43):box('P03 Carved relief recessed border','stone_dark',xx2,front,.46,.055,.04,h*.65)
 for zz in (.46,1.40):box('P03 Carved relief lintel line','stone_pale',xx,front,zz,w*.89,.035,.045)
 ring('P03 Abstract circular carved medallion','stone_pale',(xx,front-.019,.94),(0,1,0),.28,.025)
 for i in range(12):
  be=i*math.tau/12;rod('P03 Abstract radial carving','stone_pale',(xx+.13*math.cos(be),front-.025,.94+.13*math.sin(be)),(xx+.25*math.cos(be),front-.025,.94+.25*math.sin(be)),.018,6)
for k,(v,fs) in G.items():
 m=k.split(' | ')[-1];mat=getmat(m);me=bpy.data.meshes.new(k);me.from_pydata(v,[],fs);me.update();o=bpy.data.objects.new(k,me);bpy.context.collection.objects.link(o);me.materials.append(mat)
 if 'hull continuous' in k:
  mod=o.modifiers.new('Working hull thickness','SOLIDIFY');mod.thickness=.025
  for p in me.polygons:p.use_smooth=True
 else:
  mod=o.modifiers.new('Hand-finished joins','BEVEL');mod.width=.006;mod.segments=2
 tri=[]
 for p in fs:
  for j in range(1,len(p)-1):tri.extend((p[0],p[j],p[j+1]))
 meshdata['meshes'].append({'group':k,'material':m,'color':[round(x,4) for x in mat.diffuse_color[:3]],'vertices_mm':[round(q*1000) for xyz in v for q in xyz],'indices':tri})
(R/'ThreeMesh.json').write_text(json.dumps(meshdata,separators=(',',':')));s.render.filepath=str(R/'Hero.png');s.cycles.samples=8;s.cycles.use_denoising=True;bpy.ops.render.render(write_still=True)
qa['actual_render_sha256']=hashlib.sha256((R/'Hero.png').read_bytes()).hexdigest();qa['vertices']=sum(len(m['vertices_mm'])//3 for m in meshdata['meshes']);qa['correction_script_sha256']=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest();qa['correction']={'canal':'Actual open wooden boat hull at exact boat footprint, connected gunwale and seats instead of floating rectangular timber block.','fortress_gate':'Proper fitted twin plank leaves, physical seam, iron bands, bronze fasteners and pull rings replace featureless slab; original gate barrier dimensions retained.','observatory':'Supported bronze sight axis with circular apertures and engraved graduation replaces rectangular block; exact instrument footprint retained.','ancestral':'Original abstract non-text carved medallion and border added to existing slab; no assumed identity or religious icon.'}[fam]
(R/'QA.json').write_text(json.dumps(qa,indent=2));s.render.filepath='//Hero.png';bpy.ops.wm.save_as_mainfile(filepath=str(R/'Family.blend'),compress=True);print('LANDMARK_TARGETED_FIX',fam,flush=True)
