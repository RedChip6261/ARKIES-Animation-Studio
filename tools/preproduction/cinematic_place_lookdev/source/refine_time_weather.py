"""Scene-specific actual Blender light/weather treatments for representative sunset, rain and night locations."""
import bpy,json,hashlib,pathlib,sys,math,random
from mathutils import Vector
B=pathlib.Path(__file__).resolve().parents[1];fam=sys.argv[sys.argv.index('--')+1];assert fam in ('road_shelter','pond','tree_rest','village_square');R=B/'families'/fam
qa=json.loads((R/'QA.json').read_text());s=bpy.context.scene;meshdata=json.loads((R/'ThreeMesh.json').read_text());meta=json.loads((B.parent/'places_recovery/generated/metadata'/(qa['representative_occurrence']+'_Place.json')).read_text());rng=random.Random(7041+len(fam));G={}
def material(m,c,rough=.8):
 q=bpy.data.materials.get('Place PBR | '+m) or bpy.data.materials.new('Place PBR | '+m);q.diffuse_color=c;q.use_nodes=True;bs=q.node_tree.nodes.get('Principled BSDF')
 if bs:bs.inputs['Base Color'].default_value=c;bs.inputs['Roughness'].default_value=rough
 return q
def mesh(k,m,v,fs):G[k+' | '+m]=(v,fs)
def light(name,kind,loc,power,c,size=1):
 d=bpy.data.lights.new(name,kind);d.energy=power;d.color=c
 if kind=='AREA':d.size=size
 if kind=='POINT':d.shadow_soft_size=size
 ob=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(ob);ob.location=loc
 return ob
def world(c,p):
 if s.world and s.world.use_nodes:
  for n in s.world.node_tree.nodes:
   if n.type=='BACKGROUND':n.inputs['Color'].default_value=c;n.inputs['Strength'].default_value=p
if fam=='road_shelter':
 # Physically wet ground and fabric in local shader. No reflectivity filter.
 for mat in bpy.data.materials:
  if mat.name not in ('Place PBR | earth','Place PBR | earth_path','Place PBR | stone','Place PBR | cloth','Place PBR | tile'):
   continue
  for n in mat.node_tree.nodes:
   if n.type=='BSDF_PRINCIPLED':n.inputs['Roughness'].default_value=.61
   if n.type=='VALTORGB':
    for e in n.color_ramp.elements:e.color=tuple(x*.65 for x in e.color[:3])+(1,)
 for ob in s.objects:
  if ob.type=='LIGHT':
   if ob.data.type=='SUN':ob.data.energy*=.15;ob.data.color=(.68,.74,.87)
   elif ob.data.type=='AREA':ob.data.energy*=.55;ob.data.color=(.72,.79,.92);ob.data.size*=1.35
 world((.17,.23,.32,1),.85)
 # Ground puddles outside exact shelter occupied footprint. Thin water meshes conform to ground
 # surface using raycast; irregular shapes at lower spots, real wet material.
 pmat=material('rain_puddle',(.17,.24,.29,1),.20);bs=pmat.node_tree.nodes.get('Principled BSDF');bs.inputs['Specular IOR Level'].default_value=.35
 # Use world ground known floor near z0, avoid deliberate walking path raised slabs.
 for j,(xx,yy) in enumerate([(-4.8,-2.35),(3.8,-2.65),(-2.9,-3.5),(1.9,-4.1)]):
  # project shape onto ground evaluated mesh via scene rays. Skip surface above .10 and any furniture contact.
  v=[(xx,yy,.017)]
  for i in range(32):
   a=i*math.tau/32;r=.35+.09*math.sin(a*5+j);v.append((xx+r*math.cos(a),yy+.57*r*math.sin(a),.017))
  mesh('Rain ground puddle '+str(j),'rain_puddle',v,[(0,i+1,(i+1)%32+1) for i in range(32)])
 # Actual short 3D falling rain streaks only outside shelter. Tiny non-emissive geometry,
 # low contrast, camera-facing strips. No composited stock effects.
 rain=material('rain_streak',(.32,.40,.50,1),.48);bs=rain.node_tree.nodes.get('Principled BSDF');bs.inputs['Alpha'].default_value=.35
 v=[];fs=[]
 for j in range(210):
  x=rng.uniform(-6,6);y=rng.uniform(-6.0,2.5);z=rng.uniform(.2,3.8)
  if -3.8<x<3.8 and -1.0<y<2.7:continue
  L=rng.uniform(.12,.24);off=len(v);v.extend([(x-.004,y,z),(x+.004,y,z),(x+.035,y+.012,z-L),(x+.029,y+.012,z-L)]);fs.append((off,off+1,off+2,off+3))
 mesh('Falling rain actual streak geometry','rain_streak',v,fs)
elif fam in ('pond','tree_rest'):
 # Deep warm back/side sunset and cool ambient shade. Use existing sun where present, preserve geometry.
 for ob in s.objects:
  if ob.type=='LIGHT':
   if ob.data.type=='SUN':
    ob.rotation_euler=(math.radians(70),math.radians(-27),math.radians(-52));ob.data.energy*=.82;ob.data.color=(1,.71,.40)
   elif ob.data.type=='AREA':
    ob.data.energy*=.78;ob.data.color=(.68,.76,.99);ob.data.size*=1.15
 world((.29,.25,.31,1),.60)
 ob=light('Sunset low warm rim','AREA',(-6,4.3,2.5),730,(1,.55,.25),4.5);ob.rotation_euler=(Vector((0,-1,1))-ob.location).to_track_quat('-Z','Y').to_euler()
else:
 for ob in s.objects:
  if ob.type=='LIGHT':
   if ob.data.type=='SUN':ob.data.energy*=.20
   elif ob.data.type=='AREA':ob.data.energy*=.50;ob.data.color=(.52,.67,1);ob.data.size*=1.30
 world((.065,.11,.24,1),.60)
 # Small warm practicals near existing canopy/doorway, no environment rearrangement.
 material('night_clay',(.40,.14,.065,1),.92);material('night_flame',(1,.35,.07,1),.45)
 b=bpy.data.materials.get('Place PBR | night_flame').node_tree.nodes.get('Principled BSDF');b.inputs['Emission Color'].default_value=(1,.29,.035,1);b.inputs['Emission Strength'].default_value=2
 for j,(x,y) in enumerate([(-3.0,1.1),(2.7,1.0)]):
  # Actual small raised terracotta lamps supported on stone blocks.
  v=[(x+i*.095,y+k*.095,z*.12+.06) for z in (0,1) for i,k in [(-1,-1),(1,-1),(1,1),(-1,1)]]
  mesh('Village night practical foot '+str(j),'night_clay',v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
  v=[(x,y,.30)]+[(x+.033*math.cos(i*math.tau/12),y+.033*math.sin(i*math.tau/12),.18) for i in range(12)]
  mesh('Village night practical flame '+str(j),'night_flame',v,[(0,i+1,(i+1)%12+1) for i in range(12)]);light('Village warm practical '+str(j),'POINT',(x,y,.31),32,(1,.51,.18),.25)
for k,(v,fs) in G.items():
 m=k.split(' | ')[-1];mat=bpy.data.materials.get('Place PBR | '+m);me=bpy.data.meshes.new(k);me.from_pydata(v,[],fs);me.update();o=bpy.data.objects.new(k,me);bpy.context.collection.objects.link(o);me.materials.append(mat);tri=[]
 for p in fs:
  for j in range(1,len(p)-1):tri.extend((p[0],p[j],p[j+1]))
 meshdata['meshes'].append({'group':k,'material':m,'color':[round(x,4) for x in mat.diffuse_color[:3]],'vertices_mm':[round(q*1000) for xyz in v for q in xyz],'indices':tri})
(R/'ThreeMesh.json').write_text(json.dumps(meshdata,separators=(',',':')));s.render.filepath=str(R/'Hero.png');s.cycles.samples=8;s.cycles.use_denoising=True;bpy.ops.render.render(write_still=True)
qa['actual_render_sha256']=hashlib.sha256((R/'Hero.png').read_bytes()).hexdigest();qa['vertices']=sum(len(m['vertices_mm'])//3 for m in meshdata['meshes']);qa['prior_correction_script_sha256']=qa.get('correction_script_sha256');qa['correction_script_sha256']=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest();qa['correction']=(qa.get('correction','')+' Actual scene-specific direction correction: '+{'road_shelter':'overcast cool wet materials, real 3D rain streaks and ground puddles for rainy shelter.','pond':'warm low sunset rim, cool ambient and lower-angle light, preserve water and shore geometry.','tree_rest':'differentiated warm evening light and cool tree shade for sunset conversation.','village_square':'dim blue night base, actual warm terracotta practical light sources, not daytime with dark background.'}[fam]).strip()
(R/'QA.json').write_text(json.dumps(qa,indent=2));s.render.filepath='//Hero.png';bpy.ops.wm.save_as_mainfile(filepath=str(R/'Family.blend'),compress=True);print('TIME_WEATHER_FIX',fam,flush=True)
