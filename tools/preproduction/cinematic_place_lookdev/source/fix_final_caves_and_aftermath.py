"""Fix explicit underground chamber sky, final-gate opaque placeholder, and coplanar aftermath exit.
Actual source only; unapproved family review drafts."""
import bpy,json,hashlib,pathlib,sys,math
from mathutils import Vector
B=pathlib.Path(__file__).resolve().parents[1];fam=sys.argv[sys.argv.index('--')+1];assert fam in ('patala_passage','patala_chamber','final_hall','inner_gate','aftermath');R=B/'families'/fam
qa=json.loads((R/'QA.json').read_text());s=bpy.context.scene;meshdata=json.loads((R/'ThreeMesh.json').read_text());meta=json.loads((B.parent/'places_recovery/generated/metadata'/(qa['representative_occurrence']+'_Place.json')).read_text());f={i['id']:i for i in meta['layout']['features']};floor=f['P01'];x1=floor['x']-6;x2=x1+floor['w'];y2=4-floor['y'];y1=y2-floor['h'];cx=(x1+x2)/2;cy=(y1+y2)/2;G={}
def pos(a):return a['x']+a['w']/2-6,4-a['y']-a['h']/2
def add(k,m,v,fs):
 key=k+' | '+m;a,b=G.setdefault(key,[[],[]]);off=len(a);a.extend(v);b.extend(tuple(x+off for x in p) for p in fs)
def box(k,m,x,y,z,w,d,h):
 add(k,m,[(x+i*w/2,y+j*d/2,z+t*h) for t in (0,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def getmat(m):
 q=bpy.data.materials.get('Place PBR | '+m)
 if not q:q=bpy.data.materials.new('Cavern addition | '+m);q.diffuse_color={'wood':(.20,.11,.05,1),'wood_hi':(.36,.20,.085,1),'stone':(.32,.32,.28,1),'stone_dark':(.15,.15,.13,1),'dark':(.06,.075,.10,1)}.get(m,(.3,.27,.22,1))
 return q
if fam=='aftermath':
 # Actual visible black moire on coplanar top faces: floor and exit route both at z=.100m.
 # Increase only top exit vertex z by .012m; base remains z=0, no change to route x/y or length.
 for o in s.objects:
  if o.name.startswith('P06 Exit route') and o.type=='MESH':
   for v in o.data.vertices:
    if abs(v.co.z-.100)<.001:v.co.z+=.012
   o.data.update()
 for g in meshdata['meshes']:
  if g['group'].startswith('P06 Exit route'):g['vertices_mm']=[q+12 if i%3==2 and abs(q-100)<1 else q for i,q in enumerate(g['vertices_mm'])]
else:
 z=2.5 if fam=='patala_passage' else 2.45 if fam=='patala_chamber' else 2.8
 # Rough enclosed cavern ceiling made from actual continuous triangulated geometry.
 # Back/side masonry infill integrated now rather than leaving blue sky gap.
 w=x2-x1+.55;N=36;M=12;v=[]
 for j in range(M+1):
  yy=y1+(y2-y1)*j/M
  for i in range(N+1):
   t=math.pi*i/N;xx=cx+w/2*math.cos(t);zz=z+.85*math.sin(t)+.08*math.sin(i*1.7+j*.83)+.05*math.sin(i*2.17-j)
   v.append((xx,yy,zz))
 fs=[(j*(N+1)+i,j*(N+1)+i+1,(j+1)*(N+1)+i+1,(j+1)*(N+1)+i) for j in range(M) for i in range(N)]
 add('Enclosed continuous vaulted cavern ceiling','dark',v,fs)
 box('Cavern rear ceiling gable','dark',cx,y2+.02,z-.45,x2-x1+.85,.42,1.47)
 for xx in (x1-.16,x2+.16):box('Cavern side join infill','dark',xx,cy,z-.67,.40,y2-y1+.35,.85)
 if fam=='final_hall':
  # Actual doorway feature before correction was a blocking brown box. Treat as double
  # paneled closed door (no invention of traversable route through source wall).
  prefix='P03 Final doorway'
  for o in list(s.objects):
   if o.name.startswith(prefix):bpy.data.objects.remove(o,do_unlink=True)
  meshdata['meshes']=[g for g in meshdata['meshes'] if not g['group'].startswith(prefix)]
  a=f['P03'];xx,yy=pos(a);h=a['height'];w=a['w'];d=a['h']
  for sign in (-1,1):
   for j in range(8):
    x=xx+sign*w/4-w/4+(j+.5)*w/16
    box('P03 Final doorway fitted wooden leaf planks','wood',x,yy,.18,w/16-.005,d*.60,h)
   for zz in (.55,1.29):box('P03 Final doorway iron bracing','dark',xx+sign*w/4,yy-d*.34,zz,w/2-.02,.05,.085)
  for off in (-w/2,w/2):box('P03 Final doorway fitted masonry jamb','stone',xx+off,yy,.15,.19,d*.80,h+.25)
  box('P03 Final doorway lintel','stone',xx,yy,h+.18,w+.33,d*.83,.19)
 # Controlled low practical illumination. Existing scene action/focal areas retained.
 def area(name,loc,t,power,color,size):
  d=bpy.data.lights.new(name,'AREA');d.energy=power;d.color=color;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
 area('Deep cavern reflected cool glow',(x1+.4,y1-.25,1.8),(0,1,.7),230,(.45,.56,.82),2.2)
 area('Deep cavern warm practical',(x2-.5,cy+.7,1.8),(0,1,.6),95,(1,.55,.27),1.3)
for k,(v,fs) in G.items():
 m=k.split(' | ')[-1];mat=getmat(m);me=bpy.data.meshes.new(k);me.from_pydata(v,[],fs);me.update();o=bpy.data.objects.new(k,me);bpy.context.collection.objects.link(o);me.materials.append(mat)
 if 'ceiling' in k and 'continuous' in k:
  mod=o.modifiers.new('Continuous rock thickness','SOLIDIFY');mod.thickness=.16
 else:
  mod=o.modifiers.new('Weathered joins','BEVEL');mod.width=.009;mod.segments=2
 tri=[]
 for p in fs:
  for j in range(1,len(p)-1):tri.extend((p[0],p[j],p[j+1]))
 meshdata['meshes'].append({'group':k,'material':m,'color':[round(x,4) for x in mat.diffuse_color[:3]],'vertices_mm':[round(q*1000) for xyz in v for q in xyz],'indices':tri})
(R/'ThreeMesh.json').write_text(json.dumps(meshdata,separators=(',',':')));s.render.filepath=str(R/'Hero.png');s.cycles.samples=8;s.cycles.use_denoising=True;bpy.ops.render.render(write_still=True)
qa['actual_render_sha256']=hashlib.sha256((R/'Hero.png').read_bytes()).hexdigest();qa['vertices']=sum(len(m['vertices_mm'])//3 for m in meshdata['meshes']);qa['correction_script_sha256']=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest();qa['correction']='Actual coplanar exit top and hall floor black artifact corrected with 12mm additional supported exit lip, footprint unchanged.' if fam=='aftermath' else 'Eliminated visible exterior sky in explicitly enclosed underground chambers with connected continuous vaulted rock and gable closures; final doorway detailed when applicable. Existing focal feature positions preserved.'
(R/'QA.json').write_text(json.dumps(qa,indent=2));s.render.filepath='//Hero.png';bpy.ops.wm.save_as_mainfile(filepath=str(R/'Family.blend'),compress=True);print('FINAL_CAVE_FIX',fam,flush=True)
