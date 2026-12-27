import json,numpy as np,pathlib,sys
from mathutils.bvhtree import BVHTree
R=pathlib.Path(__file__).resolve().parents[1];o=R/'output'/sys.argv[sys.argv.index('--')+1];r=json.load(open(o/'native.json'));p=np.load(o/'geometry.npz')['p'];q=np.load(o/'reach_diagnostic_frames.npz')['p'];out={}
for name,a,n,*_ in r['sections']:
 if not ('integrated CC0' in name or 'fitted choli' in name):continue
 fs=[[i-a for i in f]for f in r['polygons']if min(f)>=a and max(f)<a+n];sets=list(map(set,fs));pairs=[]
 for fr in [17,19,23,25,29,31]:
  xx=q[fr,a:a+n];tree=BVHTree.FromPolygons(xx.tolist(),fs,all_triangles=False,epsilon=0)
  collisions=[(i,j)for i,j in tree.overlap(tree)if i<j and not sets[i]&sets[j]]
  for i,j in collisions:
   aa=np.asarray(fs[i]);bb=np.asarray(fs[j]);pairs.append({'frame':fr+1,'faces':[i,j],'vertices':[aa.tolist(),bb.tolist()],'rest_centroids':[p[a+aa].mean(0).tolist(),p[a+bb].mean(0).tolist()],'posed_centroids':[xx[aa].mean(0).tolist(),xx[bb].mean(0).tolist()]})
 out[name]=pairs
print(json.dumps(out,indent=2));json.dump(out,open(o/'reach_residual_locations.json','w'),indent=2)
