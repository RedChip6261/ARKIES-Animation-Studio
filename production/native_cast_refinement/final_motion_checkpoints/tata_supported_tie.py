import bpy,numpy as np,sys,pathlib,json
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'));from contact_helpers import geom,tree,selfpairs,proj
a=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(a[0]);out=pathlib.Path(a[1]);s=bpy.context.scene
get=lambda: (next(o for o in s.objects if 'tata tied shoulder cloth bundle'in o.name.lower()and not o.hide_render),next(o for o in s.objects if 'tata bundle carrying tie'in o.name.lower()and not o.hide_render),next(o for o in s.objects if o.get('coherent_role')=='outer_0'),next(o for o in s.objects if o.get('coherent_role')=='lower'),next(o for o in s.objects if o.type=='MESH'and'integrated cc0 body'in o.name.lower()))
bag,tie,drape,lower,body=get();s.frame_set(1);bpy.context.view_layer.update();V,F,E=geom(tie);B,BF,_=geom(bag);D,DF,_=geom(drape);R=V.reshape(58,11,3)
def anchor(P,F,point):
 tris=[(f[0],f[i],f[i+1])for f in F for i in range(1,len(f)-1)];T=BVHTree.FromPolygons(P.tolist(),tris,all_triangles=True);loc,n,j,dist=T.find_nearest(Vector(point));ids=tris[j];A,B,C=P[list(ids)];M=np.column_stack((B-A,C-A));uv=np.linalg.lstsq(M,np.array(loc)-A,rcond=None)[0];w=np.array([1-uv.sum(),*uv]);return list(ids),w
ad,wd=anchor(D,DF,R[0].mean(0));ab,wb=anchor(B,BF,R[-1].mean(0));print('anchors',ad,wd,ab,wb,flush=True)
cache=[];rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(tie);B,BF,_=geom(bag);D,DF,_=geom(drape);L,LF,_=geom(lower);S,SF,_=geom(body);obs=[tree(S,SF),tree(L,LF)];R=V.reshape(58,11,3);C=R.mean(1);p0=wd@D[ad];p1=wb@B[ab];t=np.linspace(0,1,58);U=C+(1-t[:,None])*(p0-C[0])+t[:,None]*(p1-C[-1]);Q=R+(U-C)[:,None,:];W=Q.reshape(-1,3);FS=[set(x)for x in F]
 def count(W):
  T=tree(W,F);p=[set(T.overlap(z))for z in obs]+[selfpairs(T,FS)];return list(map(len,p)),p
 old,p=count(V);c,p=count(W);best=(sum(c),W.copy(),c)
 for it in range(15):
  if not sum(c):break
  for T,pp in zip(obs,p):
   if pp:W=proj(W,F,E,T,pp,clear=.002,spread=2)
  c,p=count(W)
  if sum(c)<best[0]:best=(sum(c),W.copy(),c)
 _,W,c=best;cent=W.reshape(58,11,3).mean(1);gap=[float(np.linalg.norm(cent[0]-p0)*1000),float(np.linalg.norm(cent[-1]-p1)*1000)];rows.append({'frame':f,'before':old,'after':c,'before_endpoints_mm':[float(np.linalg.norm(C[0]-p0)*1000),float(np.linalg.norm(C[-1]-p1)*1000)],'endpoints_mm':gap});cache.append(W.astype('f'));print(rows[-1],flush=True)
s.frame_set(1);bpy.context.view_layer.update();ev=tie.evaluated_get(bpy.context.evaluated_depsgraph_get());m=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get());m.vertices.foreach_set('co',cache[0].ravel());m.update();new=bpy.data.objects.new('Native supported Tata bundle carrying tie',m);s.collection.objects.link(new);new.matrix_world=Matrix.Identity(4);new['coherent_role']='tie';new['source_object']=tie.name;tie.hide_render=True;tie.hide_viewport=True;new.shape_key_add(name='Basis')
for f in range(2,50):
 k=new.shape_key_add(name=f'Native cloth pose {f:03}');k.data.foreach_set('co',cache[f-1].ravel())
 for q,v in ((f-1,0),(f,1),(f+1,0)):k.value=v;k.keyframe_insert('value',frame=q)
 k.value=0
for fc in new.data.shape_keys.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
bpy.ops.wm.open_mainfile(filepath=str(dest));s=bpy.context.scene;bag=next(o for o in s.objects if 'tata tied shoulder cloth bundle'in o.name.lower()and not o.hide_render);tie=next(o for o in s.objects if o.get('coherent_role')=='tie');drape=next(o for o in s.objects if o.get('coherent_role')=='outer_0');lower=next(o for o in s.objects if o.get('coherent_role')=='lower');body=next(o for o in s.objects if o.type=='MESH'and'integrated cc0 body'in o.name.lower());qa=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(tie);B,BF,_=geom(bag);D,DF,_=geom(drape);L,LF,_=geom(lower);S,SF,_=geom(body);T=tree(V,F);C=V.reshape(58,11,3).mean(1);qa.append({'frame':f,'body':len(T.overlap(tree(S,SF))),'lower':len(T.overlap(tree(L,LF))),'self':len(selfpairs(T,[set(x)for x in F])),'endpoint_gap_mm':[float(np.linalg.norm(C[0]-wd@D[ad])*1000),float(np.linalg.norm(C[-1]-wb@B[ab])*1000)]});print('REOPEN',qa[-1],flush=True)
out.write_text(json.dumps({'anchors':[ad,ab],'rows':rows,'reopened':qa,'scope':'actual textile tie supported at bag and drape, intentional seam attachments not counted'},indent=2))
