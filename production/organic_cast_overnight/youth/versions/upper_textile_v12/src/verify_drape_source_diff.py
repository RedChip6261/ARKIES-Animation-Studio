"""Compare newly corrected native neutral geometry to exact preserved pre-fit
candidate: only the physically selected upper drape should move. All other
character topology, color, anatomical identity and tucked lower ends remain
exactly unchanged. Requires explicit preserved baseline directory."""
import numpy as np,json,os,sys,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1];base=Path(os.environ['CAST_BASELINE_ROOT'])
roles=sys.argv[1:]
for role in roles:
 a=base/role;b=root/'output'/role
 ra=json.load(open(a/'native.json'));rb=json.load(open(b/'native.json'));qa=np.load(a/'native_eval.npz');qb=np.load(b/'native_eval.npz')
 assert ra['geometrySHA']==rb['geometrySHA'] and np.array_equal(qa['tri'],qb['tri']) and np.array_equal(qa['c'],qb['c'])
 ds=np.linalg.norm(qa['p']-qb['p'],axis=1);changed={};lowmax=0;drapename='Wardrobe • continuous shoulder and rear fabric'
 for n,k,m,*_ in ra['sections']:
  d=ds[k:k+m];v=int(np.sum(d>1.e-6))
  if v:changed[n]={'changed_vertices':v,'max_m':float(d.max())}
  if n==drapename:
   low=qa['p'][k:k+m,2]<=ra['garment']['waist']+.040
   lowmax=float(d[low].max(initial=0))
 assert all(n==drapename for n in changed) and lowmax<1.e-7
 proof={'role':role,'raw_source_geometry_sha_exact':ra['geometrySHA'],'raw_source_sha_match':True,'native_triangles_exact':True,'native_vertex_colors_exact':True,'changed_sections':changed,'waist_tuck_max_displacement_m':lowmax,'all_non_drape_vertices_exact':True,'old_native_eval_sha':hashlib.sha256(qa['p'].tobytes()+qa['tri'].tobytes()+qa['c'].tobytes()).hexdigest(),'corrected_native_eval_sha':hashlib.sha256(qb['p'].tobytes()+qb['tri'].tobytes()+qb['c'].tobytes()).hexdigest()}
 (b/'drape_source_diff_qa.json').write_text(json.dumps(proof,indent=2));print(role,changed,'waist unchanged',lowmax)
