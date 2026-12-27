"""Original local lookdev for seven canonical 'void' family layouts.
Replace sea-looking terrain and repeated hemispheric hills with cloud-sea depth and irregular rocky horizon.
No external textures, filters or paid models. Magical stage concept only, not approved final."""
import bpy,json,hashlib,pathlib,sys,math,random
from mathutils import Vector
B=pathlib.Path(__file__).resolve().parents[1];fam=sys.argv[sys.argv.index('--')+1];assert fam in ('tower','ledge','lotus_stairs','summit','lotus_court','domains','city_bridge');R=B/'families'/fam
qa=json.loads((R/'QA.json').read_text());s=bpy.context.scene;meshdata=json.loads((R/'ThreeMesh.json').read_text());meta=json.loads((B.parent/'places_recovery/generated/metadata'/(qa['representative_occurrence']+'_Place.json')).read_text());f={i['id']:i for i in meta['layout']['features']};G={};rng=random.Random(int(hashlib.sha256(fam.encode()).hexdigest()[:8],16))
def pos(a):return a['x']+a['w']/2-6,4-a['y']-a['h']/2
def add(k,m,v,fs):
 key=k+' | '+m;a,b=G.setdefault(key,[[],[]]);off=len(a);a.extend(v);b.extend(tuple(x+off for x in p) for p in fs)
def box(k,m,x,y,z,w,d,h):
 add(k,m,[(x+i*w/2,y+j*d/2,z+t*h) for t in (0,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def getmat(m):
 q=bpy.data.materials.get('Place PBR | '+m)
 if not q:
  q=bpy.data.materials.new('Place PBR | '+m)
  q.diffuse_color={'mist_far':(.39,.47,.57,1),'mist_mid':(.25,.33,.43,1),'mist_near':(.15,.23,.31,1),'petal':(.52,.50,.43,1),'petal_edge':(.70,.58,.33,1),'stone':(.32,.32,.28,1),'stone_dark':(.15,.15,.13,1),'bronze':(.22,.12,.065,1)}.get(m,(.3,.27,.22,1))
  q.use_nodes=True;bs=q.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=q.diffuse_color;bs.inputs['Roughness'].default_value=.92
 return q
# Cloud sea is actual below-platform geometry with procedural mottled soft density shading,
# desaturated and non-specular. It no longer reads as literal rippling water.
m=getmat('void');m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear();o=n.new('ShaderNodeOutputMaterial');bs=n.new('ShaderNodeBsdfPrincipled');l.new(bs.outputs['BSDF'],o.inputs['Surface']);bs.inputs['Roughness'].default_value=1;bs.inputs['Specular IOR Level'].default_value=0
n0=n.new('ShaderNodeTexNoise');n0.inputs['Scale'].default_value=.28;n0.inputs['Detail'].default_value=3;n0.inputs['Roughness'].default_value=.70;c=n.new('ShaderNodeTexCoord');l.new(c.outputs['Generated'],n0.inputs['Vector'])
# Generated coordinates scale <1; use position for visible broad cloud lobes.
geo=n.new('ShaderNodeNewGeometry');l.new(geo.outputs['Position'],n0.inputs['Vector'])
r=n.new('ShaderNodeValToRGB');r.color_ramp.interpolation='EASE';r.color_ramp.elements[0].position=.20;r.color_ramp.elements[0].color=(.20,.29,.40,1);r.color_ramp.elements[1].position=.80;r.color_ramp.elements[1].color=(.68,.74,.78,1);r.color_ramp.elements.new(.53).color=(.40,.49,.59,1);l.new(n0.outputs['Fac'],r.inputs['Fac']);l.new(r.outputs['Color'],bs.inputs['Base Color']);l.new(r.outputs['Color'],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=.22;m.diffuse_color=(.42,.51,.60,1)
for ob in list(s.objects):
 if ob.name.startswith('WORLD | continuous terrain'):
  ob.location.z-=.68
  for slot in ob.material_slots:
   if slot.material:slot.material=m
 if ob.name.startswith('CONTEXT | continuity-unlocked additions') and any(slot.material and slot.material.name.endswith('mountain') for slot in ob.material_slots):
  bpy.data.objects.remove(ob,do_unlink=True)
for g in meshdata['meshes']:
 if g['group'].startswith('WORLD | continuous terrain'):
  g['vertices_mm']=[q-680 if i%3==2 else q for i,q in enumerate(g['vertices_mm'])];g['color']=[.42,.51,.60]
meshdata['meshes']=[g for g in meshdata['meshes'] if not(g['group'].startswith('CONTEXT | continuity-unlocked additions') and g['material']=='mountain')]
# Distinct jagged distant ridges, three staggered layers, not identical semicircle silhouettes.
for layer,(y0,amp,mat) in enumerate(((25,3.8,'mist_far'),(19,4.5,'mist_mid'),(13.5,3.1,'mist_near'))):
 N=48;xs=[-31+62*i/N for i in range(N+1)];heights=[]
 for i,x in enumerate(xs):
  ridge=(.52+.24*math.sin(x*.47+layer*2.1)+.17*math.sin(x*1.16+1.7*layer)+.12*math.sin(x*2.87+layer));h=max(.12,ridge)*amp+rng.uniform(-.32,.25)
  if layer==2 and abs(x)<5.5:h*=.32
  heights.append(h)
 verts=[]
 for off in (0,1.15):
  verts.extend((x,y0+off+rng.uniform(-.20,.20),h-(off*.72)) for x,h in zip(xs,heights))
 verts.extend((x,y0-1.0,-2.5) for x in xs)
 faces=[(i,i+1,N+2+i,N+1+i) for i in range(N)]+[(i,2*(N+1)+i,2*(N+1)+i+1,i+1) for i in range(N)]
 add('Visionary layered horizon '+str(layer),mat,verts,faces)
# Actual support under ordinary architectural structures; intentionally visionary platforms
# retain their story-specific suspended appearance above cloud sea, not accidental prop floating.
if fam=='city_bridge':
 a=f['P01'];xx,yy=pos(a)
 for dy in (-2.5,.1,2.5):
  box('Bridge structural stone shaft beneath deck','stone_dark',xx,yy+dy,-1.55,2.30,.68,1.72)
  box('Bridge stone pier capital under slab','stone',xx,yy+dy,-.02,3.45,.75,.24)
elif fam=='tower':
 # Existing central core remains exact cylinder radius; add segmented stone bands and vertical ribs.
 a=f['P02'];xx,yy=pos(a);rad=a['w']/2
 def ring(z,r0,r1):
  N=72;v=[(xx+r*math.cos(i*math.tau/N),yy+r*math.sin(i*math.tau/N),z+h) for h,r in ((0,r0),(.11,r0),(.11,r1),(0,r1)) for i in range(N)]
  fs=[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for j in range(3) for i in range(N)]
  add('Central tower stone structural ring','stone_dark',v,fs)
 for z in (.50,1.12,2.15,2.65):ring(z,rad+.035,rad-.035)
 for i in range(12):
  t=i*math.tau/12;box('Central tower vertical stone ribs','stone',xx+(rad-.02)*math.cos(t),yy+(rad-.02)*math.sin(t),.56,.075,.075,2.08)
elif fam=='lotus_court':
 # Replace literal round disks with distinct radial petals physically attached to shared base.
 for fid in ('P02','P03','P04','P05','P06'):
  prefix=fid+' '
  for ob in list(s.objects):
   if ob.name.startswith(prefix):bpy.data.objects.remove(ob,do_unlink=True)
  meshdata['meshes']=[g for g in meshdata['meshes'] if not g['group'].startswith(prefix)]
  a=f[fid];xx,yy=pos(a);central=fid=='P02';t=math.atan2(yy,xx) if not central else math.pi/2;N=40
  # Pointed lotus petal outline with variable radius and curved tip. Exactly within source footprint.
  outline=[]
  for i in range(N):
   ang=i*math.tau/N;rr=.78+.17*math.cos(ang)-.06*math.cos(2*ang);u=math.cos(ang)*a['w']*.5*rr;v=math.sin(ang)*a['h']*.5*(.92-.25*max(0,math.cos(ang)))
   px=xx+u*math.cos(t)-v*math.sin(t);py=yy+u*math.sin(t)+v*math.cos(t);zz=.25+a['height']*.38+.10*max(0,math.cos(ang))**3;outline.append((px,py,zz))
  v=[(xx,yy,.25+a['height']*.70)]+outline+[(x,y,.25) for x,y,z in outline]
  fs=[(0,1+i,1+(i+1)%N) for i in range(N)]+[(1+i,1+N+i,1+N+(i+1)%N,1+(i+1)%N) for i in range(N)]+[tuple(range(1+N,1+2*N))]
  add(fid+' Sculpted attached lotus stone petal','petal',v,fs)
  # tangible medallion ridge follows petal length rather than a floating image/flat disc.
  for off in (-.22,.22):
   x=xx+math.cos(t)*off;y=yy+math.sin(t)*off
   box(fid+' Lotus petal incised rib','petal_edge',x,y,.25+a['height']*.38,.06,.055,.04)
# Controlled cool sky and warm rim light, no bloom/post-processing. Genuine light contribution.
for ob in s.objects:
 if ob.type=='LIGHT':
  ob.data.color=(1,.86,.63) if 'warm' in ob.name.lower() or ob.data.type=='SUN' else (.70,.80,.97)
  if ob.data.type=='AREA':ob.data.size*=1.25
# Use richer sky base with subtle gradient (world existing camera background retained).
for k,(v,fs) in G.items():
 mat=getmat(k.split(' | ')[-1]);me=bpy.data.meshes.new(k);me.from_pydata(v,[],fs);me.update();o=bpy.data.objects.new(k,me);bpy.context.collection.objects.link(o);me.materials.append(mat)
 if 'horizon' in k:
  mod=o.modifiers.new('Horizon rock solidity','SOLIDIFY');mod.thickness=.22
 elif 'petal' in k.lower():
  mod=o.modifiers.new('Hand-carved petal edge','BEVEL');mod.width=.018;mod.segments=3
 tri=[]
 for p in fs:
  for j in range(1,len(p)-1):tri.extend((p[0],p[j],p[j+1]))
 meshdata['meshes'].append({'group':k,'material':k.split(' | ')[-1],'color':[round(x,4) for x in mat.diffuse_color[:3]],'vertices_mm':[round(q*1000) for xyz in v for q in xyz],'indices':tri})
(R/'ThreeMesh.json').write_text(json.dumps(meshdata,separators=(',',':')));s.render.filepath=str(R/'Hero.png');s.cycles.samples=8;s.cycles.use_denoising=True;bpy.ops.render.render(write_still=True)
qa['actual_render_sha256']=hashlib.sha256((R/'Hero.png').read_bytes()).hexdigest();qa['vertices']=sum(len(m['vertices_mm'])//3 for m in meshdata['meshes']);qa['correction_script_sha256']=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest();qa['correction']='Replaced literal water-looking void with lower non-specular procedural cloud-sea material and three distinctive irregular mountain silhouette layers. Ordinary bridge supports descend below cloud, tower has actual stone bands, lotus court radial stone petals attach to base where applicable. Exact original focal geometry retained except obviously wrong circular petal placeholders.';qa['visionary_lookdev']='PROPOSED_NOT_APPROVED'
(R/'QA.json').write_text(json.dumps(qa,indent=2));s.render.filepath='//Hero.png';bpy.ops.wm.save_as_mainfile(filepath=str(R/'Family.blend'),compress=True);print('VOID_LOOKDEV_FIX',fam,flush=True)
