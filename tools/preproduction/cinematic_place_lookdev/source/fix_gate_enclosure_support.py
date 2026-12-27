"""Correct actual second-pass unsupported roof sides and front coplanar overlap on two gate candidates."""
import bpy,json,hashlib,pathlib,sys
from mathutils import Vector
B=pathlib.Path(__file__).resolve().parents[1];fam=sys.argv[sys.argv.index('--')+1];assert fam in ('inner_gate','final_hall');R=B/'families'/fam;qa=json.loads((R/'QA.json').read_text());s=bpy.context.scene;meshdata=json.loads((R/'ThreeMesh.json').read_text());meta=json.loads((B.parent/'places_recovery/generated/metadata'/(qa['representative_occurrence']+'_Place.json')).read_text());f={i['id']:i for i in meta['layout']['features']};floor=f['P01'];x1=floor['x']-6;x2=x1+floor['w'];y2=4-floor['y'];y1=y2-floor['h'];cy=(y1+y2)/2
mat=bpy.data.materials.get('Place PBR | dark');v=[];fs=[]
def box(x,y,z,w,d,h):
 off=len(v);v.extend([(x+i*w/2,y+j*d/2,z+t*h) for t in (0,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]])
 fs.extend(tuple(i+off for i in p) for p in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
# Structural side walls close the actual deficient blue openings under roof side infill.
# Existing side band bottom z2.13. New walls connect continuously to it and floor.
for xx in (x1-.18,x2+.18):box(xx,cy,0,.46,y2-y1+.4,2.19)
# A great lintel with front posts structurally supports near vault edge visible from camera.
box((x1+x2)/2,y1,2.75,x2-x1+.72,.32,.28)
for xx in (x1-.06,x2+.06):box(xx,y1,0,.47,.48,2.77)
k='Stone gate enclosure load-bearing side masonry | dark';me=bpy.data.meshes.new(k);me.from_pydata(v,[],fs);me.update();o=bpy.data.objects.new(k,me);bpy.context.collection.objects.link(o);me.materials.append(mat);mod=o.modifiers.new('Weathered rock joins','BEVEL');mod.width=.009;mod.segments=2;tri=[]
for p in fs:tri.extend((p[0],p[1],p[2],p[0],p[2],p[3]))
meshdata['meshes'].append({'group':k,'material':'dark','color':[round(x,4) for x in mat.diffuse_color[:3]],'vertices_mm':[round(q*1000) for xyz in v for q in xyz],'indices':tri})
if fam=='inner_gate':
 # Entry route front wall shared exact plane with platform front, causing visible black stripe.
 # Shift entry slightly toward camera to make real lower stair with supported base and distinct face.
 for ob in s.objects:
  if ob.name.startswith('P07 Entry stairs'):ob.location.y-=.18
 for g in meshdata['meshes']:
  if g['group'].startswith('P07 Entry stairs'):g['vertices_mm']=[q-180 if i%3==1 else q for i,q in enumerate(g['vertices_mm'])]
# View camera level below front lintel; no cutaway exterior above roof.
cam=s.camera;cam.location.z=1.55;target=Vector((0,1.0,1.10));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=39;qa['camera']={'location':list(cam.location),'target':list(target),'lens':cam.data.lens}
(R/'ThreeMesh.json').write_text(json.dumps(meshdata,separators=(',',':')));s.render.filepath=str(R/'Hero.png');s.cycles.samples=8;s.cycles.use_denoising=True;bpy.ops.render.render(write_still=True)
qa['actual_render_sha256']=hashlib.sha256((R/'Hero.png').read_bytes()).hexdigest();qa['vertices']=sum(len(m['vertices_mm'])//3 for m in meshdata['meshes']);qa['prior_correction_script_sha256']=qa.get('correction_script_sha256');qa['correction_script_sha256']=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest();qa['correction']+=' Visual second pass closed unsupported side roof openings with continuous structural wall, lintel and columns; inner gate entry step shifted 0.18m forward to remove shared coplanar face (draft placement documented).'
(R/'QA.json').write_text(json.dumps(qa,indent=2));s.render.filepath='//Hero.png';bpy.ops.wm.save_as_mainfile(filepath=str(R/'Family.blend'),compress=True);print('GATE_ENCLOSURE_FIX',fam,flush=True)
