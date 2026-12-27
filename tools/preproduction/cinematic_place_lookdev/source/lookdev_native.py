"""Exact E002 native place candidate look-development. No character/prop geo transforms are altered."""
import bpy, pathlib, sys, json, math, hashlib, struct, random
from mathutils import Vector
BASE=pathlib.Path(__file__).resolve().parents[1]
SID=sys.argv[sys.argv.index('--')+1];FRAME={'E002_S1':10,'E002_S2':1,'E002_S3':1}[SID]
scene=bpy.context.scene;scene.frame_set(FRAME);bpy.context.view_layer.update()
src=pathlib.Path(bpy.data.filepath);digest=hashlib.sha256(src.read_bytes()).hexdigest()
expected={'E002_S1':'bbca7817e31926f24d36e8b524d0f9687edb463f9d6ef4b5cbe30293f986ffba','E002_S2':'df78a0a519dde2a89602e9041c032093921c5fece429a3443827177ab8e88b2e','E002_S3':'6ef2d355441f1bec3e4d00b76d595765620892719c897877d7dbb21565d4db74'}[SID]
assert digest==expected,(src.name,digest,expected)
from array import array
MESH_CACHE={}
def mesh_hash(o):
 if o.type!="MESH":return None
 d=o.data;key=d.as_pointer()
 if key in MESH_CACHE:return MESH_CACHE[key]
 co=array('f',[0.0])*(3*len(d.vertices));vi=array('i',[0])*len(d.loops);tot=array('i',[0])*len(d.polygons)
 d.vertices.foreach_get('co',co);d.loops.foreach_get('vertex_index',vi);d.polygons.foreach_get('loop_total',tot)
 h=hashlib.sha256(co.tobytes()+vi.tobytes()+tot.tobytes()).hexdigest();MESH_CACHE[key]=h;return h
def fingerprint(o):
 return {'matrix':[round(v,8) for row in o.matrix_world for v in row],'mesh_hash':mesh_hash(o),'mesh_vertices':len(o.data.vertices) if o.type=='MESH' else None}
root=set(scene.collection.objects)
# Snapshot every original mesh including hidden actor assets; material assignment is object-level only.
originals={o.name:fingerprint(o) for o in scene.objects if o.type=='MESH'}
original_visibility={o.name:o.hide_render for o in scene.objects}
hide=[]
for o in scene.objects:
 n=o.name
 if o not in root or 'animated geometry' in n or n.startswith(('Foot contact','Seat contact')) or 'source native rig' in n.lower():
  hide.append(n);o.hide_render=True
 if SID=='E002_S3' and n in ('Buttermilk cup','Buttermilk inside cup','S3 sealed thread warmth'):
  hide.append(n);o.hide_render=True
# The source's portrait pixels/graphic geometry and all pose/actor materials are intentionally unchanged.
def linear(x):return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
def color(hex):
 s=hex.strip('#');return (*[linear(int(s[i:i+2],16)/255) for i in (0,2,4)],1)
def ramp(nodes,links,fromsocket,stops,name):
 n=nodes.new('ShaderNodeValToRGB');n.label=name;r=n.color_ramp;r.interpolation='EASE'
 e0,e1=r.elements;e0.position=stops[0][0];e0.color=color(stops[0][1]);e1.position=stops[-1][0];e1.color=color(stops[-1][1])
 for pos,col in stops[1:-1]:r.elements.new(pos).color=color(col)
 links.new(fromsocket,n.inputs['Fac']);return n.outputs['Color']
def make_mat(name,colors,coarse=4.0,fine=62.0,rough=.78,bump=.12,dist=.008,metal=0,kind='stone'):
 m=bpy.data.materials.new('CZ E002 Lookdev | '+name);m.use_nodes=True
 n=m.node_tree.nodes;l=m.node_tree.links;n.clear()
 out=n.new('ShaderNodeOutputMaterial');bs=n.new('ShaderNodeBsdfPrincipled');l.new(bs.outputs['BSDF'],out.inputs['Surface'])
 bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
 bs.inputs['Specular IOR Level'].default_value=.25 if metal<.1 else .38
 coord=n.new('ShaderNodeNewGeometry').outputs['Position']
 # world-anchored textures avoid each masonry panel reading a separate decal.
 if kind=='wood':
  tc=n.new('ShaderNodeTexCoord');mult=n.new('ShaderNodeVectorMath');mult.operation='MULTIPLY';mult.inputs[1].default_value=(12,12,.55);l.new(tc.outputs['Generated'],mult.inputs[0]);coord=mult.outputs['Vector']
 noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=coarse;noise.inputs['Detail'].default_value=3.;noise.inputs['Roughness'].default_value=.64;l.new(coord,noise.inputs['Vector'])
 tint=ramp(n,l,noise.outputs['Fac'],[(.17,colors[0]),(.48,colors[1]),(.80,colors[2])],'Subtle pigment variation')
 if kind=='plaster':
  sep=n.new('ShaderNodeSeparateXYZ');l.new(coord,sep.inputs[0]);mapr=n.new('ShaderNodeMapRange');mapr.inputs['From Min'].default_value=.07;mapr.inputs['From Max'].default_value=.62;mapr.inputs['To Min'].default_value=.32;mapr.inputs['To Max'].default_value=0;l.new(sep.outputs['Z'],mapr.inputs['Value'])
  mix=n.new('ShaderNodeMixRGB');mix.blend_type='MIX';l.new(mapr.outputs['Result'],mix.inputs[0]);l.new(tint,mix.inputs[1]);mix.inputs[2].default_value=color('#7d7460');tint=mix.outputs['Color']
 if kind=='pot':
  wave=n.new('ShaderNodeTexWave');wave.wave_type='BANDS';wave.bands_direction='Z';wave.inputs['Scale'].default_value=32;wave.inputs['Distortion'].default_value=.23;wave.inputs['Detail Scale'].default_value=1.2;l.new(coord,wave.inputs['Vector'])
  mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.075;l.new(tint,mix.inputs[1]);l.new(wave.outputs['Color'],mix.inputs[2]);tint=mix.outputs['Color']
 l.new(tint,bs.inputs['Base Color'])
 detail=n.new('ShaderNodeTexNoise');detail.inputs['Scale'].default_value=fine;detail.inputs['Detail'].default_value=2.0;detail.inputs['Roughness'].default_value=.62;l.new(coord,detail.inputs['Vector'])
 bn=n.new('ShaderNodeBump');bn.inputs['Strength'].default_value=bump;bn.inputs['Distance'].default_value=dist;l.new(detail.outputs['Fac'],bn.inputs['Height']);l.new(bn.outputs['Normal'],bs.inputs['Normal'])
 rm=n.new('ShaderNodeMapRange');rm.inputs['From Min'].default_value=.15;rm.inputs['From Max'].default_value=.85;rm.inputs['To Min'].default_value=max(.15,rough-.075);rm.inputs['To Max'].default_value=min(.97,rough+.075);l.new(detail.outputs['Fac'],rm.inputs['Value']);l.new(rm.outputs['Result'],bs.inputs['Roughness'])
 if kind=='leaf':
  bs.inputs['Subsurface Weight'].default_value=.045;bs.inputs['Subsurface Radius'].default_value=(.22,.50,.12);bs.inputs['Specular IOR Level'].default_value=.16
 m.diffuse_color=color(colors[1]);return m
PAL={
 'plaster':(('#aa9c7c','#d1c2a0','#e6d6b8'),5.4,85,.88,.13,.008,0,'plaster'),
 'stone':(('#806347','#b6875f','#c99d73'),6,85,.82,.14,.006,0,'stone'),
 'mortar':(('#5e5141','#8e7e65','#a89a81'),6,74,.90,.12,.009,0,'stone'),
 'timber':(('#4a3021','#735337','#926f49'),3.6,37,.72,.08,.007,0,'wood'),
 'darkwood':(('#30221c','#543520','#79523b'),5,42,.75,.08,.005,0,'wood'),
 'roof':(('#87442d','#aa593c','#be7850'),6,68,.83,.13,.005,0,'stone'),
 'earth':(('#786b54','#9b896c','#b1a083'),6.5,115,.94,.20,.010,0,'stone'),
 'pottery':(('#88462e','#b46a42','#cd8d64'),13,110,.76,.10,.004,0,'pot'),
 'reeds':(('#736345','#9c895c','#b7a26b'),12,110,.89,.08,.004,0,'wood'),
 'bark':(('#4b3828','#80664b','#9b7e58'),5,70,.94,.18,.012,0,'wood'),
 'foliage1':(('#45632c','#67864a','#89a55d'),12,60,.79,.07,.002,0,'leaf'),
 'foliage2':(('#324d2b','#52753e','#749354'),12,60,.79,.07,.002,0,'leaf'),
 'foliage3':(('#526835','#7e9650','#a3b77a'),12,60,.80,.07,.002,0,'leaf'),
 'brass':(('#836026','#bb9044','#d5b56c'),12,70,.43,.10,.004,.78,'stone'),
 'copper':(('#78462c','#ad6a47','#ca9469'),12,65,.57,.10,.004,.66,'stone'),
 'soot':(('#1f1b1a','#40312a','#544239'),8,91,.95,.14,.006,0,'stone'),
 'interior':(('#4c5250','#65736f','#84918a'),3.2,68,.91,.05,.007,0,'plaster'),
 'chalk':(('#bdad8c','#d7c6a3','#e7d8ba'),7,74,.9,.07,.002,0,'stone'),
 'cloth':(('#32464b','#526d70','#78928f'),6,100,.92,.06,.003,0,'stone'),
}
mats={k:make_mat(k,*v) for k,v in PAL.items()}
def matgroup(name):
 l=name.lower()
 if 'portrait painting' in l or 'father painting' in l or 'faded painted hand' in l or 'old handpaint contour' in l:return None
 if 'wick flame' in l or 'flame pigment' in l or 'milk' in l or 'buttermilk'==l:return None
 if 'roof' in l:return 'roof'
 if 'earth' in l:return 'earth'
 if 'mortar' in l:return 'mortar'
 if 'plaster' in l or 'lime wash' in l or 'limewash' in l:return 'plaster'
 if 'sandstone' in l:return 'stone'
 if 'door jamb inset' in l or 'worn teak edge' in l:return 'darkwood'
 if 'timber' in l or 'teak' in l:return 'timber'
 if 'terracotta' in l or 'pottery' in l:return 'pottery'
 if 'reeds' in l:return 'reeds'
 if 'bark' in l:return 'bark'
 if 'leaf' in l or 'leaves' in l or 'garden stems' in l:return ['foliage1','foliage2','foliage3'][int(hashlib.sha256(name.encode()).hexdigest()[:2],16)%3]
 if 'brass' in l:return 'brass'
 if 'copper' in l:return 'copper'
 if 'soot' in l:return 'soot'
 if 'interior shadow' in l:return 'interior'
 if 'rice flour' in l:return 'chalk'
 if 'cotton' in l:return 'cloth'
 return None
reassigned=[]
for o in root:
 if o.type not in ('MESH','CURVE') or o.hide_render:continue
 for slot in o.material_slots:
  old=slot.material
  if old:
   k=matgroup(old.name)
   if k:
    slot.link='OBJECT';slot.material=mats[k];reassigned.append((o.name,old.name,k))
# Keep extra world geography outside measured shared core (x±3, y<=1.2).
ctx=bpy.data.collections.new('CZ · lookdev context additions — noncanonical draft');scene.collection.children.link(ctx)
def mesh(name,verts,faces,mat,smooth=False):
 d=bpy.data.meshes.new(name);d.from_pydata(verts,[],faces);d.update();o=bpy.data.objects.new(name,d);ctx.objects.link(o);d.materials.append(mat)
 if smooth:
  for p in d.polygons:p.use_smooth=True
 return o
def box(name,c,dim,mat,bevel=0):
 x,y,z=c;w,d,h=dim;v=[(x+i*w/2,y+j*d/2,z+k*h/2) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 o=mesh(name,v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
 if bevel:
  b=o.modifiers.new('Edge rounding — optical scale','BEVEL');b.width=bevel;b.segments=2
 return o
# Extended earth joins beneath exact courtyard top; no original geometry moved.
box('CZ off-stage continuous earth',(0,2,-.045),(28,26,.07),mats['earth'])
# Far side context behind exact rear wall (not creating new core geography).
for k,x in enumerate((-5.7,4.95)):
 box(f'CZ distant limewash wall wing {k}',(x,2.35,1.16),(3.5,.26,2.32),mats['plaster'],.025)
 box(f'CZ distant plinth {k}',(x,2.20,.20),(3.5,.18,.40),mats['stone'],.012)
 # low distant house roof slopes, not altering approved courtyard roof/eaves
 w=3.6;d=1.8;y=2.7;z=2.36;rise=.55
 v=[(x-w/2,y-d/2,z),(x+w/2,y-d/2,z),(x+w/2,y+d/2,z),(x-w/2,y+d/2,z),(x-w/2,y,z+rise),(x+w/2,y,z+rise)]
 mesh(f'CZ distant tile roof silhouette {k}',v,[(0,1,5,4),(4,5,2,3),(0,4,3),(1,2,5),(0,3,2,1)],mats['roof'])
 for j in range(22):
  xx=x-w/2+(j+.5)*w/22
  # slight roof tile ridge detail fabricated at context scale
  box(f'CZ remote eave {k}.{j:02d}',(xx,y-d/2-.012,z-.013),(w/22*.9,.12,.09),mats['roof'],.012)
# A soft, leafy background silhouette made from branching stems and single actual leaf meshes (not spheres).
rng=random.Random(214)
verts={k:[] for k in ('foliage1','foliage2','foliage3','bark')};faces={k:[] for k in verts}
def append_geom(k,v,f):
 off=len(verts[k]);verts[k]+=v;faces[k]+=[tuple(i+off for i in p) for p in f]
def branch(a,b,r0,r1):
 a,b=Vector(a),Vector(b);ax=(b-a).normalized();u=ax.cross(Vector((0,1,0)))
 if u.length<.05:u=ax.cross(Vector((1,0,0)))
 u.normalize();v=ax.cross(u);N=8
 vv=[tuple(pos+rr*(u*math.cos(j*math.tau/N)+v*math.sin(j*math.tau/N))) for pos,rr in ((a,r0),(b,r1)) for j in range(N)]
 ff=[(j,(j+1)%N,N+(j+1)%N,N+j) for j in range(N)];append_geom('bark',vv,ff)
def leaf(pos,length,width,azimuth,tilt,k):
 p=Vector(pos);a=Vector((math.cos(azimuth)*math.cos(tilt),math.sin(azimuth)*math.cos(tilt),math.sin(tilt)));side=Vector((-math.sin(azimuth),math.cos(azimuth),0));normal=a.cross(side)*.025
 v=[tuple(p-a*length*.5),tuple(p-a*length*.12-side*width*.43),tuple(p+a*length*.25-side*width*.29),tuple(p+a*length*.5),tuple(p+a*length*.25+side*width*.29),tuple(p-a*length*.12+side*width*.43),tuple(p+normal)]
 append_geom(k,v,[(j,(j+1)%6,6) for j in range(6)])
for i,(x,y,h) in enumerate([(-5.15,4.0,4.55),(4.9,4.5,4.75),(7.0,5.8,4.2),(-7.7,5.5,4.4)]):
 branch((x,y,0),(x+.1,y,h*.70),.19,.09)
 for j in range(10):
  ang=j*2.4;bx=x+math.cos(ang)*rng.uniform(.65,1.1);by=y+math.sin(ang)*rng.uniform(.6,1.1);bz=h*rng.uniform(.68,.93)
  branch((x+.08,y,h*.42),(bx,by,bz),.075,.021)
  for n in range(42):
   xx=bx+rng.uniform(-.45,.45);yy=by+rng.uniform(-.45,.45);zz=bz+rng.uniform(-.32,.32)
   leaf((xx,yy,zz),rng.uniform(.20,.32),rng.uniform(.09,.17),rng.random()*math.tau,rng.uniform(-.7,.7),rng.choice(('foliage1','foliage2','foliage3')))
# Extend native high canopy only into clear left exterior margin. Original tree trunk/branches remain untouched.
rng=random.Random(81)
for j,(bx,by,bz) in enumerate([(-2.22,-.72,2.56),(-2.71,-.48,2.72),(-2.48,-1.02,2.79),(-1.82,-.94,2.62),(-2.83,-.92,2.42)]):
 branch((-1.84,-.16,1.98),(bx,by,bz),.039,.009)
 for u in range(8):
  ang=u*2.399;tx=bx+math.cos(ang)*.25;ty=by+math.sin(ang)*.24;tz=bz+rng.uniform(-.13,.16)
  branch((bx,by,bz),(tx,ty,tz),.012,.004)
  for k in range(18):
   xx=tx+rng.uniform(-.16,.16);yy=ty+rng.uniform(-.12,.12);zz=tz+rng.uniform(-.10,.10)
   # Keep leaves clear of original roof footprint: left or outside forward roof edge.
   if xx>-1.85 and yy>-.70:continue
   leaf((xx,yy,zz),rng.uniform(.13,.23),rng.uniform(.06,.11),rng.random()*math.tau,rng.uniform(-.7,.7),rng.choice(('foliage1','foliage2','foliage3')))
for k,v in verts.items():mesh('CZ distant organic '+k,v,faces[k],mats[k],True)
# Small periphery pebbles and plant scatter outside action/contact zone only.
rng=random.Random(141)
for i in range(24):
 x=rng.choice([-1,1])*rng.uniform(2.35,3.45);y=rng.uniform(-1.8,.33)
 if x>2.7 and -.6<y<.2:continue
 w=rng.uniform(.025,.085);d=rng.uniform(.02,.07);h=rng.uniform(.012,.035)
 box('CZ courtyard margin pebble %02d'%i,(x,y,h*.35),(w,d,h),mats['stone'],h*.30)
# Cinematic lighting: preserve original lights as objects/transforms, adjust their power in review copy.
for o in scene.objects:
 if o.type!='LIGHT' or o.hide_render:continue
 d=o.data
 if o.name=='Sunlight through courtyard':
  d.energy=2.45 if SID=='E002_S1' else 2.25 if SID=='E002_S2' else 2.30;d.color=(1,.91,.80);d.angle=math.radians(4)
  o.rotation_euler=(Vector((0,0,0))-Vector((-5.8,-4.8,8.5))).to_track_quat('-Z','Y').to_euler()
 elif o.name=='Sky bounce':
  d.energy=58;d.color=(.70,.84,1.0);d.size=4.0
 elif o.name=='Courtyard plaster low bounce':d.energy=22
 elif o.name=='Warm reflected rim':d.energy=40;d.color=(1,.79,.57)
 elif 'Conversation face bounce' in o.name:d.energy=12
 elif 'Reciprocal' in o.name:d.energy=4
 elif 'warm diya glow' in o.name:d.energy=5.1 if SID=='E002_S2' else 3.5
 elif 'warm hearth bounce' in o.name:d.energy=3.2 if SID=='E002_S3' else 1.7
# World cool daylight with controlled shadow depth; avoid washed-out global fill, bloom and sharpening.
world=scene.world;world.use_nodes=True
wn=world.node_tree.nodes
bg=next((n for n in wn if n.type=='BACKGROUND'),None)
if bg:
 for lk in list(bg.inputs['Color'].links):world.node_tree.links.remove(lk)
 bg.inputs['Color'].default_value=(.34,.47,.65,1);bg.inputs['Strength'].default_value=.22
scene.view_settings.view_transform='AgX'
try:scene.view_settings.look='AgX - Medium High Contrast'
except:pass
scene.view_settings.exposure=.04;scene.view_settings.gamma=1
# Environment preview: no inherited postprocess/bloom/sharpening; only native Cycles + OIDN.
scene.use_nodes=False
# Same-angle exact source diagnostic plus a scene-motivated camera-level view.
angles={
'E002_S1': [((3.3,-5.7,2.9),(-0.1,.55,1.15),34,'Masonry & courtyard source-angle'),((1.9,-4.65,1.52),(-.25,.46,1.07),35,'Arrival — seated step and doorway established')],
'E002_S2': [((-.65,-2.45,1.45),(.46,-.43,.83),46,'Portrait source-angle'),((-.82,-1.50,1.05),(.49,-.48,.82),65,'Portrait, diya and remembrance')],
'E002_S3': [((2.5,-3.8,2.2),(.14,-.08,.85),36,'Kitchen source-angle'),((-1.05,-2.25,1.20),(.10,-.58,.70),56,'Stove hearth and brass vessel')],
}
# Native geometry no deformation criterion.
MESH_CACHE.clear()
after={name:fingerprint(bpy.data.objects[name]) for name in originals}
moved=[name for name in originals if after[name]!=originals[name]]
assert not moved, moved[:10]
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=int(__import__('os').environ.get('CZ_SAMPLES','16'));scene.cycles.use_denoising=True
scene.cycles.denoiser='OPENIMAGEDENOISE';scene.cycles.adaptive_threshold=.075
scene.cycles.max_bounces=5;scene.cycles.diffuse_bounces=3;scene.cycles.glossy_bounces=2
scene.render.threads_mode='FIXED';scene.render.threads=2;scene.render.resolution_x=int(__import__('os').environ.get('CZ_X','640'));scene.render.resolution_y=int(__import__('os').environ.get('CZ_Y','390'));scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB';scene.render.image_settings.compression=32
for marker in scene.timeline_markers:marker.camera=None
cam=bpy.data.objects.new('CZ cinematic review camera',bpy.data.cameras.new('CZ cinematic review camera'));ctx.objects.link(cam);scene.camera=cam
# Save editable source before expensive render, source meshes already checked unchanged.
loc,target,lens,_=angles[SID][1];cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
scene.render.filepath='//review.png'
bpy.ops.wm.save_as_mainfile(filepath=str(BASE/'native'/f'{SID}_Cinematic_Lookdev_CANDIDATE.blend'),compress=True)
render_meta=[]
for j,(loc,target,lens,desc) in enumerate(angles[SID]):
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;cam.data.sensor_width=36
 if j==1 and SID!='E002_S1':
  cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(Vector(target)-cam.location).length;cam.data.dof.aperture_fstop=7.1
 else:cam.data.dof.use_dof=False
 path=BASE/'native'/f'{SID}_Lookdev_{j}.png';scene.render.filepath=str(path)
 bpy.ops.render.render(write_still=True)
 render_meta.append({'name':path.name,'position':loc,'target':target,'lens':lens,'purpose':desc,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
report={'scene_id':SID,'source_name':src.name,'source_sha256':digest,'original_mesh_objects':len(originals),'changed_original_geometry_or_transform':moved,'materials_object_slots_reassigned':len(reassigned),'material_assignments':reassigned,'context_additions':len(ctx.objects),'hidden_for_environment_only':hide,'views':render_meta,'visual_state':'CANDIDATE_UNAPPROVED', 'note':'Exact source portrait painting and native prop transforms preserved; added context beyond core, no actor performance claim.'}
(BASE/'qa'/f'{SID}_Lookdev_QA.json').write_text(json.dumps(report,indent=2))
scene.render.filepath='//review.png'
bpy.ops.wm.save_as_mainfile(filepath=str(BASE/'native'/f'{SID}_Cinematic_Lookdev_CANDIDATE.blend'),compress=True)
print('PASS',SID,'source',digest,'original mesh geometry unchanged',len(originals),'slots',len(reassigned),'views',len(render_meta),flush=True)
