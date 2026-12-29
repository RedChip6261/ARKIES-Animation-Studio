import bpy,sys,pathlib,numpy as np,json,hashlib
from mathutils import Matrix
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'));from contact_helpers import geom,tree,proj,selfpairs,lapfun
s=bpy.context.scene;a=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(a[0]);out=pathlib.Path(a[1])
body=next(o for o in s.objects if o.type=='MESH'and('connected cc0 body'in o.name.lower()or'integrated cc0 body'in o.name.lower()));objs=[o for o in s.objects if o.type=='MESH'and not o.hide_render and any(t in o.name.lower()for t in ('independent bifurcating trousers','fitted choli/tunic','shoulder-to-back drape','curved quilted','fitted green shoulder piece'))]
objs.sort(key=lambda o: 0 if 'trousers'in o.name else 1 if 'choli'in o.name else 2)
cache={o.name:{}for o in objs};rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();B,BF,_=geom(body);obs=[tree(B,BF)];r={'frame':f,'parts':{}}
 for o in objs:
  V,F,E=geom(o);FS=[set(x)for x in F];lap=lapfun(E,len(V))
  def cnt(Q):
   t=tree(Q,F);p=[set(t.overlap(x))for x in obs]+[selfpairs(t,FS)];return list(map(len,p)),p
  old,p=cnt(V);best=(sum(old),V.copy(),old);Q=V.copy()
  for it in range(25):
   c,p=cnt(Q)
   if sum(c)<best[0]:best=(sum(c),Q.copy(),c)
   if not sum(c):break
   for T,pp in zip(obs,p):
    if pp:Q=proj(Q,F,E,T,pp,clear=.0025,spread=3)
   if p[-1]:
    m=np.zeros(len(Q))
    for i,j in p[-1]:m[list(F[i])+list(F[j])]=1
    for _ in range(3):m=np.maximum(m,.6*lap(np.repeat(m[:,None],3,1))[:,0])
    Q+=.24*(lap(Q)-Q)*m[:,None]
  _,Q,after=best;obs.append(tree(Q,F));cache[o.name][f]=Q.astype('f');r['parts'][o.name]={'before':old,'after':after,'max_move_mm':float(np.linalg.norm(Q-V,axis=1).max()*1000)}
 rows.append(r);print(r,flush=True)
s.frame_set(1);bpy.context.view_layer.update()
for i,o in enumerate(objs):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get());m.vertices.foreach_set('co',cache[o.name][1].ravel());m.update();new=bpy.data.objects.new('Native coherent '+o.name,m);s.collection.objects.link(new);new.matrix_world=Matrix.Identity(4);new['coherent_role']='family_'+str(i);new['source_object']=o.name;o.hide_render=True;o.hide_viewport=True;new.shape_key_add(name='Basis')
 for f in range(2,50):
  k=new.shape_key_add(name=f'Native cloth pose {f:03}');k.data.foreach_set('co',cache[o.name][f].ravel())
  for q,v in ((f-1,0),(f,1),(f+1,0)):k.value=v;k.keyframe_insert('value',frame=q)
  k.value=0
 for fc in new.data.shape_keys.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
bpy.ops.wm.open_mainfile(filepath=str(dest));s=bpy.context.scene;body=next(o for o in s.objects if o.type=='MESH'and('connected cc0 body'in o.name.lower()or'integrated cc0 body'in o.name.lower()));objs={o.get('coherent_role'):o for o in s.objects if o.get('coherent_role')and not o.hide_render};qa=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();B,BF,_=geom(body);bt=tree(B,BF);D={k:geom(o)for k,o in objs.items()};T={k:tree(v,F)for k,(v,F,e)in D.items()};p={}
 for i,(k,(V,F,E))in enumerate(D.items()):
  p[k+'/body']=len(T[k].overlap(bt));p[k+'/self']=len(selfpairs(T[k],[set(x)for x in F]))
  for l in list(D)[:i]:p[k+'/'+l]=len(T[k].overlap(T[l]))
 qa.append({'frame':f,'contacts':p});print('REOPEN',qa[-1],flush=True)
out.write_text(json.dumps({'parts':list(cache),'repairs':rows,'frames':qa},indent=2))
