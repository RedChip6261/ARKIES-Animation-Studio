"""Physically support the floating gong and enclose actual academy interiors, retaining exact layout footprints.
These are original draft geometry additions, never applied to approved E002 native assets."""
import bpy,json,hashlib,pathlib,sys,math
from mathutils import Vector
B=pathlib.Path(__file__).resolve().parents[1];fam=sys.argv[sys.argv.index('--')+1];assert fam in ('gong','academy_room','corridor','water_hall')
R=B/'families'/fam;qa=json.loads((R/'QA.json').read_text());s=bpy.context.scene;meshdata=json.loads((R/'ThreeMesh.json').read_text())
meta=json.loads((B.parent/'places_recovery/generated/metadata'/(qa['representative_occurrence']+'_Place.json')).read_text());f={i['id']:i for i in meta['layout']['features']};floor=f['P01'];x1=floor['x']-6;x2=x1+floor['w'];y2=4-floor['y'];y1=y2-floor['h'];cx=(x1+x2)/2;cy=(y1+y2)/2
G={}
def add(key,m,v,fs):
 k=key+' | '+m;a,b=G.setdefault(k,[[],[]]);off=len(a);a.extend(v);b.extend(tuple(i+off for i in t) for t in fs)
def box(k,m,x,y,z,w,d,h):
 v=[(x+i*w/2,y+j*d/2,z+t*h) for t in (0,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 add(k,m,v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def rod(k,m,a,b,r,n=12):
 a,b=Vector(a),Vector(b);d=(b-a).normalized();u=d.cross(Vector((1,0,0)) if abs(d.x)<.9 else Vector((0,1,0))).normalized();v=d.cross(u)
 pts=[tuple(p+r*(math.cos(i*math.tau/n)*u+math.sin(i*math.tau/n)*v)) for p in (a,b) for i in range(n)]
 add(k,m,pts,[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
def getmat(m):
 q=bpy.data.materials.get('Place PBR | '+m)
 if not q:q=bpy.data.materials.new('Academy addition | '+m);q.diffuse_color={'wood':(.20,.11,.05,1),'wood_hi':(.36,.20,.085,1),'stone':(.32,.32,.28,1),'stone_dark':(.12,.15,.15,1),'plaster':(.48,.39,.27,1),'bronze':(.33,.19,.07,1),'shadow':(.04,.035,.03,1)}.get(m,(.3,.27,.22,1))
 return q
if fam=='gong':
 # Existing disk exact top 3.710m, posts exact top 3.37m. Raise actual supports without moving disk.
 # Timber side extensions connect at 3.33m, cap at 4.12; horizontal beam through posts; two rods
 # meet disk on its outer circle at x=+-0.30 where top edge z=3.656.
 for xx in (-1.55,1.55):
  box('Gong vertical support extension','wood',xx,1.45,3.30,.29,.31,.75)
  box('Gong visible mortise collar','wood_hi',xx,1.45,3.32,.35,.38,.11)
 box('Gong suspended crossbeam','wood_hi',0,1.45,4.01,3.39,.30,.25)
 for xx in (-.30,.30):
  rod('Gong bronze suspension loop','bronze',(xx,1.45,3.65),(xx*.77,1.45,4.03),.025)
  rod('Gong bronze loop front reinforcement','bronze',(xx,1.38,3.62),(xx,1.45,3.72),.028)
 # A restrained timber striker resting on side support, not floating.
 rod('Gong resting striker','wood',(-1.44,.92,1.06),(-1.44,1.25,1.93),.055)
else:
 z=2.2 if fam=='academy_room' else 2.4
 if fam=='academy_room':
  box('Academy enclosure right wall','plaster',x2-.14,cy,0,.28,y2-y1,z)
  box('Academy right wall base','stone_dark',x2-.15,cy,0,.31,y2-y1,.17)
 elif fam=='corridor':
  # Doorway recesses originally represented only as floor planes; correct side wall panel
  # position without shifting thresholds. These are closed timber doors, not invented passages.
  for fid,xx,sign in [('P04',x1+.035,1),('P05',x2-.035,-1)]:
   a=f[fid];yy=4-a['y']-a['h']/2;w=a['h']*.88;h=1.93
   box('Academy corridor door panel '+fid,'wood',xx,yy,.11,.07,w,h)
   for j in range(5):box('Academy corridor door plank '+fid,'wood_hi',xx+sign*.05,yy-w*.43+j*w*.215,.14,.032,.024,h-.06)
   for off in (-w/2,w/2):box('Academy corridor door jamb '+fid,'wood_hi',xx+sign*.08,yy+off,.10,.13,.10,h+.10)
   box('Academy corridor door lintel '+fid,'wood_hi',xx+sign*.08,yy,.10+h,w*.08,w+.13,.13)
 elif fam=='water_hall':
  # Build sheltered practice pavilion, supported by existing right pillar line and new western
  # colonnade outside the clear basin. No geometry is introduced into water.
  z=2.37
  for yy in (-2.5,0,2.5):
   for xx in (-4.45,4.35):
    if xx>0:continue
    box('Water hall west stone column plinth','stone_dark',xx,yy,.12,.40,.40,.18)
    box('Water hall west stone column shaft','stone',xx,yy,.30,.26,.26,z-.48)
    box('Water hall west stone column capital','stone',xx,yy,z-.18,.40,.40,.18)
  box('Water hall side roof beam west','stone',-4.45,cy,z-.04,.38,y2-y1,.20)
  box('Water hall side roof beam east','stone',4.35,cy,z-.04,.38,y2-y1,.20)
 # Actual roof slabs meet wall tops/column beam supports. Open front justified as camera access;
 # choose perspective inside enough to remove exterior cutaway sky.
 box('Academy roof boards','wood',cx,cy,z+.06,x2-x1+.38,y2-y1+.26,.16)
 for j in range(6):
  yy=y1+(j+.5)*(y2-y1)/6
  box('Academy transverse ceiling beam','wood_hi',cx,yy,z-.12,x2-x1+.22,.17,.20)
 # Support front rim across structural walls/columns.
 box('Academy front lintel','wood_hi',cx,y1,z-.13,x2-x1+.21,.21,.23)
 # Cool/warm motivated entrance and reflected fill.
 def area(name,loc,t,power,color,size):
  dat=bpy.data.lights.new(name,'AREA');dat.energy=power;dat.color=color;dat.shape='DISK';dat.size=size;o=bpy.data.objects.new(name,dat);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
 area('Academy entrance indirect light',(x1+.7,y1-.4,1.9),(0,1,.8),460,(.60,.73,1) if qa['night_proposal'] else (1,.82,.61),3.5)
 area('Academy interior soft reflection',(x2-1.2,cy,2.08),(0,1,.8),100,(1,.70,.42),2)
# actual geometry, bevel for weathering. Update reusable Three.js base topology.
for k,(v,fs) in G.items():
 m=k.split(' | ')[-1];mat=getmat(m);me=bpy.data.meshes.new(k);me.from_pydata(v,[],fs);me.update();o=bpy.data.objects.new(k,me);bpy.context.collection.objects.link(o);me.materials.append(mat);mod=o.modifiers.new('Hand-finished join','BEVEL');mod.width=.008;mod.segments=2
 tri=[]
 for p in fs:
  for j in range(1,len(p)-1):tri.extend((p[0],p[j],p[j+1]))
 meshdata['meshes'].append({'group':k,'material':m,'color':[round(x,4) for x in mat.diffuse_color[:3]],'vertices_mm':[round(x*1000) for xyz in v for x in xyz],'indices':tri})
cam=s.camera
if fam=='gong':
 cam.location=(2.8,-8.0,2.5);target=Vector((0,1.05,2.0));cam.data.lens=36
elif fam=='corridor':
 cam.location=(0,-6.2,1.6);target=Vector((0,1.2,1.1));cam.data.lens=36
else:
 cam.location=(2.3,-6.25,1.64);target=Vector((0,.65,1.10));cam.data.lens=38
cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
(R/'ThreeMesh.json').write_text(json.dumps(meshdata,separators=(',',':')))
s.render.filepath=str(R/'Hero.png');s.cycles.samples=8;s.cycles.use_denoising=True;bpy.ops.render.render(write_still=True)
qa['actual_render_sha256']=hashlib.sha256((R/'Hero.png').read_bytes()).hexdigest();qa['vertices']=sum(len(m['vertices_mm'])//3 for m in meshdata['meshes']);qa['correction_script_sha256']=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest();qa['correction']='Actual suspended gong extended support frame and connected bronze suspension rods; disk location unchanged.' if fam=='gong' else 'Roof and ceiling beams supported by exact layout walls/columns; corridor door recesses and water-hall west colonnade corrected where applicable. Actual perspective camera and lighting revised; original feature positions preserved.';qa['camera']={'location':list(cam.location),'target':list(target),'lens':cam.data.lens}
(R/'QA.json').write_text(json.dumps(qa,indent=2));s.render.filepath='//Hero.png';bpy.ops.wm.save_as_mainfile(filepath=str(R/'Family.blend'),compress=True)
print('ACADEMY_TARGETED_FIX',fam,flush=True)
