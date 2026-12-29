import bpy,numpy as np,sys,pathlib,json,hashlib
from mathutils import Vector
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'));from contact_helpers import geom,tree,selfpairs,lapfun
a=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(a[0]);s=bpy.context.scene
def objs():
 s=bpy.context.scene;o=next(o for o in s.objects if o.get('coherent_role')=='supported_waist_knot');belt=next(o for o in s.objects if o.get('coherent_role')=='supported_cloth_belt');obs=[next(o for o in s.objects if 'integrated cc0 body'in o.name.lower()and o.type=='MESH'),next(o for o in s.objects if 'smoothly tailored collar'in o.name.lower()and o.type=='MESH'),next(o for o in s.objects if o.get('coherent_role')=='layer_1'),next(o for o in s.objects if o.get('coherent_role')=='layer_0')]+[o for o in s.objects if o.get('coherent_role')=='supported_rear_panel'];return s,o,belt,obs
s,o,belt,obs=objs();s.frame_set(1);bpy.context.view_layer.update();V,F,E=geom(o)
parts=[(0,330),(330,594),(594,858)];pf=[[x for x in F if min(x)>=lo and max(x)<hi]for lo,hi in parts];ps=[[set(x)for x in fs]for fs in pf];f1=[x for x in F if min(x)>=396 and max(x)<594];f2=[x for x in F if min(x)>=660 and max(x)<858];lap=lapfun(E,len(V))
def counts(W,ts):
 t=tree(W,F);pairs=[selfpairs(tree(W,fs),ss)for fs,ss in zip(pf,ps)];return [len(t.overlap(t2))for t2 in ts]+list(map(len,pairs))+[len(tree(W,f1).overlap(tree(W,f2)))],pairs
def gap(W,bt):
 return min(bt.find_nearest(Vector(x))[3]for x in W[:330])*1000
def join(W):
 root=tree(W,pf[0]);return [min(root.find_nearest(Vector(x))[3]for x in W[off:off+22])*1000 for off in (330,594)]
rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(o);ts=[tree(q,fs)for x in obs for q,fs,e in [geom(x)]];B,BF,BE=geom(belt);bt=tree(B,BF);base,pairs=counts(V,ts);best=(sum(base),V.copy(),base)
 W=V.copy()
 for iteration in range(25):
  c,pairs=counts(W,ts)
  if sum(c)<best[0]:best=(sum(c),W.copy(),c)
  if not sum(c):break
  # Smooth local intersections on each ring against adjacent non-intersecting stations.
  mask=np.zeros(len(W))
  for fs,pp in zip(pf,pairs):
   for i,j in pp:
    for k in fs[i]+fs[j]:mask[k]=1
  for _ in range(3):mask=np.maximum(mask,.6*lap(np.repeat(mask[:,None],3,axis=1))[:,0])
  W+=.24*(lap(W)-W)*mask[:,None]
 _,W,cnt=best
 # Check root join by closest mesh surface, and conserve original core seat.
 k=o.data.shape_keys.key_blocks[f-1];k.data.foreach_set('co',W.astype('f').ravel());o.data.update()
 rows.append({'frame':f,'before':base,'after':cnt,'belt_gap_mm':gap(W,bt),'tail_root_surface_gap_mm':join(W),'max_mm':float(np.linalg.norm(W-V,axis=1).max()*1000)});print(rows[-1],flush=True)
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);bpy.ops.wm.open_mainfile(filepath=str(dest));s,o,belt,obs=objs();re=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(o);ts=[tree(q,fs)for x in obs for q,fs,e in [geom(x)]];B,BF,BE=geom(belt);bt=tree(B,BF);c,_=counts(V,ts);re.append({'frame':f,'contacts':c,'belt_gap_mm':gap(V,bt),'tail_root_surface_gap_mm':join(V)});print('REOPEN',re[-1],flush=True)
dest.with_suffix('.json').write_text(json.dumps({'native_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'frames':rows,'reopened':re},indent=2))
