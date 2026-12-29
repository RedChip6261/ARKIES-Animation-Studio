"""Transport exact gold hem of native tunic, independently audit body and pants."""
import bpy,numpy as np,sys,pathlib,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from contact_helpers import geom,tree,proj
a=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(a[0]);s=bpy.context.scene
get=lambda k:next(o for o in s.objects if o.type=='MESH'and k in o.name.lower()and not o.hide_render)
body=next(o for o in s.objects if o.type=='MESH'and ('connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower())))
tunic=get('flared continuous woven tunic');pants=get('physically separated leg fabric');hem=get('hem woven border')
def transport(V,Q,F,H):
 tris=[]
 for f in F:
  tris.extend((f[0],f[i],f[i+1])for i in range(1,len(f)-1))
 t=BVHTree.FromPolygons(V.tolist(),tris,all_triangles=True);Hd=H.copy()
 for i,p in enumerate(H):
  loc,n,idx,dist=t.find_nearest(Vector(p));a,b,c=tris[idx];A,B,C=V[[a,b,c]];v0=B-A;v1=C-A;v2=np.array(loc)-A;d00=v0@v0;d01=v0@v1;d11=v1@v1;d20=v2@v0;d21=v2@v1;den=d00*d11-d01*d01
  if abs(den)<1e-14:continue
  wb=np.clip((d11*d20-d01*d21)/den,0,1);wc=np.clip((d00*d21-d01*d20)/den,0,1);wa=max(0,1-wb-wc);ww=np.array([wa,wb,wc]);ww/=max(ww.sum(),1e-8)
  Hd[i]+=ww@(Q[[a,b,c]]-V[[a,b,c]])
 return Hd
rows=[]
for fr in range(1,50):
 s.frame_set(fr);bpy.context.view_layer.update();T,TF,_=geom(tunic);P,PF,_=geom(pants);H,HF,HE=geom(hem);B,BF,_=geom(body);d=np.load(out.parent/(f'layer_qa_f{fr:03}.npz'));Q=d['layer_1'];V=d['layer_0'];bt=tree(B,BF);pt=tree(V,PF);HH=transport(T,Q,TF,H)
 def check(W):
  t=tree(W,HF);p=[set(t.overlap(bt)),set(t.overlap(pt))];return p
 before=[len(x)for x in check(H)];p=check(HH);best=(sum(map(len,p)),HH.copy(),[len(x)for x in p])
 for i in range(12):
  if not sum(map(len,p)):break
  for T0,pp in zip((bt,pt),p):
   if pp:HH=proj(HH,HF,HE,T0,pp,clear=.002,spread=2)
  p=check(HH);n=sum(map(len,p))
  if n<best[0]:best=(n,HH.copy(),[len(x)for x in p])
 _,HH,after=best;row={'frame':fr,'before':before,'after':after,'max_move_mm':float(np.linalg.norm(HH-H,axis=1).max()*1000)};rows.append(row);print(row,flush=True);np.savez_compressed(out.parent/(out.stem+f'_f{fr:03}.npz'),hem=HH.astype('f'))
out.write_text(json.dumps({'frames':rows},indent=2))
