"""Correct visually failed structural barriers and enclosed fortress/council chambers.
All additions are original native Blender geometry on unapproved family drafts."""
import bpy,json,hashlib,pathlib,sys,math
from mathutils import Vector
B=pathlib.Path(__file__).resolve().parents[1];fam=sys.argv[sys.argv.index('--')+1];assert fam in ('fortress_prison','fortress_corridor','fortress_hidden','city_council');R=B/'families'/fam
qa=json.loads((R/'QA.json').read_text());s=bpy.context.scene;meshdata=json.loads((R/'ThreeMesh.json').read_text());meta=json.loads((B.parent/'places_recovery/generated/metadata'/(qa['representative_occurrence']+'_Place.json')).read_text());f={i['id']:i for i in meta['layout']['features']};floor=f['P01'];x1=floor['x']-6;x2=x1+floor['w'];y2=4-floor['y'];y1=y2-floor['h'];cx=(x1+x2)/2;cy=(y1+y2)/2
G={}
def pos(a):return a['x']+a['w']/2-6,4-a['y']-a['h']/2
def add(k,m,v,fs):
 key=k+' | '+m;a,b=G.setdefault(key,[[],[]]);off=len(a);a.extend(v);b.extend(tuple(x+off for x in p) for p in fs)
def box(k,m,x,y,z,w,d,h):
 add(k,m,[(x+i*w/2,y+j*d/2,z+t*h) for t in (0,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def getmat(m):
 q=bpy.data.materials.get('Place PBR | '+m)
 if not q:q=bpy.data.materials.new('Hall addition | '+m);q.diffuse_color={'wood':(.20,.11,.05,1),'wood_hi':(.36,.20,.085,1),'stone':(.32,.32,.28,1),'stone_dark':(.15,.15,.13,1),'plaster':(.47,.37,.25,1),'dark':(.06,.075,.10,1),'bronze':(.22,.12,.065,1),'torch':(.85,.32,.04,1)}.get(m,(.3,.27,.22,1))
 return q
if fam=='fortress_prison':
 for o in list(s.objects):
  if o.name.startswith('P06 Barrier / grille'):bpy.data.objects.remove(o,do_unlink=True)
 meshdata['meshes']=[g for g in meshdata['meshes'] if not g['group'].startswith('P06 Barrier / grille')]
 a=f['P06'];xx,yy=pos(a);w=a['w'];h=a['height']
 # actual open iron/wood grille with physical bars connected to rails and jambs at exact plan position
 for i in range(17):
  x=xx-w*.49+i*w*.98/16; box('P06 Open grille vertical bar','wood',x,yy,.06,.09,.075,h-.10)
 for z in (.08,h-.11):box('P06 Open grille horizontal rail','wood_hi',xx,yy,z,w,.12,.12)
 for off in (-w/2,w/2):box('P06 Open grille frame post','wood_hi',xx+off,yy,0,.20,.19,h+.15)
 # mid seam and hinge, no physical action intended.
 box('P06 Open grille center frame','wood_hi',xx,yy,.0,.14,.16,h)
if fam in ('fortress_prison','fortress_corridor','fortress_hidden'):
 z=f['P02']['height'];w=x2-x1+.50
 # true barrel vault with weathered uneven arc and connected stone ribs. Interior underside;
 # no giant flat cap pasted onto sky. Walls top supports exact footprint.
 nx=24;ny=10;v=[]
 for j in range(ny+1):
  yy=y1+(y2-y1)*j/ny
  for i in range(nx+1):
   t=math.pi*i/nx;xx=cx+w/2*math.cos(t);zz=z+.78*math.sin(t)+.06*math.sin(i*2.1+j*.9);v.append((xx,yy,zz))
 fs=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]
 add('Connected irregular vaulted stone ceiling','dark',v,fs)
 # support ribs and roof rim: arched rectangular radial stones with no unsupported apparent fragments
 for j in range(4):
  yy=y1+(j+.5)*(y2-y1)/4
  for i in range(12):
   t0=math.pi*i/12;t1=math.pi*(i+1)/12
   pts=[(cx+(w/2-ra)*math.cos(t),yy+dy,z+(.78-ra*.42)*math.sin(t)) for dy in (-.10,.10) for ra,t in ((.04,t0),(.04,t1),(.15,t1),(.15,t0))]
   add('Vault stone ribs','stone_dark',pts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
else:
 z=f['P07']['height'];floorz=floor['height']
 for yy in (y1+.45,cy,y2-.35):
  for xx in (x1+.35,x2-.35):
   box('Council stone pillar plinth','stone_dark',xx,yy,floorz,.51,.51,.19);box('Council stone pillar shaft','stone',xx,yy,floorz+.19,.34,.34,z-floorz-.35);box('Council stone pillar capital','stone',xx,yy,z-.16,.52,.52,.16)
 for xx in (x1+.35,x2-.35):box('Council structural side beam','stone',xx,cy,z-.035,.55,y2-y1,.21)
 box('Council supported roof slab','stone_dark',cx,cy,z+.12,x2-x1+.32,y2-y1+.25,.23)
 for j in range(6):
  yy=y1+(j+.5)*(y2-y1)/6;box('Council transverse roof beam','wood_hi',cx,yy,z-.12,x2-x1+.12,.21,.24)
# Actual scene-specific practical light.
def area(name,loc,t,power,color,size):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.color=color;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
if fam=='city_council':
 area('Council warm daylight from open side',(x1+.4,cy,2.2),(0,1,.8),580,(1,.80,.56),4)
 area('Council neutral reflected fill',(x2-.4,y1,2.3),(0,1,.8),130,(.66,.77,1),2.7)
else:
 area('Fortress dim cool key',(x1+.5,y1-.15,2.1),(0,1,.8),270,(.49,.64,1),2)
 area('Fortress warm localized practical',(x2-.8,cy+.5,1.75),(0,1,.6),110,(1,.49,.17),1.5)
for k,(v,fs) in G.items():
 m=k.split(' | ')[-1];mat=getmat(m);me=bpy.data.meshes.new(k);me.from_pydata(v,[],fs);me.update();o=bpy.data.objects.new(k,me);bpy.context.collection.objects.link(o);me.materials.append(mat)
 mod=o.modifiers.new('Masonry hand-finished edge','BEVEL');mod.width=.008;mod.segments=2
 if 'vaulted' in k:
  mod=o.modifiers.new('Stone vault thickness','SOLIDIFY');mod.thickness=.15
  for p in me.polygons:p.use_smooth=False
 tri=[]
 for p in fs:
  for j in range(1,len(p)-1):tri.extend((p[0],p[j],p[j+1]))
 meshdata['meshes'].append({'group':k,'material':m,'color':[round(x,4) for x in mat.diffuse_color[:3]],'vertices_mm':[round(q*1000) for xyz in v for q in xyz],'indices':tri})
cam=s.camera
if fam=='fortress_prison':cam.location=(0,-6.9,1.7);target=Vector((0,1.0,1.22));cam.data.lens=35
elif fam=='fortress_corridor':cam.location=(0,-6.5,1.68);target=Vector((0,1.4,1.4));cam.data.lens=35
else:cam.location=(1.7,-6.5,1.75);target=Vector((0,.9,1.30));cam.data.lens=37
cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();qa['camera']={'location':list(cam.location),'target':list(target),'lens':cam.data.lens}
(R/'ThreeMesh.json').write_text(json.dumps(meshdata,separators=(',',':')));s.render.filepath=str(R/'Hero.png');s.cycles.samples=8;s.cycles.use_denoising=True;bpy.ops.render.render(write_still=True)
qa['actual_render_sha256']=hashlib.sha256((R/'Hero.png').read_bytes()).hexdigest();qa['vertices']=sum(len(m['vertices_mm'])//3 for m in meshdata['meshes']);qa['correction_script_sha256']=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest();qa['correction']='Removed opaque room-blocking slab; exact barrier footprint now actual connected grille frame and bars; true barrel-vaulted enclosed ceiling, camera/light revised.' if fam=='fortress_prison' else 'Replaced exposed stage sky with connected supported vaulted ceiling or council colonnade roof; scene-specific lighting. Existing feature positions retained.'
(R/'QA.json').write_text(json.dumps(qa,indent=2));s.render.filepath='//Hero.png';bpy.ops.wm.save_as_mainfile(filepath=str(R/'Family.blend'),compress=True);print('HALL_TARGETED_FIX',fam,flush=True)
