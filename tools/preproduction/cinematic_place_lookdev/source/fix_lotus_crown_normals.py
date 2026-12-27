"""Resolve persistent repeated black crown rings: repair actual closed petal face orientation and remove self-pinching bevel."""
import bpy,bmesh,json,hashlib,pathlib
B=pathlib.Path(__file__).resolve().parents[1];R=B/'families/lotus_court';s=bpy.context.scene;qa=json.loads((R/'QA.json').read_text());meshdata=json.loads((R/'ThreeMesh.json').read_text());changed=0
for fid in ('P02','P03','P04','P05','P06'):
 prefix=fid+' Lotus carved central inlay'
 for ob in list(s.objects):
  if ob.name.startswith(prefix):bpy.data.objects.remove(ob,do_unlink=True)
 meshdata['meshes']=[g for g in meshdata['meshes'] if not g['group'].startswith(prefix)]
 ob=next(o for o in s.objects if o.name.startswith(fid+' Sculpted continuous lotus petal crown'))
 for mod in list(ob.modifiers):
  if mod.type=='BEVEL':ob.modifiers.remove(mod)
 bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free();ob.data.update()
 for p in ob.data.polygons:p.use_smooth=True
 # Exact new triangle winding from corrected Blender mesh.
 vv=[tuple(ob.matrix_world@v.co) for v in ob.data.vertices];tri=[]
 for p in ob.data.polygons:
  vs=tuple(p.vertices)
  for j in range(1,len(vs)-1):tri.extend((vs[0],vs[j],vs[j+1]))
 g=next(g for g in meshdata['meshes'] if g['group'].startswith(fid+' Sculpted continuous lotus petal crown'))
 g['vertices_mm']=[round(q*1000) for xyz in vv for q in xyz];g['indices']=tri;changed+=1
assert changed==5
(R/'ThreeMesh.json').write_text(json.dumps(meshdata,separators=(',',':')));s.render.filepath=str(R/'Hero.png');s.cycles.samples=8;s.cycles.use_denoising=True;bpy.ops.render.render(write_still=True)
qa['actual_render_sha256']=hashlib.sha256((R/'Hero.png').read_bytes()).hexdigest();qa['vertices']=sum(len(m['vertices_mm'])//3 for m in meshdata['meshes']);qa['prior_correction_script_sha256']=qa.get('correction_script_sha256');qa['correction_script_sha256']=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest();qa['correction']+=' Prior surface-matched inlay alone failed visual inspection; repeated artifact traced to closed crown face normal inconsistency and bevel pinching. Recalculated actual connected crown face winding for 5 petals, removed problematic bevel and center inlay. Outer inlay retained. Actual diagnostic to verify.'
(R/'QA.json').write_text(json.dumps(qa,indent=2));s.render.filepath='//Hero.png';bpy.ops.wm.save_as_mainfile(filepath=str(R/'Family.blend'),compress=True);print('LOTUS_CROWN_NORMAL_FIX',changed,flush=True)
