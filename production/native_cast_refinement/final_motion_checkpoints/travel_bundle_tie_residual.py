import bpy,numpy as np,sys,pathlib,json,hashlib
from mathutils import Vector
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'));from contact_helpers import geom,tree,selfpairs,lapfun
a=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(a[0]);s=bpy.context.scene
def objs():
 s=bpy.context.scene;o=next(o for o in s.objects if o.get('coherent_role')=='supported_travel_accessory');panel=next(o for o in s.objects if o.get('coherent_role')=='supported_rear_panel');loop=next(o for o in s.objects if o.get('coherent_role')=='bag_suspension_loop');obs=[x for x in s.objects if x.type=='MESH'and not x.hide_render and x not in (o,loop)and (any(k in x.name.lower()for k in ('integrated cc0 body','smoothly tailored collar'))or x.get('coherent_role')in ('layer_0','layer_1','supported_cloth_belt','supported_rear_panel'))];return s,o,panel,loop,obs
s,o,panel,loop,obs=objs();s.frame_set(1);bpy.context.view_layer.update();V,F,E=geom(o)
pf=[[x for x in F if min(x)>=lo and max(x)<hi]for lo,hi in ((0,864),(864,1396),(1396,1426))];ps=[[set(x)for x in fs]for fs in pf];lap=lapfun(E,len(V))
def check(W,ts):
 t=tree(W,F);p=[selfpairs(tree(W,fs),ss)for fs,ss in zip(pf,ps)];return [len(t.overlap(x))for x in ts]+list(map(len,p)),p
rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(o);ts=[tree(q,fs)for x in obs for q,fs,e in [geom(x)]];W=V.copy();base,p=check(V,ts);best=(sum(base),V.copy(),base)
 for i in range(30):
  cnt,p=check(W,ts)
  if sum(cnt)<best[0]:best=(sum(cnt),W.copy(),cnt)
  if not sum(cnt):break
  mask=np.zeros(len(W))
  for j,k in p[2]:
   for v in pf[2][j]+pf[2][k]:mask[v]=1
  for _ in range(2):mask=np.maximum(mask,.7*lap(np.repeat(mask[:,None],3,axis=1))[:,0])
  W+=.18*(lap(W)-W)*mask[:,None]
 _,W,cnt=best;k=o.data.shape_keys.key_blocks[f-1];k.data.foreach_set('co',W.astype('f').ravel());o.data.update();rows.append({'frame':f,'before':base,'after':cnt,'max_move_mm':float(np.linalg.norm(W-V,axis=1).max()*1000)});print(rows[-1],flush=True)
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);bpy.ops.wm.open_mainfile(filepath=str(dest));s,o,panel,loop,obs=objs();re=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(o);ts=[tree(q,fs)for x in obs for q,fs,e in [geom(x)]];c,p=check(V,ts);Q,QF,QE=geom(loop);P,PF,PE=geom(panel);t=tree(Q,QF);T=tree(V,F);pt=tree(P,PF);fs=[x for x in QF if min(x)>=24];fs2=[x for x in QF if max(x)<168];extra=[len(tree(Q,fs).overlap(pt)),len(tree(Q,fs2).overlap(T)),len(selfpairs(t,[set(x)for x in QF]))];gap=[min(pt.find_nearest(Vector(x))[3]for x in Q[:12])*1000,min(T.find_nearest(Vector(x))[3]for x in Q[-12:])*1000];re.append({'frame':f,'contacts':c,'loop_scope_extra':extra,'sew_gap_mm':gap});print('REOPEN',re[-1],flush=True)
dest.with_suffix('.json').write_text(json.dumps({'native_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'frames':rows,'reopened':re},indent=2))
