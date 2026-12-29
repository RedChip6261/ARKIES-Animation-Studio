#!/usr/bin/env python3
"""Resume actual first-pass native artifacts, perform targeted waist/edging corrections.
Run on GitHub Actions source and publish edited Blender candidates and actual QA."""
import json,hashlib,pathlib,sys,subprocess,os,concurrent.futures
from PIL import Image,ImageDraw
P=pathlib.Path(__file__).resolve().parent;ROOT=P.parents[1];base=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);blender=sys.argv[3];out.mkdir(parents=True,exist_ok=True)
roles='attendant boy child competitor karthik karthik_follower messenger student traveller villager'.split()
trim={'messenger','karthik_follower','traveller','villager'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
renderer=out/'renderer';subprocess.run(['g++','-std=c++20','-O3',str(P/'cel_render_refined.cpp'),'-o',str(renderer)],check=True)
def invoke(cmd,log):
 r=subprocess.run(cmd,capture_output=True,text=True);log.write_text(r.stdout+'\n'+r.stderr);assert r.returncode==0,(r.stdout+r.stderr)[-1500:]
def run(role):
 d=out/role;d.mkdir(exist_ok=True)
 srcs=[]
 for f in base.glob('**/'+role+'/qa.json'):
  a=json.load(open(f));b=f.parent/(role+'_wardrobe_refined.blend')
  if b.exists() and a.get('derived_sha256')==sha(b):srcs.append((b,a))
 assert len(srcs)==1,(role,srcs);src,a=srcs[0]
 target=d/(role+'_waist.blend');invoke([blender,'-b',str(src),'-t','1','-P',str(P/'waist_ring_refit.py'),'--',str(target),role],d/'waist.log')
 r=json.load(open(target.with_suffix('.json')));assert r['source_sha256']==sha(src) and r['derived_sha256']==sha(target) and r['new_intersection_pairs']==0
 if role in trim:
  nxt=d/(role+'_trim.blend');invoke([blender,'-b',str(target),'-t','1','-P',str(P/'shoulder_trim_refit.py'),'--',str(nxt),role],d/'trim.log')
  g=json.load(open(nxt.with_suffix('.json')));assert g['source_sha256']==sha(target) and g['derived_sha256']==sha(nxt) and g['internal_intersections_after']==0
  target=nxt;r['trim_report']=g
 if role=='competitor':
  nxt=d/(role+'_badge.blend');invoke([blender,'-b',str(target),'-t','1','-P',str(P/'accessory_fit.py'),'--',str(nxt)],d/'badge.log')
  g=json.load(open(nxt.with_suffix('.json')));assert g['derived_sha256']==sha(nxt) and g['new_tunic_intersections']==0
  target=nxt;r['badge_report']=g
 # Native reopen proof and actual 5 camera images.
 mesh=d/'actual.bin';invoke([blender,'-b',str(target),'-t','1','-P',str(ROOT/'production/cpp_cast_lookdev/export_mesh.py'),'--',str(mesh)],d/'export.log')
 f=json.load(open(mesh.with_suffix('.json')));assert f['source_sha256']==sha(target) and not f.get('repaired_material_bindings')
 views={}
 for key,ang,mode in [('front',0,'full'),('three_quarter',45,'full'),('side',90,'full'),('back',180,'full'),('portrait',15,'portrait')]:
  pp=d/(key+'.ppm');subprocess.run([str(renderer),str(mesh),str(ang),str(pp),mode],check=True);im=Image.open(pp).convert('RGB');views[key]=hashlib.sha256(im.tobytes()).hexdigest();im.save(d/(key+'.jpg'),quality=93);pp.unlink()
 assert len(set(views.values()))==5
 mesh.unlink();r.update({'actual_native_file':target.name,'actual_native_sha256':sha(target),'reopen_verified':True,'view_pixel_hashes':views,'production_approval':False})
 (d/'detail_qa.json').write_text(json.dumps(r,indent=2));print('PASS',role,flush=True);return r
ok=[];fail=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=2)as ex:
 jobs={ex.submit(run,role):role for role in roles}
 for job in concurrent.futures.as_completed(jobs):
  try:ok.append(job.result())
  except Exception as e:fail.append({'role':jobs[job],'error':str(e)});print('FAIL',jobs[job],e,flush=True)
(out/'summary.json').write_text(json.dumps({'expected':10,'success':len(ok),'failed':fail,'roles':ok,'scope':'actual targeted native geometry QA only; not final'},indent=2))
if fail:sys.exit(1)
