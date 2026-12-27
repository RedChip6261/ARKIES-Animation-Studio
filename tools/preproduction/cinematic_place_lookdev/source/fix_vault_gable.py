"""Close visible sky gaps observed in actual fortress-barrel-vault diagnostics.
Do not alter prior actor/prop geometry, only structural gable infill."""
import bpy,json,pathlib,hashlib,sys,math
from mathutils import Vector
B=pathlib.Path(__file__).resolve().parents[1];fam=sys.argv[sys.argv.index('--')+1];assert fam in ('fortress_prison','fortress_corridor','fortress_hidden');R=B/'families'/fam
qa=json.loads((R/'QA.json').read_text());s=bpy.context.scene;meshdata=json.loads((R/'ThreeMesh.json').read_text());meta=json.loads((B.parent/'places_recovery/generated/metadata'/(qa['representative_occurrence']+'_Place.json')).read_text());f={i['id']:i for i in meta['layout']['features']};floor=f['P01'];x1=floor['x']-6;x2=x1+floor['w'];y2=4-floor['y'];y1=y2-floor['h'];cx=(x1+x2)/2;cy=(y1+y2)/2;z=f['P02']['height']
mat=bpy.data.materials.get('Place PBR | dark') or bpy.data.materials.get('Place PBR | stone_dark')
v=[];fs=[]
def box(x,y,z,w,d,h):
 off=len(v);v.extend([(x+i*w/2,y+j*d/2,z+t*h) for t in (0,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]])
 fs.extend(tuple(i+off for i in p) for p in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
# Rear masonry gable sits inside rear wall thickness and behind the stone ribs; extends to
# actual maximum vault height to remove sky through arch. Side cap pieces overlap existing rocky wall tops.
box(cx,y2+.03,z-.34,x2-x1+.75,.38,1.30)
for xx in (x1-.15,x2+.15):box(xx,cy,z-.54,.38,y2-y1+.35,.73)
k='Connected masonry vault gable infill | dark';m=bpy.data.meshes.new(k);m.from_pydata(v,[],fs);m.update();o=bpy.data.objects.new(k,m);bpy.context.collection.objects.link(o);m.materials.append(mat)
mod=o.modifiers.new('Weathered junction edge','BEVEL');mod.width=.01;mod.segments=2
tri=[]
for p in fs:
 for j in range(1,len(p)-1):tri.extend((p[0],p[j],p[j+1]))
meshdata['meshes'].append({'group':k,'material':'dark','color':[round(x,4) for x in mat.diffuse_color[:3]],'vertices_mm':[round(q*1000) for xyz in v for q in xyz],'indices':tri})
(R/'ThreeMesh.json').write_text(json.dumps(meshdata,separators=(',',':')));s.render.filepath=str(R/'Hero.png');s.cycles.samples=8;s.cycles.use_denoising=True;bpy.ops.render.render(write_still=True)
qa['actual_render_sha256']=hashlib.sha256((R/'Hero.png').read_bytes()).hexdigest();qa['vertices']=sum(len(m['vertices_mm'])//3 for m in meshdata['meshes']);qa['prior_correction_script_sha256']=qa.get('correction_script_sha256');qa['correction_script_sha256']=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest();qa['correction']+=' Actual visual QA found blue sky gaps at back vault and uneven side joins. Repaired with connected gable infill and side cap masonry while preserving original positions.'
(R/'QA.json').write_text(json.dumps(qa,indent=2));s.render.filepath='//Hero.png';bpy.ops.wm.save_as_mainfile(filepath=str(R/'Family.blend'),compress=True);print('VAULT_GABLE_FIX',fam,flush=True)
