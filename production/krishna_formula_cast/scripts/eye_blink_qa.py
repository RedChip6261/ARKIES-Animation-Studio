import os
import bpy,numpy as np,pathlib,json,hashlib
D=pathlib.Path(os.environ.get('ARKIES_FORMULA_WORKDIR',str(pathlib.Path.cwd())));O=D/'eye_formula_trials';R=D/'eye_results';reports={}
for p in sorted(O.glob('*_formula_final.blend')):
 r=p.name.split('_formula_final')[0];bpy.ops.wm.open_mainfile(filepath=str(p));s=bpy.context.scene;arm=next((x for x in s.objects if x.type=='ARMATURE'),None);eyes=[x for x in s.objects if x.name.startswith('Sunforge • source fitted eye paint')];lids=[x for x in s.objects if x.name.startswith(('Sunforge • source fitted upper lash','Sunforge • source fitted lower lid'))];
 if len(eyes)!=2 or len(lids)!=4 or not arm or 'facial_blink' not in arm:reports[r]={'status':'FAIL missing native eye or lid driver'};continue
 data={}
 for v in [0,.5,1]:
  arm['facial_blink']=v;arm.update_tag();bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();d={}
  for o in eyes:
   q=np.array([p.co[:] for p in o.evaluated_get(dg).data.vertices],dtype='f').reshape(41,15,3);span=np.linalg.norm(q[:,0]-q[:,-1],axis=1);d[o.name]={'median_aperture_mm':float(np.median(span[8:33])*1000),'max_aperture_mm':float(np.max(span)*1000),'finite':bool(np.isfinite(q).all())}
  for o in lids:
   q=np.array([p.co[:] for p in o.evaluated_get(dg).data.vertices],dtype='f');d[o.name]={'finite':bool(np.isfinite(q).all()),'positions':q.tolist() if v in (0,1) else []}
  data[str(v)]=d
 arm['facial_blink']=0.;arm.update_tag();results=[]
 for o in eyes:
  a=data['0'][o.name]['median_aperture_mm'];b=data['1'][o.name]['median_aperture_mm'];results.append({'eye':o.name,'open_mm':a,'closed_mm':b,'closure_pct':100*(1-b/max(1e-6,a)), 'finite':all(data[str(v)][o.name]['finite'] for v in [0,.5,1])})
 l=[]
 for o in lids:
  a=np.array(data['0'][o.name]['positions']);b=np.array(data['1'][o.name]['positions']);l.append({'lid':o.name,'max_motion_mm':float(np.linalg.norm(a-b,axis=1).max()*1000),'finite':all(data[str(v)][o.name]['finite'] for v in [0,.5,1])})
 passed=all(q['closure_pct']>94 and q['finite'] for q in results) and all(x['max_motion_mm']>.1 and x['finite'] for x in l);reports[r]={'status':'PASS' if passed else 'FAIL','eye':results,'lids':l,'scope':'Actual native evaluated open / half / closed blink driver geometry and fixed topology only; no full facial action/lip sync/body motion approval','sha256':hashlib.sha256(p.read_bytes()).hexdigest()};print(r,reports[r]['status'],[(round(x['open_mm'],2),round(x['closed_mm'],2),round(x['closure_pct'],2))for x in results],flush=True)
json.dump(reports,open(R/'eye_blink_QA.json','w'),indent=2)
