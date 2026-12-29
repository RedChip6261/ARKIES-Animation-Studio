#!/usr/bin/env python3
from pathlib import Path
import sys,json,hashlib,subprocess,concurrent.futures,os
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
M=ROOT/'production/krishna_formula_cast/wardrobe_review_v3/manifest.json'
BASE=M.parent
allrows=json.load(open(M))['roles']; shard=int(sys.argv[1]);out=Path(sys.argv[2]).resolve();blender=sys.argv[3];out.mkdir(parents=True,exist_ok=True)
rows=[r for i,r in enumerate(allrows)if i%4==shard and (len(sys.argv)<5 or r['role'] in sys.argv[4].split(','))]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
rbin=out/'renderer';subprocess.run(['g++','-std=c++20','-O3',str(P/'cel_render_refined.cpp'),'-o',str(rbin)],check=True)
sari={'ila','mother','sister','family_a','family_c'}
def run(r):
 role=r['role'];d=out/role;d.mkdir(exist_ok=True);src=BASE/r['native_file'];assert sha(src)==r['native_sha256']
 if role=='chinni':
  # No clothes, never pretend animal has garment fixes.
  target=src; report={'role':role,'source_sha256':sha(src),'source_unchanged':True,'scope':'no garments, preserved creature geometry for later character grooming review','geometry_changed':False}
 else:
  target=d/(role+'_wardrobe_refined.blend');script=P/('sari_grid_refine.py' if role in sari else 'garment_relax.py')
  cmd=[blender,'-b',str(src),'-t','1','-P',str(script),'--',str(target)]+([] if role in sari else [role])
  p=subprocess.run(cmd,capture_output=True,text=True);(d/'refine.log').write_text(p.stdout+'\n'+p.stderr)
  assert p.returncode==0 and target.exists() and target.with_suffix('.json').exists(),role+' actual refinement failed: '+(p.stderr+p.stdout)[-1200:]
  report=json.load(open(target.with_suffix('.json')));assert report['source_sha256']==r['native_sha256'] and report['derived_sha256']==sha(target)
  assert report.get('new_core_intersection_pairs',report.get('new_intersection_pairs'))==0
 # Independently reopen saved native file, export actual evaluated geometry and pigment.
 mesh=d/'actual.bin';p=subprocess.run([blender,'-b',str(target),'-t','1','-P',str(ROOT/'production/cpp_cast_lookdev/export_mesh.py'),'--',str(mesh)],capture_output=True,text=True)
 (d/'export.log').write_text(p.stdout+'\n'+p.stderr)
 assert p.returncode==0 and mesh.exists() and mesh.with_suffix('.json').exists(),role+' verification export failed: '+(p.stderr+p.stdout)[-1200:]
 fact=json.load(open(mesh.with_suffix('.json')));assert fact['source_sha256']==sha(target)
 if role!='chinni':assert not fact.get('repaired_material_bindings'),role+' has unresolved native pigments'
 im=[]; hashes={}
 for name,angle,mode in [('front',0,'full'),('three_quarter',45,'full'),('side',90,'full'),('back',180,'full'),('portrait',15,'portrait')]:
  f=d/(name+'.ppm');subprocess.run([str(rbin),str(mesh),str(angle),str(f),mode],check=True);a=Image.open(f).convert('RGB');hashes[name]=hashlib.sha256(a.tobytes()).hexdigest();a.save(d/(name+'.jpg'),quality=93);im.append(a);f.unlink()
 assert len(set(hashes.values()))==5
 sheet=Image.new('RGB',(2100,760),(25,27,35));draw=ImageDraw.Draw(sheet);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',29)
 draw.text((20,12),role.upper()+' | NATIVE CLOTH REFINEMENT TEST',font=font,fill='white')
 draw.text((20,54),'QA candidate only • Original native source preserved • No production approval',fill='white')
 for i,a in enumerate(im):sheet.paste(a,(420*i,83))
 sheet.save(d/(role+'_sheet.jpg'),quality=91)
 report.update({'role':role,'reopened_actual_native_sha256':fact['source_sha256'],'rendered_triangles':fact['triangles'],'view_pixel_hashes':hashes,'view_count':5})
 (d/'qa.json').write_text(json.dumps(report,indent=2));mesh.unlink();assert sha(src)==r['native_sha256']
 print('PASS',role, report.get('new_core_intersection_pairs',report.get('new_intersection_pairs','no garment')),flush=True)
 return report
ok=[];failed=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=2)as ex:
 jobs={ex.submit(run,r):r['role']for r in rows}
 for j in concurrent.futures.as_completed(jobs):
  try:ok.append(j.result())
  except Exception as e:failed.append({'role':jobs[j],'error':str(e)}); print('FAIL',jobs[j],e,flush=True)
(out/'summary.json').write_text(json.dumps({'shard':shard,'expected':len(rows),'success':len(ok),'failed':failed,'roles':ok},indent=2))
if failed:sys.exit(1)
