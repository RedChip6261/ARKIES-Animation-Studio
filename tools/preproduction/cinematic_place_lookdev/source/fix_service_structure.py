"""Resolve desk/infirmary open-stage walls and village hut doorway obstruction in unapproved family drafts."""
import bpy,json,pathlib,hashlib,sys,math
from mathutils import Vector
B=pathlib.Path(__file__).resolve().parents[1];fam=sys.argv[sys.argv.index('--')+1];assert fam in ('ledger','infirmary','village_hut');R=B/'families'/fam
qa=json.loads((R/'QA.json').read_text());s=bpy.context.scene;meshdata=json.loads((R/'ThreeMesh.json').read_text());meta=json.loads((B.parent/'places_recovery/generated/metadata'/(qa['representative_occurrence']+'_Place.json')).read_text());f={i['id']:i for i in meta['layout']['features']};floor=f['P01'];x1=floor['x']-6;x2=x1+floor['w'];y2=4-floor['y'];y1=y2-floor['h'];cx=(x1+x2)/2;cy=(y1+y2)/2
def pos(a):return a['x']+a['w']/2-6,4-a['y']-a['h']/2
G={}
def box(k,m,x,y,z,w,d,h):
 key=k+' | '+m;v,fs=G.setdefault(key,[[],[]]);off=len(v);v.extend([(x+i*w/2,y+j*d/2,z+t*h) for t in (0,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]])
 fs.extend(tuple(i+off for i in p) for p in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def getmat(m):
 q=bpy.data.materials.get('Place PBR | '+m)
 if not q:q=bpy.data.materials.new('Service addition | '+m);q.diffuse_color={'wood':(.20,.11,.05,1),'wood_hi':(.36,.20,.085,1),'stone':(.33,.33,.29,1),'stone_dark':(.15,.15,.13,1),'plaster':(.47,.37,.25,1),'brick':(.42,.20,.10,1),'cloth':(.26,.17,.08,1),'paper':(.69,.57,.37,1)}.get(m,(.3,.27,.22,1))
 return q
if fam=='village_hut':
 # Actual hut shell already has built-in traditional plank door. Remove misinterpreted
 # P02 giant front cabinet that hid it. Retain exact P02 footprint as intended entrance step.
 for o in list(s.objects):
  if o.name.startswith('P02 Doorway'):bpy.data.objects.remove(o,do_unlink=True)
 meshdata['meshes']=[g for g in meshdata['meshes'] if not g['group'].startswith('P02 Doorway')]
 a=f['P02'];xx,yy=pos(a)
 box('P02 entrance masonry threshold','brick',xx,yy,0,a['w'],a['h'],a['height'])
 box('P02 entrance masonry threshold stone nosing','stone',xx,yy-a['h']*.36,a['height']-.035,a['w'],a['h']*.21,.035)
else:
 z=f['P02']['height']
 for xx in (x1-.08,x2+.08):
  box('Service interior sidewall','plaster',xx,cy,0,.26,y2-y1,z)
  box('Service interior stone base','stone_dark',xx,cy,0,.30,y2-y1,.16)
 box('Service interior ceiling','wood',cx,cy,z+.08,x2-x1+.48,y2-y1+.28,.15)
 for j in range(7):
  yy=y1+(j+.5)*(y2-y1)/7;box('Service interior transverse rafters','wood_hi',cx,yy,z-.10,x2-x1+.46,.15,.20)
 box('Service interior front lintel','wood_hi',cx,y1,z-.14,x2-x1+.38,.22,.25)
 if fam=='infirmary':
  # Distinct privacy screen, cotton curtain folds and physical frame at exact original screen footprint.
  for o in list(s.objects):
   if o.name.startswith('P05 Screen'):bpy.data.objects.remove(o,do_unlink=True)
  meshdata['meshes']=[g for g in meshdata['meshes'] if not g['group'].startswith('P05 Screen')]
  a=f['P05'];xx,yy=pos(a);h=a['height'];dd=a['h']
  for off in (-dd/2,dd/2):box('P05 Screen timber support','wood',xx,yy+off,0,.075,.075,h+.12)
  box('P05 Screen timber rail','wood_hi',xx,yy,h+.045,.07,dd+.09,.07)
  key='P05 Screen folded cotton fabric | cloth';v=[];fs=[];N=36
  for k in range(N+1):
   y=yy-dd/2+k*dd/N;x=xx+.068*math.sin(k*math.tau/6);bottom=.22+.025*math.sin(k*.9)
   v.extend([(x,y,bottom),(x,y,h+.05)])
  fs=[(2*k,2*k+2,2*k+3,2*k+1) for k in range(N)]
  G[key]=(v,fs)
  for fid in ('P03','P04'):
   a=f[fid];xx2,yy2=pos(a);box('Cot folded textile '+fid,'cloth',xx2,yy2,a['height']+.07,a['w']*.85,a['h']*.82,.045)
 def area(name,loc,t,power,color,size):
  data=bpy.data.lights.new(name,'AREA');data.energy=power;data.color=color;data.shape='DISK';data.size=size;o=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
 area('Service broad doorway light',(x1+.7,y1-.4,1.9),(0,1,.8),480,(.54,.65,1) if qa['night_proposal'] else (1,.82,.65),3.5)
 area('Service local warm reflection',(x2-2.1,cy,z-.3),(0,1,.8),125,(1,.69,.40),2)
 cam=s.camera;cam.location=(1.8,-6.4,1.68);target=Vector((0,.65,1.08));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=38;qa['camera']={'location':list(cam.location),'target':list(target),'lens':cam.data.lens}
for k,(v,fs) in G.items():
 m=k.split(' | ')[-1];mat=getmat(m);me=bpy.data.meshes.new(k);me.from_pydata(v,[],fs);me.update();o=bpy.data.objects.new(k,me);bpy.context.collection.objects.link(o);me.materials.append(mat)
 if 'fabric' in k:
  for p in me.polygons:p.use_smooth=True
  mod=o.modifiers.new('Cotton thickness','SOLIDIFY');mod.thickness=.012
 else:
  mod=o.modifiers.new('Hand-finished edge','BEVEL');mod.width=.008;mod.segments=2
 tri=[]
 for p in fs:
  for j in range(1,len(p)-1):tri.extend((p[0],p[j],p[j+1]))
 meshdata['meshes'].append({'group':k,'material':m,'color':[round(x,4) for x in mat.diffuse_color[:3]],'vertices_mm':[round(q*1000) for xyz in v for q in xyz],'indices':tri})
(R/'ThreeMesh.json').write_text(json.dumps(meshdata,separators=(',',':')));s.render.filepath=str(R/'Hero.png');s.cycles.samples=8;s.cycles.use_denoising=True;bpy.ops.render.render(write_still=True)
qa['actual_render_sha256']=hashlib.sha256((R/'Hero.png').read_bytes()).hexdigest();qa['vertices']=sum(len(m['vertices_mm'])//3 for m in meshdata['meshes']);qa['correction_script_sha256']=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest();qa['correction']='Removed oversized pasted doorway cabinet; exact footprint now real masonry threshold, preserved original hut door and geometry.' if fam=='village_hut' else 'Added connected ceiling and structural supports, doorway lighting; infirmary screen is folded cotton with support frame, not rigid slab. Original prop and room positions retained as draft.'
(R/'QA.json').write_text(json.dumps(qa,indent=2));s.render.filepath='//Hero.png';bpy.ops.wm.save_as_mainfile(filepath=str(R/'Family.blend'),compress=True)
print('SERVICE_TARGETED_FIX',fam,flush=True)
