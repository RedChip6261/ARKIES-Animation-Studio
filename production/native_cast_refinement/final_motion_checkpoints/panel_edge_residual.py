import bpy,numpy as np,sys,pathlib,json,hashlib,math
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'))
from contact_helpers import geom,tree,selfpairs
a=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(a[0]);s=bpy.context.scene
body=next(o for o in s.objects if o.type=='MESH'and'integrated cc0 body'in o.name.lower());top=next(o for o in s.objects if o.type=='MESH'and'smoothly tailored collar and sleeves'in o.name.lower());tunic=next(o for o in s.objects if o.get('coherent_role')=='layer_1');panel=next(o for o in s.objects if o.get('coherent_role')=='supported_rear_panel')
angles=np.clip((np.arange(96)-38)/19,0,1)*math.pi;dirs=np.stack((np.zeros(96),-np.cos(angles),np.sin(angles)),1)
rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(panel);ts=[tree(q,fs)for o in (body,top,tunic)for q,fs,e in [geom(o)]]
 specs=[('panel',0,1728),('trim0',1728,2400),('trim1',2400,3072)];fs=[ [q for q in F if min(q)>=lo and max(q)<hi]for _,lo,hi in specs]
 def count(W):
  pp=[];cc=[]
  for ff in fs:
   T=tree(W,ff);p=[set(T.overlap(t))for t in ts]+[selfpairs(T,[set(q)for q in ff])];pp.append(p);cc.append(list(map(len,p)))
  return sum(sum(c)for c in cc),cc,pp
 W=V.copy();n,c,p=count(W);old=c;best=(n,W.copy(),c)
 for it in range(24):
  n,c,p=count(W)
  if n<best[0]:best=(n,W.copy(),c)
  if not n:break
  d=np.zeros((96,18,3))
  for j,(off,col) in enumerate(((1728,0),(2400,17)),1):
   mask=np.zeros(96)
   for pp in p[j][:3]:
    for x,y in pp:
     for i in fs[j][x]:mask[(i-off)//7]=1.
   for _ in range(3):mask[1:-1]=np.maximum(mask[1:-1],.65*np.maximum(mask[:-2],mask[2:]))
   dv=dirs*(mask*.0012)[:,None]
   for l in range(5):d[:,col+(l if col==0 else -l)]+=dv*(1-l/5)
   W[off:off+672]+=np.repeat(dv,7,axis=0)
  # if main cloth itself penetrates, broad small correction at involved woven stations.
  for pp in p[0][:3]:
   for x,y in pp:
    for i in fs[0][x]:
     row,col=divmod(i,18);d[row,col]+=dirs[row]*.00035
  W[:1728]+=d.reshape(-1,3)
 _,W,cnt=best
 k=panel.data.shape_keys.key_blocks['Basis'if f==1 else f'Native cloth pose {f:03}'];k.data.foreach_set('co',W.astype('f').ravel());rows.append({'frame':f,'before':old,'after':cnt,'max_move_mm':float(np.linalg.norm(W-V,axis=1).max()*1000)});print(rows[-1],flush=True)
panel.data.update();s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
bpy.ops.wm.open_mainfile(filepath=str(dest));s=bpy.context.scene;body=next(o for o in s.objects if o.type=='MESH'and'integrated cc0 body'in o.name.lower());top=next(o for o in s.objects if o.type=='MESH'and'smoothly tailored collar and sleeves'in o.name.lower());tunic=next(o for o in s.objects if o.get('coherent_role')=='layer_1');panel=next(o for o in s.objects if o.get('coherent_role')=='supported_rear_panel');qa=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(panel);ts=[tree(q,fs)for o in (body,top,tunic)for q,fs,e in [geom(o)]];c={}
 for name,lo,hi in [('panel',0,1728),('trim0',1728,2400),('trim1',2400,3072)]:
  fs=[q for q in F if min(q)>=lo and max(q)<hi];T=tree(V,fs);c[name]=[len(T.overlap(t))for t in ts]+[len(selfpairs(T,[set(q)for q in fs]))]
 qa.append({'frame':f,'contacts':c});print('REOPEN',f,c,flush=True)
dest.with_suffix('.json').write_text(json.dumps({'native_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'frames':rows,'reopened':qa},indent=2))
