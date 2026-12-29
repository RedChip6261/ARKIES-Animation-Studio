import bpy,numpy as np,sys,pathlib,json,hashlib
from mathutils import Vector
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'));from contact_helpers import geom,tree,selfpairs
a=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(a[0]);s=bpy.context.scene
def objs():
 s=bpy.context.scene;o=next(o for o in s.objects if o.get('coherent_role')=='supported_waist_knot');belt=next(o for o in s.objects if o.get('coherent_role')=='supported_cloth_belt');obs=[next(o for o in s.objects if 'integrated cc0 body'in o.name.lower()and o.type=='MESH'),next(o for o in s.objects if 'smoothly tailored collar'in o.name.lower()and o.type=='MESH'),next(o for o in s.objects if o.get('coherent_role')=='layer_1'),next(o for o in s.objects if o.get('coherent_role')=='layer_0')]+[o for o in s.objects if o.get('coherent_role')=='supported_rear_panel'];return s,o,belt,obs
s,o,belt,obs=objs();s.frame_set(1);bpy.context.view_layer.update();V,F,E=geom(o)
pf=[[x for x in F if min(x)>=lo and max(x)<hi]for lo,hi in ((0,330),(330,594),(594,858))];ps=[[set(x)for x in fs]for fs in pf];f1=[x for x in F if min(x)>=396 and max(x)<594];f2=[x for x in F if min(x)>=660 and max(x)<858]
def check(W,ts):
 t=tree(W,F);return [len(t.overlap(x))for x in ts]+[len(selfpairs(tree(W,fs),ss))for fs,ss in zip(pf,ps)]+[len(tree(W,f1).overlap(tree(W,f2)))]
def joins(W):
 root=tree(W,pf[0]);return [min(root.find_nearest(Vector(x))[3]for x in W[off:off+22])*1000 for off in (330,594)]
rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(o);ts=[tree(q,fs)for x in obs for q,fs,e in [geom(x)]];B,BF,BE=geom(belt);bt=tree(B,BF);root=tree(V,pf[0]);W=V.copy();old=joins(V)
 for off in (330,594):
  q=W[off:off+22];h=[root.find_nearest(Vector(x))for x in q];i=min(range(22),key=lambda i:h[i][3]);p,no,face,d=h[i]
  if d>.00012:
   delta=np.array(p)-q[i];delta*= (d-.00008)/d
   for j,w in enumerate((1,.48,.13)):
    W[off+22*j:off+22*(j+1)]+=delta*w
 c=check(W,ts);base=check(V,ts)
 if sum(c)>sum(base):W=V.copy();c=base
 k=o.data.shape_keys.key_blocks[f-1];k.data.foreach_set('co',W.astype('f').ravel());o.data.update()
 rows.append({'frame':f,'contacts':c,'before_root_gap_mm':old,'tail_root_gap_mm':joins(W),'belt_gap_mm':min(bt.find_nearest(Vector(p))[3]for p in W[:330])*1000});print(rows[-1],flush=True)
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);bpy.ops.wm.open_mainfile(filepath=str(dest));s,o,belt,obs=objs();re=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(o);ts=[tree(q,fs)for x in obs for q,fs,e in [geom(x)]];B,BF,BE=geom(belt);bt=tree(B,BF);re.append({'frame':f,'contacts':check(V,ts),'tail_root_gap_mm':joins(V),'belt_gap_mm':min(bt.find_nearest(Vector(p))[3]for p in V[:330])*1000});print('REOPEN',re[-1],flush=True)
dest.with_suffix('.json').write_text(json.dumps({'native_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'frames':rows,'reopened':re},indent=2))
