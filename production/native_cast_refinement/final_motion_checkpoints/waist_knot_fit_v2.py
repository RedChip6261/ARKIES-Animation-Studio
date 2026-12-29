import bpy,numpy as np,sys,pathlib,json,hashlib
from mathutils import Matrix,Vector
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'));from contact_helpers import geom,tree,selfpairs
a=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(a[0]);s=bpy.context.scene;knot=next(o for o in s.objects if 'tied waist sash'in o.name.lower()and not o.hide_render);belt=next(o for o in s.objects if o.get('coherent_role')=='supported_cloth_belt');body=next(o for o in s.objects if 'integrated cc0 body'in o.name.lower()and o.type=='MESH');tunic=next(o for o in s.objects if o.get('coherent_role')=='layer_1');s.frame_set(1);bpy.context.view_layer.update();m=bpy.data.meshes.new_from_object(knot.evaluated_get(bpy.context.evaluated_depsgraph_get()),preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get());V,F,E=geom(knot);assert len(V)==858
# Bind the real knot to actual belt surface using native vertex identity; then diverge the two tails.
BV,BF,BE=geom(belt);C=V[:330].mean(0);bt=tree(BV,BF);p,n,k,d=bt.find_nearest(Vector(C));ids=np.array(BF[k]);h=np.array(p);dist=np.linalg.norm(BV[ids]-h,axis=1);weights=1/np.maximum(dist,.0001)**2;weights/=weights.sum()
rows=[];frames=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(knot);BV,BF,BE=geom(belt);C=V[:330].mean(0);root=(BV[ids]*weights[:,None]).sum(0);center=BV[:,:2].mean(0);n=np.r_[root[:2]-center,0.];n/=np.linalg.norm(n);t=np.array([-n[1],n[0],0.]);q=V.copy()
 # The knot's inner face lies on the belt, not floating in front of it.
 depth=np.max(np.abs((V[:330]-C)@n));target=root+n*(depth-.0015);q+=target-C
 # Preserve exact shared knot/tail roots, smoothly diverge free fabric ends.
 for off,sgn in [(330,-1),(594,1)]:
  R=q[off:off+264].reshape(12,22,3);u=np.linspace(0,1,12);fade=np.clip((u-.14)/.65,0,1);fade=fade*fade*(3-2*fade)
  R+=sgn*(fade*.012)[:,None,None]*t[None,None,:]
  R+=((fade*.002)[:,None,None]*n[None,None,:]);q[off:off+264]=R.reshape(-1,3)
 # Choose minimum added outward support to avoid actual garment and body.
 obs=[tree(v,fs)for o in (body,tunic)for v,fs,e in [geom(o)]]
 for it in range(24):
  T=tree(q,F);pp=[set(T.overlap(x))for x in obs]
  if not sum(len(x)for x in pp):break
  active=set(v for p in pp for i,j in p for v in F[i])
  # Preserve knot root exactly. Shift only the affected fabric tail rings using a
  # smoothly decaying correction in length; no wholesale detached knot translation.
  for off in (330,594):
   mask=np.zeros(12)
   for v in active:
    if off<=v<off+264:mask[(v-off)//22]=1.
   for _ in range(2):mask[1:-1]=np.maximum(mask[1:-1],.65*np.maximum(mask[:-2],mask[2:]))
   mask[:2]*=.15
   q[off:off+264]+=np.repeat((n[None,:]*mask[:,None]*.0014),22,axis=0)
  if any(i<330 for i in active):
   # Knot core is fixed to actual belt; at most 0.4mm local shift per iteration.
   q[:330]+=n*.0002
 T=tree(q,F);parts=[]
 for lo,hi in ((0,330),(330,594),(594,858)):
  fs=[x for x in F if min(x)>=lo and max(x)<hi];parts.append(len(selfpairs(tree(q,fs),[set(x)for x in fs])))
 # Exclude only the first three rings of the intentionally sewn tail-root; remaining tails must not cross.
 f1=[x for x in F if min(x)>=330+66 and max(x)<594];f2=[x for x in F if min(x)>=594+66 and max(x)<858];cross=len(tree(q,f1).overlap(tree(q,f2)))
 rootgap=float(np.linalg.norm(q[:330].mean(0)-target)*1000);rows.append({'frame':f,'body_tunic':[len(T.overlap(x))for x in obs],'component_self':parts,'free_tail_cross':cross,'anchor_excess_mm':rootgap,'max_move_mm':float(np.linalg.norm(q-V,axis=1).max()*1000)});frames.append(q);print(rows[-1],flush=True)
s.frame_set(1);m.vertices.foreach_set('co',frames[0].astype('f').ravel());m.update();no=bpy.data.objects.new('Native physically tied belt knot and separate ends',m);s.collection.objects.link(no);no.matrix_world=Matrix.Identity(4);no['coherent_role']='supported_waist_knot';no['source_object']=knot.name;knot.hide_render=True;knot.hide_viewport=True;no.shape_key_add(name='Basis')
for f,W in enumerate(frames[1:],2):
 k=no.shape_key_add(name=f'Native cloth pose {f:03}');k.data.foreach_set('co',W.astype('f').ravel())
 for t,v in ((f-1,0.),(f,1.),(f+1,0.)):k.value=v;k.keyframe_insert(data_path='value',frame=t)
 k.value=0
for fc in no.data.shape_keys.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);bpy.ops.wm.open_mainfile(filepath=str(dest));s=bpy.context.scene;knot=next(o for o in s.objects if o.get('coherent_role')=='supported_waist_knot');body=next(o for o in s.objects if 'integrated cc0 body'in o.name.lower()and o.type=='MESH');tunic=next(o for o in s.objects if o.get('coherent_role')=='layer_1');qa=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(knot);T=tree(V,F);obs=[tree(v,fs)for o in (body,tunic)for v,fs,e in [geom(o)]];parts=[]
 for lo,hi in ((0,330),(330,594),(594,858)):
  fs=[x for x in F if min(x)>=lo and max(x)<hi];parts.append(len(selfpairs(tree(V,fs),[set(x)for x in fs])))
 f1=[x for x in F if min(x)>=396 and max(x)<594];f2=[x for x in F if min(x)>=660 and max(x)<858];cross=len(tree(V,f1).overlap(tree(V,f2)));c=[len(T.overlap(x))for x in obs]+parts+[cross];qa.append({'frame':f,'contacts':c});print('REOPEN',f,c,flush=True)
dest.with_suffix('.json').write_text(json.dumps({'native_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'frames':rows,'reopened':qa,'scope':'actual belt knot anchor, free tail separation; intentional knot/tail root joins excluded'},indent=2))
