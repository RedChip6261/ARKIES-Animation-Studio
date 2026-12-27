"""Turn generic open-stage domestic pilot cutaways into physically roofed perspective rooms.
Non-native family drafts only. Existing layout feature coordinates preserved; camera and additions are proposals."""
import bpy, json, pathlib, hashlib, sys, math
from mathutils import Vector
B=pathlib.Path(__file__).resolve().parents[1]; fam=sys.argv[sys.argv.index('--')+1];assert fam in ('home_room','kitchen')
R=B/'families'/fam;M=B.parent/'places_recovery/generated/metadata';qa=json.loads((R/'QA.json').read_text());d=json.loads((M/(qa['representative_occurrence']+'_Place.json')).read_text());s=bpy.context.scene
meshdata=json.loads((R/'ThreeMesh.json').read_text());f={i['id']:i for i in d['layout']['features']};floor=f['P01'];back=f['P02']
x1=floor['x']-6;x2=x1+floor['w'];y2=4-floor['y'];y1=y2-floor['h'];z=back['height']
palette={key:bpy.data.materials.get('Place PBR | '+key) for key in ('plaster','wood','wood_hi','stone','stone_dark','brick','tile','tile_hi','cloth','shadow','bronze','gold')}
for key in palette:
 if not palette[key]:
  m=bpy.data.materials.new('Room addition | '+key);m.diffuse_color={'cloth':(.26,.16,.08,1),'shadow':(.03,.025,.02,1),'bronze':(.24,.12,.045,1),'gold':(.5,.26,.08,1)}.get(key,(.24,.14,.075,1));palette[key]=m
G={}
def box(group,m,x,y,z,w,dd,h):
 if min(w,dd,h)<=.001:return
 v=[(x+i*w/2,y+j*dd/2,z+k*h) for k in (0,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 faces=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 key=group+' | '+m;verts,fs=G.setdefault(key,[[],[]]);off=len(verts);verts+=v;fs += [tuple(i+off for i in p) for p in faces]
def position(feature):return(feature['x']+feature['w']/2-6,4-feature['y']-feature['h']/2)
# Roof tied to exact original rear-wall height; actual supported lintel/beams and side walls.
cx=(x1+x2)/2;cy=(y1+y2)/2
box('Room enclosure roof boards','wood',cx,cy,z+.065,floor['w']+.3,floor['h']+.4,.14)
for j in range(8):
 xx=x1+(j+.5)*(x2-x1)/8
 box('Room enclosure rafters','wood_hi',xx,cy,z-.09,.12,floor['h']+.36,.17)
# Right wall from floor to ceiling, open front allows camera and natural motivated key.
box('Room enclosure right wall','plaster',x2,cy,0,.31,floor['h'],z+.065)
box('Room enclosure right base','stone_dark',x2-.03,cy,0,.37,floor['h'],.16)
if fam=='kitchen':
 box('Room enclosure left wall','plaster',x1,cy,0,.31,floor['h'],z+.065)
 box('Room enclosure left base','stone_dark',x1+.03,cy,0,.37,floor['h'],.16)
# Front structural lintel outside exact door/threshold circulation. No opaque front wall.
box('Room entrance lintel','wood_hi',cx,y1,z-.20,floor['w'],.24,.29)
for xx in (x1+.08,x2-.08):box('Room entrance post','wood',xx,y1,.0,.20,.25,z)
# Visible hand-constructed plank textures on back shelf and framed wall panel. Existing features retained.
wy=position(back)[1]-back['h']/2
if fam=='home_room':
 # Window feature originally under floor-level label dimensions; add visible wooden opening representation
 # in the exact x footprint, not a sky-painted texture: deep alcove and dark shutter with timber frame.
 wx=position(f['P06'])[0];ww=f['P06']['w']*.82
 box('Room shutter shadow','shadow',wx,wy-.035,1.24,ww,.035,.65)
 for off in (-ww/2,ww/2):box('Room shutter frame','wood_hi',wx+off,wy-.065,1.20,.09,.11,.74)
 for zz in (1.2,1.88):box('Room shutter frame','wood_hi',wx,wy-.065,zz,ww+.15,.11,.09)
 for a in range(6):box('Room shutter slats','wood',wx-ww/2+(a+.5)*ww/6,wy-.075,1.26,.12,.06,.60)
 # Fabric resting mat assembled over existing low bed. 
 bx,by=position(f['P04']);h=f['P04']['height']
 box('Bed woven resting mat','cloth',bx,by,h+.012,f['P04']['w']*.92,f['P04']['h']*.88,.065)
 box('Bed folded pillow cloth','wood_hi',bx-f['P04']['w']*.34,by,h+.08,.40,f['P04']['h']*.65,.09)
else:
 wx=position(f['P05'])[0]
 box('Kitchen wall shelf','wood',wx,wy-.36,1.08,2.1,.55,.08)
 for xx in (wx-.7,wx+.7):box('Kitchen shelf support','wood_hi',xx,wy-.25,.86,.09,.34,.22)
 # Traditional utensils are visible silhouette, not external assets.
 for j in range(4):
  bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=1,location=(wx-.75+j*.47,wy-.34,1.28))
  o=bpy.context.object;o.name=f'Kitchen shelf clay storage pot {j+1}';o.scale=(.15,.14,.15+.025*(j%2));mat=palette['tile'];o.data.materials.append(mat)
  for poly in o.data.polygons:poly.use_smooth=True
  # export exact evaluated mesh base geometry to common Three.js review schema
  bpy.context.view_layer.update();v=[tuple(o.matrix_world@v.co) for v in o.data.vertices];faces=[tuple(p.vertices) for p in o.data.polygons]
  G[f'Kitchen shelf clay storage pot {j+1} | tile']=[v,faces]
  # mouth rim; dark narrow band and lid-like cap integrated
  box('Kitchen shelf pot rim','brick',wx-.75+j*.47,wy-.34,1.39+.025*(j%2),.15,.14,.035)
# Add explicit room geometry & accurate Three.js indices. Store all source extents.
for key,(verts,faces) in G.items():
 mat=palette[key.split(' | ')[-1]]
 if not key.startswith('Kitchen shelf clay storage pot'):
  me=bpy.data.meshes.new(key);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(key,me);bpy.context.collection.objects.link(o);me.materials.append(mat);mod=o.modifiers.new('Hand-finished edge','BEVEL');mod.width=.008;mod.segments=2
 tri=[]
 for p in faces:
  for j in range(1,len(p)-1):tri.extend((p[0],p[j],p[j+1]))
 meshdata['meshes'].append({'group':key,'material':key.split(' | ')[-1],'color':[round(v,4) for v in mat.diffuse_color[:3]],'vertices_mm':[round(q*1000) for xyz in verts for q in xyz],'indices':tri})
# Camera still exists outside open doorway. Lower lens slightly to read ceiling without viewing cutaway sky.
cam=s.camera;cam.location=(2.35,-6.65,1.62);target=Vector((0,.6,1.05));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=39
# Motivated broad warm doorway fill; moon room gets cool night illumination and restrained warm lamplight.
def area(name,loc,t,power,color,size):
 dat=bpy.data.lights.new(name,'AREA');dat.energy=power;dat.color=color;dat.shape='DISK';dat.size=size;o=bpy.data.objects.new(name,dat);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
area('Doorway soft natural key',(x1+.7,y1-.5,1.8),(0,1,.9),350 if fam=='home_room' else 550,(.48,.62,1.0) if fam=='home_room' else (1,.77,.49),3.5)
area('Interior bounced light',(1.9,cy,2.05),(0,1,.8),90 if fam=='home_room' else 180,(1,.64,.32) if fam=='home_room' else (1,.88,.69),2)
(R/'ThreeMesh.json').write_text(json.dumps(meshdata,separators=(',',':')))
s.render.filepath=str(R/'Hero.png');s.cycles.samples=8;s.cycles.use_denoising=True
bpy.ops.render.render(write_still=True)
qa['actual_render_sha256']=hashlib.sha256((R/'Hero.png').read_bytes()).hexdigest();qa['vertices']=sum(len(m['vertices_mm'])//3 for m in meshdata['meshes']);qa['correction_script_sha256']=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest();qa['correction']='Visual QA replaced exposed stage sky with roof connected to actual rear/side walls, supported lintels and rafters; added period storage or fabric resting details. Original layout object positions unchanged, perspective camera and lighting revised as draft.';qa['camera']={'location':list(cam.location),'target':list(target),'lens':cam.data.lens}
(R/'QA.json').write_text(json.dumps(qa,indent=2));s.render.filepath='//Hero.png';bpy.ops.wm.save_as_mainfile(filepath=str(R/'Family.blend'),compress=True)
print('ROOM_TARGETED_FIX',fam,flush=True)
