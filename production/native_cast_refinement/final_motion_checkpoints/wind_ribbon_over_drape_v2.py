import bpy,numpy as np,sys,pathlib,json,hashlib
from mathutils import Vector,Matrix
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'))
from contact_helpers import geom,tree,selfpairs,lapfun
s=bpy.context.scene;dest=pathlib.Path(sys.argv[-1]);src=pathlib.Path(bpy.data.filepath)
cloak=next(o for o in s.objects if not o.hide_render and 'native connected shoulder and long mantle'in o.name)
hair=next(o for o in s.objects if not o.hide_render and 'integrated rear coiffure'in o.name.lower())
ribbon=next(o for o in s.objects if not o.hide_render and o.name=='Wind headcloth trailing ribbon -1')
body=next(o for o in s.objects if 'connected cc0 body'in o.name.lower());top=next(o for o in s.objects if 'continuous fitted torso'in o.name.lower() and not o.hide_render);other=next(o for o in s.objects if not o.hide_render and o.name=='Wind headcloth trailing ribbon 1');objs=[hair,ribbon];s.frame_set(1);dg=bpy.context.evaluated_depsgraph_get();meshes=[bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)for o in objs]
frames=[[],[]];rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(cloak);ct=tree(V,F);row={'frame':f,'objects':[]};baseT=[ct]+[tree(v,fs)for a in (body,top,other)for v,fs,e in [geom(a)]];hairT=None
 for i,o in enumerate(objs):
  v,fs,e=geom(o);lap=lapfun(e,len(v));S=[set(a)for a in fs];t=tree(v,fs);before=len(t.overlap(ct));Q=v.copy();obs=baseT+([hairT]if hairT is not None else []);maxz=v[:,2].max();rootmask=np.clip((maxz-v[:,2])/.045,0,1);shift=np.zeros_like(v)
  # Retain head-root geometry and sweep exposed lower strands over the real new woven drape.
  for n,p in enumerate(v):
   if rootmask[n]<.03:continue
   hh=[t.ray_cast(Vector((p[0],p[1]+.22,p[2])),Vector((0,-1,0)),.44)[0]for t in obs[:3]]
   hh=[h for h in hh if h is not None]
   if hh:
    y=max(h.y for h in hh)
    if p[1]<y+.003:shift[n,1]=min(.065,y+.003-p[1])*rootmask[n]
  # Only apply where new drape is nearby; anchor and smooth actual strand profile.
  for _ in range(7):shift=.62*shift+.38*lap(shift)
  Q+=shift;best=(1e12,None,None)
  for it in range(28):
   T=tree(Q,fs);ps=[set(T.overlap(t))for t in obs];sp=selfpairs(T,S);cnt=[len(p)for p in ps]+[len(sp)]
   if sum(cnt)<best[0]:best=(sum(cnt),Q.copy(),cnt)
   if not sum(cnt):break
   mask=np.zeros(len(v))
   for pp in ps:
    for a,b in pp:mask[list(fs[a])]=1
   for a,b in sp:mask[list(fs[a])+list(fs[b])]=1
   for _ in range(3):mask=np.maximum(mask,.65*lap(np.repeat(mask[:,None],3,axis=1))[:,0])
   Q[:,1]+=.0016*mask*rootmask
   if sp:Q+=.08*(lap(Q)-Q)*mask[:,None]*rootmask[:,None]
  _,Q,c=best;frames[i].append(Q)
  if i==0:hairT=tree(Q,fs)
  row['objects'].append({'name':o.name,'before':before,'after_cloak_body_top_other_hair_self':c,'max_move_mm':float(np.linalg.norm(Q-v,axis=1).max()*1000)})
 rows.append(row);print(row,flush=True)
for o,m,poses in zip(objs,meshes,frames):
 o.hide_render=True;o.hide_viewport=True;name=o.name
 m.vertices.foreach_set('co',poses[0].astype('f').ravel());m.update();p=bpy.data.objects.new('Supported rear '+name,m);s.collection.objects.link(p);p.shape_key_add(name='Basis')
 for f,V in enumerate(poses[1:],2):
  k=p.shape_key_add(name=f'Native supported strand {f:03}');k.data.foreach_set('co',V.astype('f').ravel())
  for t,w in ((f-1,0.),(f,1.),(f+1,0.)):k.value=w;k.keyframe_insert(data_path='value',frame=t)
  k.value=0
 for fc in p.data.shape_keys.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
dest.with_suffix('.json').write_text(json.dumps({'source_sha':hashlib.sha256(src.read_bytes()).hexdigest(),'result_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'rows':rows},indent=2))
