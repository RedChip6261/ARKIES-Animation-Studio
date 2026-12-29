import bpy,numpy as np,sys,pathlib,json,hashlib,collections,math
from mathutils import Vector,Matrix
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'))
from contact_helpers import geom,tree,selfpairs
a=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(a[0]);s=bpy.context.scene
body=next(o for o in s.objects if o.type=='MESH'and'integrated cc0 body'in o.name.lower())
gar=next(o for o in s.objects if o.type=='MESH'and'smoothly tailored collar and sleeves'in o.name.lower());trim=next(o for o in s.objects if 'actual-boundary woven collar and sleeve trim'in o.name.lower())
s.frame_set(1);bpy.context.view_layer.update();G,GF,GE=geom(gar);V,F,E=geom(trim);FS=[set(f)for f in F];c=collections.Counter(tuple(sorted((a,b)))for p in GF for a,b in zip(p,p[1:]+p[:1]));graph=collections.defaultdict(list)
for (i,j),n in c.items():
 if n==1:graph[i].append(j);graph[j].append(i)
seen=set();loops=[]
for i in graph:
 if i in seen:continue
 q=[i];prev=None
 while True:
  seen.add(q[-1]);nxt=next(x for x in graph[q[-1]]if x!=prev);prev=q[-1]
  if nxt==i:break
  q.append(nxt)
 loops.append(q)
# Source has 3 separate native sewn tubes, 8 vertices per ring. Match each original ring to the exact corresponding open garment boundary, no nearest-target jumps.
# Derive original connected piping components and exact 8-vertex ring count.
gr=collections.defaultdict(list)
for i,j in E:gr[int(i)].append(int(j));gr[int(j)].append(int(i))
se=set();comps=[]
for i in range(len(V)):
 if i in se:continue
 st=[i];se.add(i);comp=[]
 while st:
  j=st.pop();comp.append(j)
  for k in gr[j]:
   if k not in se:se.add(k);st.append(k)
 comp.sort();assert comp==list(range(comp[0],comp[-1]+1)) and len(comp)%8==0
 comps.append((comp[0],len(comp)//8))
spec=[];used=set()
for off,n in comps:
 raw=V[off:off+n*8].reshape(n,8,3);cent=raw.mean(1);choices=[]
 for li,loop in enumerate(loops):
  if li in used:continue
  for ids in (np.array(loop),np.array(loop)[::-1]):
   # Equal fractional stations around the real edge, preserve topology and allow perimeter counts to differ.
   for k in range(len(ids)):
    ix=np.roll(ids,k);t=np.arange(n)*len(ix)/n;i0=np.floor(t).astype(int);alpha=t-i0
    u=ix[i0];v=ix[(i0+1)%len(ix)]
    P=G[u]*(1-alpha[:,None])+G[v]*alpha[:,None]
    score=np.linalg.norm(cent-P,axis=1).mean()
    choices.append((score,li,u,v,alpha))
 score,li,u,v,alpha=min(choices,key=lambda x:x[0]);assert score<.12,(score,off,n);used.add(li)
 radius=float(np.median(np.linalg.norm(raw-cent[:,None,:],axis=2)));spec.append((off,n,u,v,alpha,radius));print('binding',off,n,score*1000,radius*1000,flush=True)
m=bpy.data.meshes.new_from_object(trim.evaluated_get(bpy.context.evaluated_depsgraph_get()),preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get())
frames=[];rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();G,GF,GE=geom(gar);V,F,E=geom(trim);B,BF,_=geom(body);bt=tree(B,BF);gt=tree(G,GF);oldT=tree(V,F);W=V.copy()
 # Area-weighted native surface normals; consistent tangent frame along seam.
 normals=np.zeros_like(G)
 for face in GF:
  n=np.cross(G[face[1]]-G[face[0]],G[face[2]]-G[face[0]]);normals[list(face)]+=n
 normals/=np.maximum(np.linalg.norm(normals,axis=1),1e-10)[:,None]
 for off,n,u,v,alpha,rad0 in spec:
  c=G[u]*(1-alpha[:,None])+G[v]*alpha[:,None];tan=np.roll(c,-1,axis=0)-np.roll(c,1,axis=0);tan/=np.maximum(np.linalg.norm(tan,axis=1),1e-9)[:,None]
  normal=normals[u]*(1-alpha[:,None])+normals[v]*alpha[:,None];normal-=np.sum(normal*tan,axis=1)[:,None]*tan;normal/=np.maximum(np.linalg.norm(normal,axis=1),1e-9)[:,None]
  # Orient normal away from actual body; source open-boundary normals may point inward.
  for j,p in enumerate(c):
   hit,no,ix,di=bt.find_nearest(Vector(p))
   if hit is not None and np.dot(normal[j],p-np.array(hit))<0:normal[j]*=-1
  second=np.cross(tan,normal);second/=np.maximum(np.linalg.norm(second,axis=1),1e-9)[:,None]
  span=np.minimum(np.linalg.norm(c-np.roll(c,1,axis=0),axis=1),np.linalg.norm(c-np.roll(c,-1,axis=0),axis=1))
  rad=np.minimum(rad0,.24*span);rad=np.maximum(rad,.0003)
  angle=np.arange(8)*math.pi/4
  # Fabric piping centered on true physical boundary, with sufficient outer thickness.
  center=c+normal*(rad*.70)[:,None]
  # Move each ring's whole center by the minimum physical skin clearance, not separate vertices.
  for j,p in enumerate(center):
   hit,bn,ix,di=bt.find_nearest(Vector(p))
   if hit is None:continue
   nn=np.array(bn);signed=np.dot(p-np.array(hit),nn)
   if signed<rad[j]+.0008:center[j]+=nn*min(.008,rad[j]+.0008-signed)
  P=center[:,None,:]+rad[:,None,None]*(np.cos(angle)[None,:,None]*normal[:,None,:]+np.sin(angle)[None,:,None]*second[:,None,:])
  W[off:off+n*8]=P.reshape(-1,3)
 T=tree(W,F)
 rows.append({'frame':f,'before':[len(oldT.overlap(bt)),len(selfpairs(oldT,FS))],'after':[len(T.overlap(bt)),len(selfpairs(T,FS))],'max_move_mm':float(np.linalg.norm(W-V,axis=1).max()*1000)});frames.append(W);print(rows[-1],flush=True)
s.frame_set(1);m.vertices.foreach_set('co',frames[0].astype('f').ravel());m.update();new=bpy.data.objects.new('Native sewn collar & cuff piping',m);new.matrix_world=Matrix.Identity(4);s.collection.objects.link(new);new['coherent_role']='collar_cuff_trim';new['source_object']=trim.name;trim.hide_render=True;trim.hide_viewport=True;new.shape_key_add(name='Basis')
for f,W in enumerate(frames[1:],2):
 k=new.shape_key_add(name=f'Native cloth pose {f:03}');k.data.foreach_set('co',W.astype('f').ravel())
 for t,v in ((f-1,0.),(f,1.),(f+1,0.)):k.value=v;k.keyframe_insert(data_path='value',frame=t)
 k.value=0
for fc in new.data.shape_keys.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
bpy.ops.wm.open_mainfile(filepath=str(dest));s=bpy.context.scene;body=next(o for o in s.objects if o.type=='MESH'and'integrated cc0 body'in o.name.lower());trim=next(o for o in s.objects if o.get('coherent_role')=='collar_cuff_trim')
qa=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();B,BF,_=geom(body);V,F,E=geom(trim);T=tree(V,F);cnt=[len(T.overlap(tree(B,BF))),len(selfpairs(T,[set(x)for x in F]))];qa.append({'frame':f,'contacts':cnt});print('REOPEN',f,cnt,flush=True)
dest.with_suffix('.json').write_text(json.dumps({'native_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'bindings':[(o,n,r)for o,n,u,v,alpha,r in spec],'frames':rows,'reopened':qa,'scope':'true sewn collar, both cuffs; trim/body and self, garment sewn contact intentional'},indent=2))
