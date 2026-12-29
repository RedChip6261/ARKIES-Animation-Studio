import bpy,numpy as np,sys,pathlib,json,hashlib,math
from mathutils import Matrix,Vector
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'));from contact_helpers import geom,tree,selfpairs
a=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(a[0]);s=bpy.context.scene
def objs():
 s=bpy.context.scene;o=next(o for o in s.objects if o.type=='MESH' and not o.hide_render and (any(x in o.name.lower()for x in ('road cloth bundle','shoulder tie knot')) or o.get('coherent_role')=='supported_travel_accessory'))
 obs=[x for x in s.objects if x.type=='MESH'and not x.hide_render and x!=o and (any(v in x.name.lower()for v in ('integrated cc0 body','smoothly tailored collar')) or x.get('coherent_role') in ('layer_0','layer_1','supported_rear_panel','supported_cloth_belt'))]
 panel=next(x for x in obs if x.get('coherent_role')=='supported_rear_panel')
 return s,o,obs,panel
s,o,obs,panel=objs();s.frame_set(1);bpy.context.view_layer.update();V,F,E=geom(o);isbag=len(V)==1426;assert isbag or len(V)==840
parts=[(0,864),(864,1396),(1396,1426)]if isbag else [(0,540),(540,840)]
pf=[[x for x in F if min(x)>=lo and max(x)<hi]for lo,hi in parts]
m=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()),preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get());rows=[];frames=[]
# Exact accessory original shape retained, attached to actual supported fabric panel, moving only out/back to clear cloth.
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(o);P,PF,PE=geom(panel);pt=tree(P,PF);ts=[tree(v,fs)for x in obs for v,fs,e in [geom(x)]]
 C=V[:parts[0][1]].mean(0);n=np.array([.12,1.,.0])if isbag else np.array([.35,-1.,.06]);n/=np.linalg.norm(n)
 before=[len(tree(V,F).overlap(t))for t in ts]
 if isbag:
  theta=math.radians(35);R=np.array([[1,0,0],[0,math.cos(theta),-math.sin(theta)],[0,math.sin(theta),math.cos(theta)]]);V=(V-C)@R.T+C+np.array([0,0,-.037])
 best=None
 # Root panel is a sewn contact. Prefer zero overlap with all garments, then minimum translation while retaining panel seat.
 for step in np.arange(0,.0801,.001):
  W=V+n*step;T=tree(W,F);c=[len(T.overlap(t))for t in ts];gap=min(pt.find_nearest(Vector(p))[3] for p in W[:parts[0][1]])
  bad=sum(c)
  score=(bad, max(0,gap-.004),step)
  if best is None or score<best[0]:best=(score,W,c,gap)
  if bad==0 and gap<=.004:break
 _,W,cnt,gap=best
 rows.append({'frame':f,'before':before,'after':cnt,'panel_gap_mm':float(gap*1000),'translation_mm':float(np.linalg.norm(W[0]-V[0])*1000),'component_self':[len(selfpairs(tree(W,x),[set(z)for z in x]))for x in pf]});frames.append(W);print(rows[-1],flush=True)
s.frame_set(1);m.vertices.foreach_set('co',frames[0].astype('f').ravel());m.update();new=bpy.data.objects.new('Native supported travel accessory',m);s.collection.objects.link(new);new.matrix_world=Matrix.Identity(4);new['coherent_role']='supported_travel_accessory';new['source_object']=o.name;o.hide_render=True;o.hide_viewport=True;new.shape_key_add(name='Basis')
for f,W in enumerate(frames[1:],2):
 k=new.shape_key_add(name=f'Native cloth pose {f:03}');k.data.foreach_set('co',W.astype('f').ravel())
 for i,v in ((f-1,0.),(f,1.),(f+1,0.)):k.value=v;k.keyframe_insert(data_path='value',frame=i)
 k.value=0
for fc in new.data.shape_keys.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);bpy.ops.wm.open_mainfile(filepath=str(dest));s,o,obs,panel=objs();re=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(o);P,PF,PE=geom(panel);pt=tree(P,PF);T=tree(V,F);c=[len(T.overlap(tree(v,fs)))for x in obs for v,fs,e in [geom(x)]];g=min(pt.find_nearest(Vector(p))[3]for p in V[:parts[0][1]]);re.append({'frame':f,'contacts':c,'panel_gap_mm':float(g*1000),'component_self':[len(selfpairs(tree(V,x),[set(z)for z in x]))for x in pf]});print('REOPEN',re[-1],flush=True)
dest.with_suffix('.json').write_text(json.dumps({'native_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'obs_names':[x.name for x in obs],'frames':rows,'reopened':re,'scope':'actual rigid accessory surface vs native body/top/tunic/lower/panel/belt plus component self; source internal tied components intentional'},indent=2))
