"""Measured second art pass after independent visual review: restrained material/lighting and lived-in detail.
No final approval claim; preserve plan footprints and all existing prop placements."""
import bpy,json,hashlib,pathlib,sys,math
from mathutils import Vector
B=pathlib.Path(__file__).resolve().parents[1];fam=sys.argv[sys.argv.index('--')+1];assert fam in ('academy_room','corridor');R=B/'families'/fam
qa=json.loads((R/'QA.json').read_text());s=bpy.context.scene;meshdata=json.loads((R/'ThreeMesh.json').read_text());meta=json.loads((B.parent/'places_recovery/generated/metadata'/(qa['representative_occurrence']+'_Place.json')).read_text());f={i['id']:i for i in meta['layout']['features']};floor=f['P01'];x1=floor['x']-6;x2=x1+floor['w'];y2=4-floor['y'];y1=y2-floor['h'];G={}
def pos(a):return a['x']+a['w']/2-6,4-a['y']-a['h']/2
def add(k,m,v,fs):
 key=k+' | '+m;a,b=G.setdefault(key,[[],[]]);off=len(a);a.extend(v);b.extend(tuple(x+off for x in p) for p in fs)
def box(k,m,x,y,z,w,d,h):
 add(k,m,[(x+i*w/2,y+j*d/2,z+t*h) for t in (0,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def lathe(k,m,x,y,z,profile,n=24):
 v=[(x+r*math.cos(i*math.tau/n),y+r*math.sin(i*math.tau/n),z+h) for r,h in profile for i in range(n)]
 fs=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(profile)-1) for i in range(n)]
 add(k,m,v,fs)
def getmat(m):
 q=bpy.data.materials.get('Place PBR | '+m)
 if not q:q=bpy.data.materials.new('Academy art addition | '+m);q.diffuse_color={'wood':(.20,.11,.05,1),'wood_hi':(.36,.20,.085,1),'stone':(.32,.32,.28,1),'stone_dark':(.15,.15,.13,1),'plaster':(.47,.37,.25,1),'dark':(.06,.075,.10,1),'bronze':(.22,.12,.065,1),'tile':(.38,.14,.055,1),'cloth':(.26,.18,.10,1),'bluecloth':(.09,.14,.18,1),'paper':(.67,.54,.36,1),'torch':(.92,.39,.06,1)}.get(m,(.3,.27,.22,1))
 return q
# Distinct wall material palette: reduce harsh muddy orange plaster and massive warm bounce.
# PBR original node maps remain, but calmer, more varied three-stop colors.
pm=getmat('plaster');pm.use_nodes=True
for n in pm.node_tree.nodes:
 if n.type=='VALTORGB':
  ramp=n.color_ramp
  vals=[(.25,.21,.155,1),(.45,.39,.295,1),(.62,.55,.42,1)]
  for e,c in zip(ramp.elements,vals):e.color=c
pm.diffuse_color=(.45,.39,.295,1)
for o in s.objects:
 if o.type!='LIGHT':continue
 if 'Warm reflected' in o.name:o.data.energy*=.45;o.data.color=(1,.79,.55)
 if o.name=='Academy interior soft reflection':o.data.energy*=.48;o.data.color=(1,.82,.64)
 if o.name=='Academy entrance indirect light':o.data.energy*=.80;o.data.color=(.68,.77,.93) if fam=='academy_room' else (1,.92,.77)
 if o.name=='Moon key':o.data.energy*=.78
 if o.data.type=='AREA':o.data.size*=1.12
def lamp(name,x,y,z):
 # open earthen oil vessel on actual wall shelf, physical rim and warm emitted local light.
 lathe(name+' clay oil bowl','tile',x,y,z,[(0,0),(.08,0),(.12,.035),(.12,.064),(.105,.065),(.095,.046),(.03,.022),(0,.022)])
 q=getmat('torch');q.use_nodes=True;b=next((n for n in q.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
 if b:b.inputs['Emission Color'].default_value=(1,.37,.045,1);b.inputs['Emission Strength'].default_value=1.2
 lathe(name+' tiny flame','torch',x,y,z+.05,[(.023,0),(.035,.025),(.019,.06),(.003,.12)],12)
 d=bpy.data.lights.new(name+' soft local light','POINT');d.energy=12;d.color=(1,.55,.23);d.shadow_soft_size=.23;o=bpy.data.objects.new(name+' soft local light',d);bpy.context.collection.objects.link(o);o.location=(x,y,z+.16)
if fam=='academy_room':
 # Rear wall period wooden storage shelf and a rolled cloth, useful without distracting identity props.
 xx=-.75;wy=pos(f['P02'])[1]-f['P02']['h']/2
 box('Service room wall wooden shelf','wood_hi',xx,wy-.27,1.24,1.6,.47,.075)
 for xx2 in (xx-.53,xx+.53):box('Service room shelf bracket','wood',xx2,wy-.17,1.01,.10,.27,.23)
 lamp('Service room warm diya',xx-.52,wy-.27,1.32)
 for j in range(3):
  lathe('Service room clay water jar '+str(j),'tile',xx+.01+j*.22,wy-.24,1.32,[(0,0),(.09,0),(.11,.12),(.07,.19),(.065,.21),(.045,.21),(.04,.08)],20)
 # Existing cot uses same asset positions. Add rolled textile and cushion with soft radius.
 a=f['P04'];bx,by=pos(a);z=.47
 box('Service room resting folded cotton blanket','bluecloth',bx+.35,by,z,a['w']*.43,a['h']*.75,.07)
 # fabric roll on cot (lathe rotated axis via profile vertices after building)
 k='Service room folded bolster | cloth';n=24;r=.095;L=a['h']*.55;v=[(bx-.50+r*math.cos(i*math.tau/n),by+y,z+r+r*math.sin(i*math.tau/n)) for y in (-L/2,L/2) for i in range(n)]
 add('Service room folded bolster','cloth',v,[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
 a=f['P05'];tx,ty=pos(a)
 for dx in (-a['w']*.32,a['w']*.32):
  box('Service room trunk corner iron straps','dark',tx+dx,ty-a['h']/2-.02,.09,.065,.04,.40)
 box('Service room trunk bronze latch','bronze',tx,ty-a['h']/2-.045,.39,.11,.045,.09)
 # Low tonal dado border across rear wall, connected timber rail near foot of wall.
 box('Service room rear timber dado rail','wood_hi',(x1+x2)/2,wy-.020,.43,x2-x1,.04,.055)
else:
 # Repeated structural timber strips follow the long load-bearing corridor. No obstruction to path.
 for xx,sign in ((x1+.025,1),(x2-.025,-1)):
  for yy in (-2.85,-.3,2.8):
   # Keep exact left and right door apertures clear: avoid overlap at their known y centers.
   fid='P04' if sign==1 else 'P05';a=f[fid];dy=pos(a)[1]
   if abs(yy-dy)<a['h']*.55:continue
   box('Academy corridor wall pilaster','wood',xx+sign*.035,yy,.16,.11,.12,2.13)
  box('Academy corridor continuous dado rail','wood_hi',xx+sign*.03,0,.45,.05,7.4,.065)
 # Back wall restrained period signage-like decorative panel (non-text), framed clay relief.
 box('Academy corridor rear wood relief frame','wood',0,y2-.075,1.24,1.75,.12,.72)
 box('Academy corridor rear relief center','stone',0,y2-.15,1.31,1.57,.05,.57)
 for i in range(5):
  box('Academy corridor abstract wood relief ridge','wood_hi',-.55+i*.275,y2-.19,1.39,.045,.04,.40)
 for xx in (-1.70,1.70):
  box('Academy corridor lamp shelf','wood_hi',xx,y2-.26,1.04,.43,.46,.075);lamp('Academy corridor diya '+str(xx),xx,y2-.25,1.12)
for k,(v,fs) in G.items():
 m=k.split(' | ')[-1];mat=getmat(m);me=bpy.data.meshes.new(k);me.from_pydata(v,[],fs);me.update();o=bpy.data.objects.new(k,me);bpy.context.collection.objects.link(o);me.materials.append(mat)
 mod=o.modifiers.new('Soft hand-finished edge','BEVEL');mod.width=.008;mod.segments=2
 if 'oil bowl' in k or 'jar' in k or 'bolster' in k:
  for p in me.polygons:p.use_smooth=True
 tri=[]
 for p in fs:
  for j in range(1,len(p)-1):tri.extend((p[0],p[j],p[j+1]))
 meshdata['meshes'].append({'group':k,'material':m,'color':[round(x,4) for x in mat.diffuse_color[:3]],'vertices_mm':[round(q*1000) for xyz in v for q in xyz],'indices':tri})
# Preserve current camera but slightly widen corridor to see both pathways, without moving geometry.
if fam=='corridor':
 s.camera.data.lens=34;qa['camera']['lens']=34
(R/'ThreeMesh.json').write_text(json.dumps(meshdata,separators=(',',':')));s.render.filepath=str(R/'Hero.png');s.cycles.samples=8;s.cycles.use_denoising=True;bpy.ops.render.render(write_still=True)
qa['actual_render_sha256']=hashlib.sha256((R/'Hero.png').read_bytes()).hexdigest();qa['vertices']=sum(len(m['vertices_mm'])//3 for m in meshdata['meshes']);qa['prior_correction_script_sha256']=qa.get('correction_script_sha256');qa['correction_script_sha256']=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest();qa['correction']+=' Independent art review added specific period timber wall details, functional lived-in storage/textile/lamps, calmer plaster palette and softer restrained key/fill; no identity and no original layout shift.'
(R/'QA.json').write_text(json.dumps(qa,indent=2));s.render.filepath='//Hero.png';bpy.ops.wm.save_as_mainfile(filepath=str(R/'Family.blend'),compress=True);print('ACADEMY_ART_REVIEW_FIX',fam,flush=True)
