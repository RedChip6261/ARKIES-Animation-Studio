"""Authentic elongated asymmetric wind-sculpted dune forms and scene-specific light on three original desert drafts."""
import bpy,json,hashlib,pathlib,sys,math,random
from mathutils import Vector
B=pathlib.Path(__file__).resolve().parents[1];fam=sys.argv[sys.argv.index('--')+1];assert fam in ('desert','desert_camp','desert_shrine');R=B/'families'/fam
qa=json.loads((R/'QA.json').read_text());s=bpy.context.scene;meshdata=json.loads((R/'ThreeMesh.json').read_text());meta=json.loads((B.parent/'places_recovery/generated/metadata'/(qa['representative_occurrence']+'_Place.json')).read_text());f=meta['layout']['features'];G={};rng=random.Random(int(hashlib.sha256((fam+'desert2').encode()).hexdigest()[:8],16))
def remove(prefix):
 for o in list(s.objects):
  if o.name.startswith(prefix):bpy.data.objects.remove(o,do_unlink=True)
 meshdata['meshes']=[g for g in meshdata['meshes'] if not g['group'].startswith(prefix)]
def mesh(k,v,fs):G[k]=(v,fs)
# Dune profile with long windward slope and steep lee face, smoothly tapering to ground at footprint boundary.
for a in f:
 if a['material']!='sand' or a['kind']!='C':continue
 remove(a['id']+' ');x=a['x']+a['w']/2-6;y=4-a['y']-a['h']/2;w=a['w'];d=a['h'];h=a['height'];N,M=44,40;v=[]
 for j in range(M+1):
  t=-1+2*j/M
  for i in range(N+1):
   u=-1+2*i/N;crest=.23*math.sin(t*2.1)+.10*t
   q=u-crest;prof=max(0,1-abs(q)/(.75 if q>=0 else 1.25))**(1.85 if q>=0 else 1.12)
   end=max(0,1-t*t)**.85;edge=max(0,1-u*u)**.30
   z=h*prof*end*edge+.014*math.sin(u*44+t*3.5)*prof*end
   v.append((x+u*w/2,y+t*d/2,z-.01))
 fs=[(j*(N+1)+i,j*(N+1)+i+1,(j+1)*(N+1)+i+1,(j+1)*(N+1)+i) for j in range(M) for i in range(N)]
 mesh(a['id']+' '+a['label']+' wind-sculpted terrain | sand',v,fs)
remove('CONTEXT | continuity-unlocked additions')
# Long overlapping dunes behind the exact scene, elongated into natural terrain instead of hemispheres.
N,M=160,56;v=[]
for j in range(M+1):
 y=7.7+24*j/M
 for i in range(N+1):
  x=-32+64*i/N
  # several meandering sand ridge lines, varying crests and slope steepness.
  z=0
  for k in range(4):
   center=11.0+k*4.8+1.45*math.sin(x*.18+k*.8)+.58*math.sin(x*.49+2*k)
   t=y-center;prof=math.exp(-abs(t/(1.75 if t>0 else 3.65))**1.55)
   crest=(1.15+.28*k)*(.65+.24*math.sin(x*.34+k)+.13*math.sin(x*.73+k*1.3))
   z+=prof*crest
  z*=min(1,max(0,(y-7.7)/1.4));z+=.025*math.sin(x*1.8+y*1.25)
  v.append((x,y,z-.01))
fs=[(j*(N+1)+i,j*(N+1)+i+1,(j+1)*(N+1)+i+1,(j+1)*(N+1)+i) for j in range(M) for i in range(N)]
mesh('Desert continuous distant aeolian ridge field | sand',v,fs)
mat=bpy.data.materials.get('Place PBR | sand');mat.use_nodes=True;n=mat.node_tree.nodes;l=mat.node_tree.links
bs=next(q for q in n if q.type=='BSDF_PRINCIPLED');bs.inputs['Roughness'].default_value=.98
geo=next(q for q in n if q.type=='NEW_GEOMETRY');wave=n.new('ShaderNodeTexWave');wave.wave_type='BANDS';wave.bands_direction='X';wave.inputs['Scale'].default_value=16;wave.inputs['Distortion'].default_value=2.1;wave.inputs['Detail'].default_value=2.5;l.new(geo.outputs['Position'],wave.inputs['Vector'])
bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.18;bump.inputs['Distance'].default_value=.014;l.new(wave.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],bs.inputs['Normal'])
for k,(v,fs) in G.items():
 me=bpy.data.meshes.new(k);me.from_pydata(v,[],fs);me.update();o=bpy.data.objects.new(k,me);bpy.context.collection.objects.link(o);me.materials.append(mat)
 for p in me.polygons:p.use_smooth=True
 tri=[]
 for p in fs:tri.extend((p[0],p[1],p[2],p[0],p[2],p[3]))
 meshdata['meshes'].append({'group':k,'material':'sand','color':[round(x,4) for x in mat.diffuse_color[:3]],'vertices_mm':[round(q*1000) for xyz in v for q in xyz],'indices':tri})
# Motivated dawn and evening look. Existing exact scene props unchanged; fire brightness independent.
if fam!='desert':
 for ob in s.objects:
  if ob.type!='LIGHT':continue
  if ob.data.type=='SUN':
   ob.rotation_euler=(math.radians(73),math.radians(-25 if fam=='desert_shrine' else 15),math.radians(-38))
   ob.data.color=(1,.72,.43);ob.data.energy*=.68 if fam=='desert_camp' else .83
  elif 'torch' not in ob.name.lower() and ob.data.type=='AREA':
   ob.data.color=(.68,.75,.96);ob.data.energy*=.72
 world=s.world
 if world and world.use_nodes:
  for node in world.node_tree.nodes:
   if node.type=='BACKGROUND':
    node.inputs['Color'].default_value=(.18,.23,.39,1) if fam=='desert_camp' else (.45,.34,.28,1)
    node.inputs['Strength'].default_value=.55 if fam=='desert_camp' else .8
(R/'ThreeMesh.json').write_text(json.dumps(meshdata,separators=(',',':')));s.render.filepath=str(R/'Hero.png');s.cycles.samples=8;s.cycles.use_denoising=True;bpy.ops.render.render(write_still=True)
qa['actual_render_sha256']=hashlib.sha256((R/'Hero.png').read_bytes()).hexdigest();qa['vertices']=sum(len(m['vertices_mm'])//3 for m in meshdata['meshes']);qa['correction_script_sha256']=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest();qa['correction']='Visual QA rejected repeated hemispheric sand hills. Native surface rebuilt as wind-sculpted asymmetric ridges within exact feature footprints and continuous distant terrain, with directional fine sand ripple bump. Dawn/evening lighting differentiated where applicable; actual props unchanged.'
(R/'QA.json').write_text(json.dumps(qa,indent=2));s.render.filepath='//Hero.png';bpy.ops.wm.save_as_mainfile(filepath=str(R/'Family.blend'),compress=True);print('DESERT_TERRAIN_FIX',fam,flush=True)
