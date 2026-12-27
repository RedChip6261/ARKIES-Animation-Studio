"""Read-only exact native geometry rest audit. Counts raw section intersections;
visible clipping or deliberate contacts are not silently treated as equivalent.
"""
import numpy as np,json,pathlib,sys
from mathutils.bvhtree import BVHTree
role=sys.argv[sys.argv.index('--')+1];R=pathlib.Path(__file__).resolve().parents[1];o=R/'output'/role;g=np.load(o/'geometry.npz');rec=json.load(open(o/'native.json'));P=g['p'];F=rec['polygons'];parts={s[0]:(s[1],s[2])for s in rec['sections']};trees={};sets={};faces={}
for k,(a,n) in parts.items():
 ff=[[i-a for i in f]for f in F if a<=f[0]<a+n and min(f)>=a and max(f)<a+n]
 if not ff:continue
 trees[k]=BVHTree.FromPolygons(P[a:a+n].tolist(),ff,all_triangles=False,epsilon=0);sets[k]=list(map(set,ff));faces[k]=ff
body=next(k for k in parts if 'integrated CC0 body' in k or 'continuous organic remeshed' in k);ward=[k for k in parts if 'Wardrobe' in k or 'scroll case' in k or k.startswith('Vishakha •')];r={};selfs={}
for k in [body]+ward:
 t=trees[k];s=sets[k];selfs[k]=len([(i,j)for i,j in t.overlap(t)if i<j and not s[i]&s[j]])
for i,k in enumerate([body]+ward):
 for l in ([body]+ward)[i+1:]:
  r[k+' ↔ '+l]=len(trees[k].overlap(trees[l]))
# Face/hair surface pieces intentionally touch or overlap their fitted scalp;
# separately reported for diagnostic purposes, never hidden as verified collision-free.
hair_face={k:len(trees[body].overlap(t))for k,t in trees.items()if k not in [body]+ward}
rep={'role':role,'geometry_sha':rec['geometrySHA'],'body_and_wardrobe_self_nonadjacent':selfs,'body_and_wardrobe_raw_cross_pairs':r,'other_insert_contacts_raw':hair_face,'body_to_wardrobe_pairs':sum(v for k,v in r.items()if k.startswith(body+' ↔ ')),'scope':'Static exact source mesh. All raw cross-pairs reported; deliberate layered seam contacts and true visible penetration must be examined independently. No dynamic approval.'};json.dump(rep,open(o/'full_static_QA.json','w'),indent=2);print(role,'body/wardrobe',rep['body_to_wardrobe_pairs'],'self',selfs,'pair counts',r,flush=True)
