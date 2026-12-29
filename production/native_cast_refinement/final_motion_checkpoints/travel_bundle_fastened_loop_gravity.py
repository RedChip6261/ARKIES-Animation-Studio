import bpy,numpy as np,sys,pathlib,json,hashlib,math
from mathutils import Matrix,Vector
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'));from contact_helpers import geom,tree,selfpairs
a=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(a[0]);s=bpy.context.scene
def objects():
 s=bpy.context.scene;bag=next(o for o in s.objects if o.get('coherent_role')=='supported_travel_accessory');panel=next(o for o in s.objects if o.get('coherent_role')=='supported_rear_panel')
 obs=[x for x in s.objects if x.type=='MESH'and not x.hide_render and x not in (bag,panel)and (any(k in x.name.lower()for k in ('integrated cc0 body','smoothly tailored collar'))or x.get('coherent_role')in ('layer_0','layer_1','supported_cloth_belt'))];return s,bag,panel,obs
s,bag,panel,obs=objects();s.frame_set(1);bpy.context.view_layer.update();V,F,E=geom(bag);P,PF,PE=geom(panel);T=tree(P,PF);assert len(V)==1426
# Anchor on original tied crown of bag rather than arbitrary lower surface, and exact native panel face.
hs=[T.find_nearest(Vector(p))for p in V[864:1396]];i=min(range(len(hs)),key=lambda i:hs[i][3]);bi=864+i
# Select a real panel face above the bag crown. Gravity-bearing strap should slope down, not float horizontally.
center=V[bi];target=center+np.array([0,-.06,.046]);valid=[(j,f)for j,f in enumerate(PF)if P[list(f)].mean(0)[2]>center[2]+.028]
k,ids0=min(valid,key=lambda kv:np.linalg.norm(P[list(kv[1])].mean(0)-target));ids=np.array(ids0);weights=np.ones(len(ids))/len(ids)
# Native closed folded cloth ribbon: twelve ring stations, elliptical width/thickness.
N=16;M=12;aa=np.arange(M)*2*np.pi/M;faces=[]
for j in range(N-1):
 for i in range(M):faces.append([j*M+i,j*M+(i+1)%M,(j+1)*M+(i+1)%M,(j+1)*M+i])
faces+=[list(range(M-1,-1,-1)),list(range((N-1)*M,N*M))]
midpanel=[f for f in faces if min(f)>=2*M];midbag=[f for f in faces if max(f)<(N-2)*M]
rows=[];frames=[]
def qa(W,ts,B,BF,P,PF):
 U=tree(W,faces);return [len(U.overlap(t))for t in ts]+[len(selfpairs(U,[set(x)for x in faces])),len(tree(W,midpanel).overlap(tree(P,PF))),len(tree(W,midbag).overlap(tree(B,BF)))]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();B,BF,BE=geom(bag);P,PF,PE=geom(panel);p=(P[ids]*weights[:,None]).sum(0);b=B[bi];direction=b-p;distance=np.linalg.norm(direction);n=direction/distance
 # Endpoints reach 0.25mm into actual surfaces, explicitly sewn tie interfaces.
 p=p-n*.00025;b=b+n*.00025
 # slight sag and three-dimensional woven thickness, not a floating straight bar
 u=np.linspace(0,1,N);tangent=np.array([1.,0.,0.]);tangent-=n*np.dot(tangent,n);tangent/=np.linalg.norm(tangent);v=np.cross(n,tangent)
 ts=[tree(q,fs)for o in obs for q,fs,e in [geom(o)]]
 best=None
 for sag in (.004,.002,0.,-.002):
  for w in (.0055,.0045,.0035):
   C=(1-u[:,None])*p+u[:,None]*b+np.sin(np.pi*u)[:,None]*np.array([0,.002,-sag])
   W=(C[:,None,:]+(w*(.8+.2*np.sin(np.pi*u)))[:,None,None]*np.cos(aa)[None,:,None]*tangent[None,None,:]+.0009*np.sin(aa)[None,:,None]*v[None,None,:]).reshape(-1,3)
   c=qa(W,ts,B,BF,P,PF);score=sum(c)
   if best is None or score<best[0]:best=(score,W,c,w,sag)
   if score==0:break
  if best[0]==0:break
 _,W,c,w,sag=best;frames.append(W);rows.append({'frame':f,'contacts':c,'span_mm':float(distance*1000),'width_mm':w*2000,'sag_mm':sag*1000});print(rows[-1],flush=True)
s.frame_set(1);mesh=bpy.data.meshes.new('Native sewn bag suspension cloth mesh');mesh.from_pydata(frames[0].tolist(),[],faces);mesh.update();o=bpy.data.objects.new('Native stitched woven suspension loop',mesh);s.collection.objects.link(o);o['coherent_role']='bag_suspension_loop';o['bag_anchor_vertex']=bi;o['panel_anchor_vertices']=json.dumps(ids.tolist());o['panel_anchor_weights']=json.dumps(weights.tolist());mat=bpy.data.materials.new('Woven beige bag fastening');mat.diffuse_color=(.40,.27,.14,1);mesh.materials.append(mat)
for poly in mesh.polygons:poly.use_smooth=True
o.shape_key_add(name='Basis')
for f,W in enumerate(frames[1:],2):
 k=o.shape_key_add(name=f'Native cloth pose {f:03}');k.data.foreach_set('co',W.astype('f').ravel())
 for i,vv in ((f-1,0.),(f,1.),(f+1,0.)):k.value=vv;k.keyframe_insert(data_path='value',frame=i)
 k.value=0
for fc in o.data.shape_keys.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);bpy.ops.wm.open_mainfile(filepath=str(dest));s,bag,panel,obs=objects();o=next(x for x in s.objects if x.get('coherent_role')=='bag_suspension_loop');re=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();W,WF,WE=geom(o);B,BF,BE=geom(bag);P,PF,PE=geom(panel);ts=[tree(q,fs)for x in obs for q,fs,e in [geom(x)]];c=qa(W,ts,B,BF,P,PF);pg=min(tree(P,PF).find_nearest(Vector(p))[3]for p in W[:M]);bg=min(tree(B,BF).find_nearest(Vector(p))[3]for p in W[-M:]);re.append({'frame':f,'contacts':c,'panel_sewn_gap_mm':float(pg*1000),'bag_sewn_gap_mm':float(bg*1000)});print('REOPEN',re[-1],flush=True)
dest.with_suffix('.json').write_text(json.dumps({'native_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'frames':rows,'reopened':re,'anchor':{'bag':bi,'panel':ids.tolist(),'weights':weights.tolist()}},indent=2))
