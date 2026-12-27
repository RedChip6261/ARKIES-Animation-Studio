"""Repair real BVH-detected noticeboard/frontage overlap on exact E001_S3 occurrence draft."""
import bpy,json,pathlib,hashlib
B=pathlib.Path(__file__).resolve().parents[2]/'occurrence_priority';R=B/'renders/E001_S3';q=json.loads((R/'QA.json').read_text());mesh=json.loads((R/'ThreeMesh.json').read_text());s=bpy.context.scene;n=0
for o in s.objects:
 if o.type=='MESH' and o.name.startswith('DRESSING | E001_S3 | ') and o.name.split(' | ')[-1] in ('wood','wood_hi','paper'):
  o.location.x+=.36;n+=1
for g in mesh['meshes']:
 if g['group'].startswith('DRESSING | E001_S3 | ') and g['material'] in ('wood','wood_hi','paper'):g['vertices_mm']=[x+360 if i%3==0 else x for i,x in enumerate(g['vertices_mm'])]
assert n==3,n
(R/'ThreeMesh.json').write_text(json.dumps(mesh,separators=(',',':')));s.render.filepath=str(R/'Hero.png');bpy.ops.render.render(write_still=True)
q['prior_actual_render_sha256']=q['actual_render_sha256'];q['actual_render_sha256']=hashlib.sha256((R/'Hero.png').read_bytes()).hexdigest();q['correction_script_sha256']=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest();q['visual_correction']='Actual native evaluated BVH found noticeboard wood/blank papers intersecting P02 house facade. Shifted all board/post/paper geometry +0.36m within exact adjacent veranda footprint, leaving all authored feature geometry and other props unchanged. Rerender and BVH recheck required.';(R/'QA.json').write_text(json.dumps(q,ensure_ascii=False,indent=2));s.render.filepath='//Hero.png';bpy.ops.wm.save_as_mainfile(filepath=str(R/'Occurrence.blend'),compress=True);print('NOTICEBOARD_CLEARANCE_FIX',n,flush=True)
