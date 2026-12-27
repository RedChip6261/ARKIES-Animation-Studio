"""Occurrence-specific native camera-level environment candidates for the opening and early recurring scenes.
Reads original canonical metadata without modifying it; never claims set identity or actor/storyboard approval."""
import bpy,json,pathlib,sys,math,hashlib,time,os,random
from mathutils import Vector
B=pathlib.Path(__file__).resolve().parents[2];OUT=B/'occurrence_priority/renders';DEFAULT=M=B.parent/'places_recovery/generated/metadata'
if not M.is_dir():M=B.parent/'place_sheets/generated/metadata'
M=pathlib.Path(os.environ.get('PLACE_METADATA',M));sys.path.insert(0,str(B/'source'));sys.path.insert(0,str(B.parent/'places_render_catalog/source'))
from render_family import Cinema,clear,light,col,COLOR
# Scene-specific staging and direction from exact action beats, explicit proposed rather than approved.
PLANS={
'E001_S1':{'time':'morning','camera':((4.0,-8.6,3.0),(0,.8,.95),36),'stage':'Wide opening courtyard, actual test stone and ledger station in witness shade; preserve clear semicircle queue space and stone palm approach. Test stone neutral before action.','dressing':'registration table, open ledger, shaded witness zone, local clay water vessels'},
'E001_S2':{'time':'morning inherited proposed from adjacent S1','camera':((-3.1,-5.7,.83),(.15,.75,.75),35),'stage':'Low tracking viewpoint of clear stone approach/exit route for jeering boys and Shiva intervention. Same courtyard layout feature positions as S1, physical identity still unresolved; no invented blockers.','dressing':'same table/ledger and test stone design proposal, lower eye-line, unobstructed exit lane'},
'E001_S3':{'time':'morning inherited proposed from adjacent S1/S2','camera':((1.8,-6.8,1.42),(-1.25,.85,1.06),35),'stage':'Track toward courtyard exit with readable noticeboard; reserve walking route. Success list text not supplied, keep paper strips blank. Test stone sightline back to courtyard unresolved, no invented second stone.','dressing':'noticeboard with blank result papers, threshold and village frontage'},
'E003_S1':{'time':'afternoon','camera':((-2.0,-6.5,.94),(.90,.35,.63),35),'stage':'Low path follow with actual dense grass margin where spirit cub peeks; keep central walking route clear and actor-held peanut packet unsimulated.','dressing':'grass verge, uneven earthen lane, clay doorway utensils'},
'E003_S2':{'time':'afternoon inherited proposed from adjacent scene','camera':((2.25,-5.3,1.08),(-.85,1.03,.75),37),'stage':'Ground-level shaded tree/root refuge for tiny cub; reserve path under scarf and room for Krishna to loosen scarf. No character, scarf or wrist thread placed before approved interaction.','dressing':'broad single shade tree, connected exposed roots, natural root mound, resting edge and leaves'},
'E003_S3':{'time':'afternoon inherited proposed from adjacent scene','camera':((-1.7,-4.9,.86),(1.58,-.45,.42),40),'stage':'Low frame of actual flat food-sharing stone and three leaf portions near path edge; central route clear for cub following boys.','dressing':'flat stone, three little folded leaf portions and nuts, brush at edge'},
'E004_S1':{'time':'next morning','camera':((3.8,-8.35,2.67),(0,.75,1.0),35),'stage':'Formal public trial of same template courtyard; add actual flags, ledger station and clear approach. No child/teacher glow or energy fabricated in environment preview.','dressing':'ceremonial tied flags, open ledger, witness shelter, neutral stone'},
'E004_S2':{'time':'morning inherited proposed from adjacent S1','camera':((3.1,-5.8,1.56),(.05,.96,1.0),39),'stage':'Deliberate over-shoulder stage toward measuring stone; maintain shoulder and hand access from platform, examiner station actual closed/open ledger prop staged.','dressing':'larger upright measuring stone, separate solid steps, actual examiner ledger'},
'E004_S3':{'time':'later proposed; canonical beat looks toward evening forest','camera':((-.5,-4.9,.68),(0,-.75,.55),42),'stage':'Low step descent with actual fallen blank result strip; no text invented, no reflection actor until animation. Maintain measuring stone and examiner station continuity proposal.','dressing':'grounded dais steps, closed ledger, fallen blank paper strip, cooler late-afternoon light'},
'E005_S1':{'time':'noon','camera':((-2.6,-8.5,2.6),(-.90,.55,1.0),30),'stage':'Clear wide lane for caravan stopping near well, actual well at lane margin based on canonical action (new proposal). Ring and moving caravan remain separately owned prop/character interaction tasks.','dressing':'open masonry well, small roadside stone, pots, wider reserved arrival lane'}
}
KEYS=list(PLANS)
class Occurrence(Cinema):
 def __init__(self,d):
  super().__init__(int(hashlib.sha256(d['layout_family'].encode()).hexdigest()[:8],16),d['canonical_time_variant'],d['layout']['ground']);self.data=d;self.id=d['place_sheet_id'];self.feature_bounds={};self.basez={}
 def feature(self,f,allf,family):
  x=f['x']+f['w']/2-6;y=4-f['y']-f['h']/2;w,d,h=f['w'],f['h'],f['height'];l=f['label'].lower();self.basez[f['id']]=self.zbase
  if 'test stone' in l or 'measuring stone' in l:
   # connected weathered monolith, gently planar palm-facing front, exact supplied footprint/height.
   n=36;levels=[(0,.73),(.055,.91),(.16,.98),(.47,.91),(.75,.82),(1,.45)];v=[]
   for zi,(zq,r) in enumerate(levels):
    for i in range(n):
     t=i*math.tau/n;rx=math.copysign(abs(math.cos(t))**.79,math.cos(t));ry=math.copysign(abs(math.sin(t))**.76,math.sin(t));jitter=1+.018*math.sin(i*2.11+zi*.51)
     v.append((x+w*.49*r*rx*jitter,y+d*.49*r*ry*jitter,h*zq+.014*math.sin(t*3)*zq))
   faces=[tuple(range(n-1,-1,-1)),tuple((len(levels)-1)*n+i for i in range(n))]+[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(levels)-1) for i in range(n)]
   self.mesh('stone_dark',v,faces)
   return
  if 'step' in l or 'low threshold' in l or 'resting edge' in l:
   self.box('stone',x,y,0,w,d,h);return
  if self.id=='E003_S2' and l=='shade tree':
   # One broad natural shading tree, exact plan center and width, original root geometry.
   self.tree(x,y,w,d,h);return
  if self.id=='E003_S2' and l=='root base':
   n=40;v=[(x,y,h*.82)]
   for i in range(n):
    t=i*math.tau/n;r=1+.09*math.sin(5*t)+.04*math.cos(9*t);v.append((x+w*.48*r*math.cos(t),y+d*.48*r*math.sin(t),.005))
   self.mesh('earth',v,[(0,i+1,(i+1)%n+1) for i in range(n)])
   return
  super().feature(f,allf,family)
 def desk(self,x,y,h=.69,w=1.25,d=.66):
  self.box('wood_hi',x,y,h-.07,w,d,.07)
  for dx in(-.42,.42):
   for dy in(-.38,.38):self.beam('wood',(x+dx*w,y+dy*d,0),(x+dx*w,y+dy*d,h-.07),.045,.04,8)
  for dx in(-.42,.42):self.box('wood',x+dx*w,y,.21,.09,d*.76,.07)
 def ledger(self,x,y,z,open=True):
  self.box('wood',x,y,z,.46,.32,.025)
  if open:
   for side in(-1,1):
    p=[(x+side*.01,y-.15,z+.032),(x+side*.22,y-.15,z+.043),(x+side*.22,y+.15,z+.041),(x+side*.01,y+.15,z+.032)]
    self.mesh('paper',p,[(0,1,2,3)])
    # visible blank paper ruled marks, no invented Telugu text/names.
    for j in range(5):
     yy=y-.10+j*.042;self.box('wood_hi',x+side*.115,yy,z+.044,.14,.006,.003)
  else:self.box('paper',x,y,z+.025,.43,.30,.05);self.box('wood',x,y,z+.076,.45,.32,.015)
 def leaf_packet(self,x,y,z,n):
  ang=(n-1)*.6;rad=.15;pts=[]
  for i in range(10):
   t=i*math.tau/10;u=rad*math.cos(t);v=.09*math.sin(t)*(1-.25*abs(math.cos(t)));pts.append((x+u*math.cos(ang)-v*math.sin(ang),y+u*math.sin(ang)+v*math.cos(ang),z+.018*abs(math.sin(t))))
  self.mesh('leaf3',[(x,y,z+.005)]+pts,[(0,i+1,(i+1)%10+1) for i in range(10)])
  for j in range(n+1):self.blob('paper',x+(j-n/2)*.035,y,z+.025,.023,.014,.012,n=8,rings=5,rough=.02)
 def staged(self):
  k=self.id;f={p['id']:p for p in self.data['layout']['features']}
  self.group='DRESSING | '+k;self.zbase=0
  # Consistency: E001 S1/S2 share same authored geometry + desk design proposal with distinct camera.
  if k in ('E001_S1','E001_S2','E004_S1'):
   # Under witness shade margin, behind central approach. Exact family layout preserved.
   self.desk(-4.12,1.3,h=.70,w=1.12,d=.64);self.ledger(-4.12,1.3,.70,open=True)
   self.pot('tile',-4.37,-.16,.02,.16,.16,.30);self.pot('tile_lo',-4.68,.12,.02,.20,.20,.43)
   # Worn clay-plaster edging and nonblocking details along perimeter.
   for xx,yy in [(-4.7,3.2),(4.7,3.4)]:self.pot('tile',xx,yy,0,.24,.24,.42)
   if k=='E004_S1':
    # Formal trial flag strand tied to actual posts outside court. Cloth hangs, no floating decoration.
    A=(-4.55,3.30,2.46);Z=(4.55,3.30,2.46)
    for x in (-4.55,4.55):self.beam('wood',(x,3.30,0),(x,3.30,2.48),.055,.04,10)
    points=[(A[0]+(Z[0]-A[0])*i/12,3.30,2.46-.18*math.sin(math.pi*i/12)) for i in range(13)]
    for i in range(12):self.beam('wood_hi',points[i],points[i+1],.010,n=6)
    for i in range(1,12):
     x,y,z=points[i];self.mesh(self.r.choice(['redcloth','bluecloth','cloth','gold']),[(x-.15,y,z),(x+.15,y,z),(x+.06,y+.045,z-.33)],[(0,1,2)])
  elif k=='E001_S3':
   # Board positioned alongside actual frontage, not blocking exit or adding false names.
   x=-2.05;y=2.55
   for dx in(-.43,.43):self.beam('wood',(x+dx,y,0),(x+dx,y,1.65),.045,.04,8)
   self.box('wood',x,y,1.0,1.10,.115,.68);self.box('wood_hi',x,y-.074,1.03,1.04,.045,.61)
   for i in range(5):
    for j in range(2):self.box('paper',x-.39+i*.19,y-.113,1.13+j*.24,.15,.018,.18)
   self.pot('tile',-3.2,-1.35,.02,.20,.20,.39)
  elif k=='E003_S1':
   self.reeds(1.75, -.30,.52,1.25,36);self.reeds(1.92,.90,.45,.85,23)
   self.pot('tile',-3.75,.30,0,.21,.22,.38);self.pot('tile_lo',-3.47,.20,0,.13,.13,.26)
   # A few broken-off leaves on ground near the verge, no actor-held cone pre-placed.
   for i in range(8):self.leaf((1.70+self.r.uniform(-.20,.22),-.55+self.r.uniform(-.3,.3),.016),.15,.07,'leaf3',.02)
  elif k=='E003_S2':
   # Ground-level soft leaf litter, grass and exposed roots; no scarf/chinni geometry.
   for i in range(30):
    a=i*2.399;rr=self.r.uniform(.42,1.34);self.leaf((-0.90+rr*math.cos(a),1.23+rr*math.sin(a),.018),self.r.uniform(.09,.18),.058,'leaf3',.03)
   self.reeds(.90,1.92,.72,.48,18)
  elif k=='E003_S3':
   # Three actual portions rest on a supported flat stone at edge of walking route.
   x=1.58;y=-.45;self.lathe('stone',x,y,0,.49,.34,[(.62,0),(.98,.06),(1,.17),(.83,.24)],24)
   for j in range(3):self.leaf_packet(x+(j-1)*.235,y,.243,j+1)
   self.reeds(2.0,.8,.42,.75,24)
  elif k in ('E004_S2','E004_S3'):
   # Actual examiner station already in exact plan; ensure recognizable table/ledger at its top.
   a=f['P06'];xx=a['x']+a['w']/2-6;yy=4-a['y']-a['h']/2;top=a['height']
   self.ledger(xx,yy,top+.037,open=(k=='E004_S2'))
   if k=='E004_S3':
    # Fallen blank paper strip supported on lower solid masonry step, no false verdict text.
    a=f['P03'];px=a['x']+a['w']/2-6;py=4-a['y']-a['h']/2;z=self.basez.get('P03',0)+a['height']+.005
    self.mesh('paper',[(px-.12,py-.08,z),(px+.13,py-.07,z+.012),(px+.10,py+.09,z+.004),(px-.125,py+.10,z+.002)],[(0,1,2,3)])
  elif k=='E005_S1':
   # Actual open masonry well placed near lane margin per story; no obstruction of reserved central caravan approach.
   x=-5.30;y=-.45;r=.59
   self.lathe('stone',x,y,0,r,r,[(.94,0),(1,.11),(.98,.58),(.94,.65),(.72,.65),(.72,.08),(.94,0)],36,caps=False)
   self.cyl('water_deep',x,y,.17,r*.70,r*.70,.026,36)
   self.lathe('stone_pale',x,y,.60,r,r,[(.98,0),(1.04,.035),(1.04,.09),(.70,.09),(.70,0)],36,caps=False)
   for dy in(-.52,.52):self.beam('wood',(x,y+dy,0),(x,y+dy,1.86),.048,.04,10)
   self.beam('wood',(x,y-.52,1.84),(x,y+.52,1.84),.07,n=10)
   self.pot('tile',x+.75,y+.23,0,.18,.18,.35)
   self.rock('stone',-2.45,-1.95,.21,.16,.095)
 def build(self):self.build_scene(self.data);self.staged()
def setup_scene(data,m,plan):
 sc=bpy.context.scene;key=data['place_sheet_id'];time=plan['time'];night=False;late='later' in time;afternoon='afternoon' in time;noon='noon' in time
 sc.world=bpy.data.worlds.new('Occurrence sky');sc.world.use_nodes=True;n=sc.world.node_tree.nodes;l=sc.world.node_tree.links;n.clear()
 out=n.new('ShaderNodeOutputWorld');tex=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');l.new(tex.outputs['Normal'],sep.inputs[0]);mp=n.new('ShaderNodeMapRange');mp.inputs['From Min'].default_value=-.1;mp.inputs['From Max'].default_value=.85;l.new(sep.outputs['Z'],mp.inputs['Value'])
 r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=col('#dfcca6' if late or 'morning' in time else '#c0d8e7');r.color_ramp.elements[1].color=col('#7297c6');l.new(mp.outputs['Result'],r.inputs['Fac'])
 bg=n.new('ShaderNodeBackground');l.new(r.outputs['Color'],bg.inputs['Color']);bg.inputs['Strength'].default_value=1.0
 amb=n.new('ShaderNodeBackground');amb.inputs['Color'].default_value=(.48,.58,.72,1);amb.inputs['Strength'].default_value=.42
 path=n.new('ShaderNodeLightPath');mix=n.new('ShaderNodeMixShader');l.new(path.outputs['Is Camera Ray'],mix.inputs[0]);l.new(amb.outputs[0],mix.inputs[1]);l.new(bg.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],out.inputs[0])
 # Purposeful time-specific motivated light. Use low side warm morning key, broad neutral afternoon,
 # warm late exit key and high midday sun contrast. Clear focal plane, no post-processing effects.
 sunloc=(-5,-5,5 if 'morning' in time else 9 if noon else 6.2 if afternoon else 4)
 sun=light('Scene-specific warm sun','SUN',sunloc,2.25 if noon else 1.85,(1,.92,.78) if noon else (1,.82,.58) if 'morning' in time or late else (1,.87,.67),(0,1,0),math.radians(11))
 light('Cool open sky area','AREA',(5,-4,5.5),155,(.68,.80,1),(0,.5,.6),6.2)
 light('Soft reflected key fill','AREA',(-4,2,3),68,(1,.90,.72),(0,0,.8),4.5)
 for x,y,z,e in m.lamps:light('Local practical','POINT',(x,y,z),e,(1,.44,.12),size=.23)
 loc,target,lens=plan['camera'];cam=bpy.data.objects.new('Occurrence hero perspective',bpy.data.cameras.new('Occurrence hero perspective'));bpy.context.collection.objects.link(cam);cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;sc.camera=cam
 sc.view_settings.view_transform='AgX'
 try:sc.view_settings.look='AgX - Medium High Contrast'
 except:pass
 sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=int(os.environ.get('CZ_SAMPLES','16'));sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE';sc.cycles.adaptive_threshold=.065;sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=2
 sc.render.threads_mode='FIXED';sc.render.threads=int(os.environ.get('CZ_THREADS','2'));sc.render.resolution_x=int(os.environ.get('CZ_X','768'));sc.render.resolution_y=int(os.environ.get('CZ_Y','480'));sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
 return sc
def render(key):
 p=M/(key+'_Place.json');data=json.loads(p.read_text());assert data['place_sheet_id']==key and not data.get('native_source')
 q=OUT/key;q.mkdir(parents=True,exist_ok=True);st=time.monotonic();clear();m=Occurrence(data);m.build();m.emit();sc=setup_scene(data,m,PLANS[key]);sc.render.filepath=str(q/'Hero.png')
 m.export_preview_mesh(q/'ThreeMesh.json',data);mesh=json.loads((q/'ThreeMesh.json').read_text());mesh['status']='EXACT_OCCURRENCE_CINEMATIC_DRAFT_UNAPPROVED';(q/'ThreeMesh.json').write_text(json.dumps(mesh,separators=(',',':')))
 bpy.ops.wm.save_as_mainfile(filepath=str(q/'Occurrence.blend'),compress=True);bpy.ops.render.render(write_still=True)
 # Exact plan metadata unchanged. Record actual feature groups geometry bounding boxes and associated proposed supports.
 bounds={}
 for k,(v,fs) in m.d.items():
  if k.startswith('P'):
   f=k.split(' ')[0];s=bounds.setdefault(f,[[],[],[]])
   for vert in v:
    for i,x in enumerate(vert):s[i].append(x)
 qa={'occurrence_id':key,'layout_family':data['layout_family'],'canonical_location':data['canonical_location'],'canonical_source_sha256':data['canonical_source_sha256'],'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'renderer_sha256':hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),'base_family_renderer_sha256':hashlib.sha256((B/'source/render_family.py').read_bytes()).hexdigest(),'exact_layout_features':data['layout']['features'],'actual_feature_mesh_bounds':{k:[[min(a),max(a)] for a in v] for k,v in bounds.items()},'canonical_action_beats':data['canonical_action_beats'],'canonical_props':data['canonical_landmark_and_prop_mentions'],'scene_specific_director_proposal':PLANS[key],'physical_set_identity_status':data['physical_set_identity_status'],'time_is_proposal':'proposed' in PLANS[key]['time'],'visual_correction':'Repositioned grass or food-sharing stone clear of exact P03 frontage mesh; adjusted camera to show actual focal objects.' if key in ('E003_S1','E003_S3') else 'Widened actual arrival view so story-mentioned well and clear lane visible.','actual_render_sha256':hashlib.sha256((q/'Hero.png').read_bytes()).hexdigest(),'vertices':sum(len(v) for v,f in m.d.values()),'render_seconds':round(time.monotonic()-st,2),'state':'EXACT_OCCURRENCE_CINEMATIC_DRAFT_UNAPPROVED','visual_approval':False,'storyboard_allowed':False}
 (q/'QA.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2));print('OCCURRENCE_RENDERED',key,qa['vertices'],qa['render_seconds'],flush=True)
if __name__=='__main__':
 keys=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else KEYS
 for key in keys:
  try:render(key)
  except Exception as exc:
   import traceback;print('OCCURRENCE_FAILED',key,repr(exc),flush=True);traceback.print_exc()
