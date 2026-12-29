import bpy,numpy as np,sys,pathlib,json,collections
from mathutils import Vector
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from contact_helpers import geom,tree,selfpairs
a=sys.argv[sys.argv.index('--')+1:];s=bpy.context.scene;body=next(o for o in s.objects if o.type=='MESH'and ('connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower())));pants,tunic,hem=[next(o for o in s.objects if o.get('coherent_role')==k)for k in ('layer_0','layer_1','hem')]
rows=[]
for f in map(int,a[1].split(',')):
 s.frame_set(f);bpy.context.view_layer.update();B,BF,BE=geom(body);bt=tree(B,BF)
 for ob in (pants,tunic):
  V,F,E=geom(ob);pp=set(tree(V,F).overlap(bt))
  if not pp:continue
  ids=sorted({x for i,j in pp for x in F[i]});bodyids=sorted({x for i,j in pp for x in BF[j]})
  r=V[ids];b=B[bodyids];signed=[];groups=collections.Counter()
  for i in ids:
   hit,n,j,dist=bt.find_nearest(Vector(V[i]));signed.append(float(np.dot(V[i]-np.array(hit),np.array(n))))
  gmap={g.index:g.name for g in body.vertex_groups}
  for i in bodyids:
   for g in body.data.vertices[i].groups:groups[gmap[g.group]]+=g.weight
  row={'frame':f,'cloth':ob.name,'pairs':len(pp),'cloth_bbox':[r.min(0).tolist(),r.max(0).tolist()],'body_bbox':[b.min(0).tolist(),b.max(0).tolist()],'signed_mm':(np.percentile(signed,[0,25,50,75,100])*1000).tolist(),'body_bone_weights':groups.most_common(8)};rows.append(row);print(row,flush=True)
pathlib.Path(a[0]).write_text(json.dumps(rows,indent=2))
