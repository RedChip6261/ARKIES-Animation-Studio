import bpy,numpy as np,pathlib,sys,json,math,hashlib
from mathutils import Matrix
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from contact_helpers import geom,tree,selfpairs
a=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(a[0]);dest=pathlib.Path(a[1]);s=bpy.context.scene;arm=next(o for o in s.objects if o.type=='ARMATURE')
names=['r-palm','r-finger-3-2','r-finger-4-2'];bones=[arm.pose.bones[n]for n in names];feet=[arm.pose.bones[n]for n in ('l-foot','r-foot')]
ori={};ori_feet={}
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();ori[f]=[b.matrix_basis.copy()for b in bones];ori_feet[f]=[b.matrix.copy()for b in feet]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();d=min(abs(f-c)for c in (19,43)); angle=-20*(.5+.5*math.cos(math.pi*d/3))if d<3 else 0
 for b,M in zip(bones,ori[f]):
  b.matrix_basis=M@Matrix.Rotation(math.radians(angle),4,'X')
  b.keyframe_insert('rotation_quaternion' if b.rotation_mode=='QUATERNION' else 'rotation_euler',frame=f);b.keyframe_insert('location',frame=f);b.keyframe_insert('scale',frame=f)
s.frame_set(1);bpy.context.view_layer.update();source=pathlib.Path(bpy.data.filepath);sha=hashlib.sha256(source.read_bytes()).hexdigest();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);assert hashlib.sha256(source.read_bytes()).hexdigest()==sha
# Independent reopened validation of feet and the 9 actual solved caches.
bpy.ops.wm.open_mainfile(filepath=str(dest));s=bpy.context.scene;arm=next(o for o in s.objects if o.type=='ARMATURE');feet=[arm.pose.bones[n]for n in ('l-foot','r-foot')]
body=next(o for o in s.objects if o.type=='MESH'and('connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower())))
lower=next(o for o in s.objects if o.type=='MESH'and('single lower robe circumference'in o.name.lower()or'continuous axial quad skirt'in o.name.lower()))
outer_names=json.load(open(out.parent/'overlay_qa.json'))['outer_names'];outer=[s.objects[n] for n in outer_names]
rows=[];maxfeet=0
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();diff=max(np.max(np.abs(np.array(b.matrix)-np.array(M)))for b,M in zip(feet,ori_feet[f]));maxfeet=max(maxfeet,float(diff))
 if f not in (1,7,13,19,25,31,37,43,49):continue
 B,BF,_=geom(body);bt=tree(B,BF);_,F,_=geom(lower);G=np.load(out.parent/f'overlay_qa_f{f:03}.npz');Q=G['lower'];lt=tree(Q,F);r={'frame':f,'lower_body':len(lt.overlap(bt)),'lower_self':len(selfpairs(lt,[set(x)for x in F])),'outer':{}}
 for i,o in enumerate(outer):
  _,F,_=geom(o);t=tree(G[f'outer_{i}'],F);r['outer'][o.name]=[len(t.overlap(bt)),len(t.overlap(lt)),len(selfpairs(t,[set(x)for x in F]))]
 print(r,flush=True);rows.append(r)
out.write_text(json.dumps({'frames':rows,'max_foot_matrix_delta_all49':maxfeet,'scope':'Nine actual lower and outer scoped caches, native palm and finger key patch reopened; full49 garment caches pending'},indent=2))
