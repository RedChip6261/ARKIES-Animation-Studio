"""Remove visible black artifact from coplanar lotus inlay strips; reconstruct from actual evaluated petal surface."""
import bpy,json,pathlib,hashlib,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
B=pathlib.Path(__file__).resolve().parents[1];R=B/'families/lotus_court';s=bpy.context.scene;qa=json.loads((R/'QA.json').read_text());meshdata=json.loads((R/'ThreeMesh.json').read_text());d=json.loads((B.parent/'places_recovery/generated/metadata'/(qa['representative_occurrence']+'_Place.json')).read_text());features={f['id']:f for f in d['layout']['features']}
deps=bpy.context.evaluated_depsgraph_get();mat=bpy.data.materials.get('Place PBR | petal_edge')
for fid in ('P02','P03','P04','P05','P06'):
 prefix=fid+' Lotus carved central inlay'
 for o in list(s.objects):
  if o.name.startswith(prefix):bpy.data.objects.remove(o,do_unlink=True)
 meshdata['meshes']=[g for g in meshdata['meshes'] if not g['group'].startswith(prefix)]
 q=features[fid];xx=q['x']+q['w']/2-6;yy=4-q['y']-q['h']/2;t=math.atan2(yy,xx) if fid!='P02' else math.pi/2
 obj=next(o for o in s.objects if o.name.startswith(fid+' Sculpted continuous lotus petal crown'));ev=obj.evaluated_get(deps);me=ev.to_mesh();vs=[ev.matrix_world@v.co for v in me.vertices];polys=[tuple(p.vertices) for p in me.polygons];bvh=BVHTree.FromPolygons(vs,polys);v=[];valid=0
 for j in range(43):
  u=-.74+1.48*j/42;px=xx+u*q['w']*.46*math.cos(t);py=yy+u*q['w']*.46*math.sin(t);row=[]
  for side in (-1,1):
   x=px-side*.009*math.sin(t);y=py+side*.009*math.cos(t);hit,norm,idx,dist=bvh.ray_cast(Vector((x,y,3)),Vector((0,0,-1)),5)
   if hit is not None:row.append((x,y,hit.z+.006))
  if len(row)==2:v.extend(row);valid+=1
 ev.to_mesh_clear()
 assert valid==43,(fid,valid)
 fs=[(2*j,2*j+2,2*j+3,2*j+1) for j in range(valid-1)]
 k=prefix+' | petal_edge';me=bpy.data.meshes.new(k);me.from_pydata(v,[],fs);me.update();o=bpy.data.objects.new(k,me);bpy.context.collection.objects.link(o);me.materials.append(mat)
 tri=[]
 for p in fs:tri.extend((p[0],p[1],p[2],p[0],p[2],p[3]))
 meshdata['meshes'].append({'group':k,'material':'petal_edge','color':[round(x,4) for x in mat.diffuse_color[:3]],'vertices_mm':[round(q*1000) for xyz in v for q in xyz],'indices':tri})
(R/'ThreeMesh.json').write_text(json.dumps(meshdata,separators=(',',':')));s.render.filepath=str(R/'Hero.png');s.cycles.samples=8;s.cycles.use_denoising=True;bpy.ops.render.render(write_still=True)
qa['actual_render_sha256']=hashlib.sha256((R/'Hero.png').read_bytes()).hexdigest();qa['vertices']=sum(len(m['vertices_mm'])//3 for m in meshdata['meshes']);qa['prior_correction_script_sha256']=qa.get('correction_script_sha256');qa['correction_script_sha256']=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest();qa['correction']+=' Actual visible dark center inlay intersection repaired by placing 430 strip vertices on exact evaluated petal BVH raycast surface +6 mm. Render inspection required.'
(R/'QA.json').write_text(json.dumps(qa,indent=2));s.render.filepath='//Hero.png';bpy.ops.wm.save_as_mainfile(filepath=str(R/'Family.blend'),compress=True);print('LOTUS_INLAY_CONTACT_FIX 430 exact surface ray hits',flush=True)
