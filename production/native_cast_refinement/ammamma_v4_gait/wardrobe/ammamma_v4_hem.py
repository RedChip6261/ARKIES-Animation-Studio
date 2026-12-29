"""Maintain native V4 gold hem on corrected actual lower surface."""
import bpy,numpy as np,sys,pathlib,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from contact_helpers import geom,tree,selfpairs,proj
a=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(a[0]);s=bpy.context.scene
get=lambda k:next(o for o in s.objects if o.type=='MESH'and o.name.startswith(k))
body,lower,hem,pallu,upper=get('01 •'),get('032 •'),get('034 •'),get('031 •'),get('02 •')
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
for f in map(int,a[1].split(',')):
 s.frame_set(f);bpy.context.view_layer.update()
 V,F,E=geom(lower);H,HF,HE=geom(hem);B,BF,_=geom(body);P,PF,_=geom(pallu);U,UF,_=geom(upper);bt=tree(B,BF)
 Q=np.load(out.parent/('skirt_full_qa_f%03d.npz'%f))['lower'].astype(float)
 HH=transport(V,Q,F,H)
 old=[len(tree(H,HF).overlap(bt)),len(tree(V,F).overlap(tree(P,PF))),len(tree(V,F).overlap(tree(U,UF)))]
 pairs=set(tree(HH,HF).overlap(bt))
 for _ in range(10):
  if not pairs:break
  HH=proj(HH,HF,HE,bt,pairs,clear=.0015,spread=2);pairs=set(tree(HH,HF).overlap(bt))
 new=[len(pairs),len(tree(Q,F).overlap(tree(P,PF))),len(tree(Q,F).overlap(tree(U,UF)))]
 r={'frame':f,'old':old,'new':new,'order':['hem/body','skirt/pallu','skirt/choli'],'hem_max_move_mm':float(np.linalg.norm(HH-H,axis=1).max()*1000)}
 print(r,flush=True);rows.append(r);np.savez_compressed(out.parent/(out.stem+f'_f{f:03}.npz'),hem=HH.astype('f'))
out.write_text(json.dumps({'frames':rows},indent=2))
