import bpy,numpy as np,sys,pathlib,json,hashlib,math
from mathutils import Matrix,Vector
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'));from contact_helpers import geom,tree,selfpairs
a=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(a[0]);s=bpy.context.scene
def objects():
 s=bpy.context.scene
 knot=next(o for o in s.objects if 'tied waist sash'in o.name.lower()and not o.hide_render) if not any(o.get('coherent_role')=='supported_waist_knot'for o in s.objects) else next(o for o in s.objects if o.get('coherent_role')=='supported_waist_knot')
 belt=next(o for o in s.objects if o.get('coherent_role')=='supported_cloth_belt')
 body=next(o for o in s.objects if 'integrated cc0 body'in o.name.lower()and o.type=='MESH');top=next(o for o in s.objects if 'smoothly tailored collar'in o.name.lower()and o.type=='MESH');tunic=next(o for o in s.objects if o.get('coherent_role')=='layer_1');pants=next(o for o in s.objects if o.get('coherent_role')=='layer_0');panel=next((o for o in s.objects if o.get('coherent_role')=='supported_rear_panel'),None)
 return s,knot,belt,[body,top,tunic,pants]+([panel]if panel else [])
s,knot,belt,obs=objects();s.frame_set(1);bpy.context.view_layer.update();V,F,E=geom(knot);assert len(V)==858
mesh=bpy.data.meshes.new_from_object(knot.evaluated_get(bpy.context.evaluated_depsgraph_get()),preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get())
BV,BF,BE=geom(belt);C=V[:330].mean(0);bt=tree(BV,BF);p,n,k,d=bt.find_nearest(Vector(C));ids=np.array(BF[k]);h=np.array(p);weights=1/np.maximum(np.linalg.norm(BV[ids]-h,axis=1),.0001)**2;weights/=weights.sum()
parts=[[(i,face)for i,face in enumerate(F)if min(face)>=lo and max(face)<hi]for lo,hi in ((0,330),(330,594),(594,858))]
partfaces=[[f for _,f in p]for p in parts];f1=[x for x in F if min(x)>=396 and max(x)<594];f2=[x for x in F if min(x)>=660 and max(x)<858]
rows=[];frames=[]
def qa(W,ts):
 T=tree(W,F);return [len(T.overlap(t))for t in ts]+[len(selfpairs(tree(W,fs),[set(x)for x in fs]))for fs in partfaces]+[len(tree(W,f1).overlap(tree(W,f2)))]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(knot);BV,BF,BE=geom(belt);C=V[:330].mean(0);anchor=(BV[ids]*weights[:,None]).sum(0);bc=BV[:,:2].mean(0);n=np.r_[anchor[:2]-bc,0.];n/=np.linalg.norm(n);t=np.array([-n[1],n[0],0.]);z=np.array([0.,0.,1.])
 ts=[tree(q,fs)for o in obs for q,fs,e in [geom(o)]];bt=tree(BV,BF)
 support_ts=[]
 for idx,o2 in enumerate(obs):
  vv,ff,ee=geom(o2)
  if idx<2:
   groups={g.index:g.name.lower()for g in o2.vertex_groups};arm_mask=np.array([sum(w.weight for w in v.groups if any(x in groups.get(w.group,'')for x in ('arm','hand','finger','wrist','clavicle','shoulder')))>0.35 for v in o2.data.vertices]);ff=[face for face in ff if not any(arm_mask[v]for v in face)]
  support_ts.append(tree(vv,ff))
 # All coordinates in a belt-attached cylinder patch. Ray cast from outside in, retaining support along each tail's own height and lateral position.
 def support(pt, trees):
  x=pt+(.055-np.dot(pt-anchor,n))*n
  hits=[T.ray_cast(Vector(x),Vector(-n),.14)[0]for T in trees]
  return max([np.dot(np.array(k)-anchor,n)for k in hits if k is not None]or[-.08])
 # Root knot rigid form, then conform inner surface only to the obstacle while keeping actual measured anchor.
 depth=np.max(np.abs((V[:330]-C)@n));W=V.copy();root=anchor+n*(depth-.001);W[:330]+=root-C
 # Individual core points sit on actual garment, not blanket offset. Limit back-face projection to closest support.
 for i in range(330):
  p=W[i];r=np.dot(p-anchor,n);floor=support(p,support_ts)+.001
  if r<floor:W[i]+=(floor-r)*n
 # Each tail follows a separate gently diverging surface path. Re-use actual ring ordering and width/length;
 # fix gross orientation relative to waist, and gently undulate in outward direction like woven cloth.
 for off,sgn,L in [(330,-1,.064),(594,1,.093)]:
  orig=V[off:off+264].reshape(12,22,3);origcent=orig.mean(1);u=np.linspace(0,1,12)
  U=[]
  for j,sx in enumerate(u):
   # First tail joins under center core. Two widths separated visually within 3 rings.
   lateral=sgn*(.004+.021*(1-np.exp(-5*sx))+.007*sx)
   center=anchor+t*lateral-z*(.002+L*sx)+n*(depth*.58+.003*(1-sx))
   # Map original cross-section onto tangential width and normal thickness, preserving vertex order.
   rr=orig[j]-origcent[j];width=rr[:,0];thick=rr[:,1]
   P=center+width[:,None]*t+thick[:,None]*n
   # Measure support across entire actual ring, then softly move the whole ring out by required clearance.
   needed=max(max(support(p,support_ts)+.0014-np.dot(p-anchor,n),0)for p in P)
   U.append((P,needed))
  P=np.stack([q[0]for q in U]);m=np.array([q[1]for q in U])
  # max-envelope smoothing avoids sawtooth folds and keeps all original support margins.
  for it in range(3):
   m=np.maximum(m,np.r_[m[0],.6*m[:-1]]);m=np.maximum(m,np.r_[.6*m[1:],m[-1]])
  P+=m[:,None,None]*n;W[off:off+264]=P.reshape(-1,3)
 # Strict iterative local residual; move affected full ring or core patch, not the entire knot.
 before=qa(V,ts);best=(sum(qa(W,ts)),W.copy(),qa(W,ts))
 for it in range(26):
  count=qa(W,ts)
  if sum(count)<best[0]:best=(sum(count),W.copy(),count)
  if not sum(count):break
  T=tree(W,F);active=set(i for x in ts for j,k in T.overlap(x)for i in F[j])
  core=[i for i in active if i<330]
  if core:
   # local core lift; minimal 0.3mm per affected vertex, diffuse neighbors.
   m=np.zeros(330);m[core]=1
   for j,k in E:
    if j<330 and k<330:
     if m[j]==1:m[k]=max(m[k],.35)
     if m[k]==1:m[j]=max(m[j],.35)
   W[:330]+=m[:,None]*n*.00055
  for off in (330,594):
   m=np.zeros(12)
   for i in active:
    if off<=i<off+264:m[(i-off)//22]=1
   for _ in range(2):m[1:-1]=np.maximum(m[1:-1],.55*np.maximum(m[:-2],m[2:]))
   W[off:off+264]+=np.repeat(m*.0012,22)[:,None]*n
  # For free-tail overlap, shift their affected rings in opposite tangential directions.
  if count[-1]:
   x=tree(W,f1).overlap(tree(W,f2))
   for off,sgn,fs,axis in [(330,-1,f1,0),(594,1,f2,1)]:
    mm=np.zeros(12)
    for ij in x:
     for v in fs[ij[axis]]:mm[(v-off)//22]=1
    for _ in range(2):mm[1:-1]=np.maximum(mm[1:-1],.6*np.maximum(mm[:-2],mm[2:]))
    W[off:off+264]+=np.repeat(mm*.001,22)[:,None]*t*sgn
 _,W,cnt=best
 gap=min(bt.find_nearest(Vector(p))[3] for p in W[:330]);anchor_offset=np.linalg.norm(W[:330].mean(0)-root)
 rows.append({'frame':f,'before':before,'after':cnt,'belt_min_gap_mm':float(gap*1000),'core_offset_mm':float(anchor_offset*1000),'max_move_mm':float(np.linalg.norm(W-V,axis=1).max()*1000)});frames.append(W);print(rows[-1],flush=True)
s.frame_set(1);mesh.vertices.foreach_set('co',frames[0].astype('f').ravel());mesh.update();o=bpy.data.objects.new('Native supported woven knot with separate cloth tails',mesh);s.collection.objects.link(o);o.matrix_world=Matrix.Identity(4);o['coherent_role']='supported_waist_knot';o['source_object']=knot.name;knot.hide_render=True;knot.hide_viewport=True;o.shape_key_add(name='Basis')
for f,W in enumerate(frames[1:],2):
 k=o.shape_key_add(name=f'Native cloth pose {f:03}');k.data.foreach_set('co',W.astype('f').ravel())
 for i,v in ((f-1,0.),(f,1.),(f+1,0.)):k.value=v;k.keyframe_insert(data_path='value',frame=i)
 k.value=0
for fc in o.data.shape_keys.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);bpy.ops.wm.open_mainfile(filepath=str(dest));s,o,belt,obs=objects();out=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(o);ts=[tree(q,fs)for x in obs for q,fs,e in [geom(x)]];B,BF,BE=geom(belt);bt=tree(B,BF);g=min(bt.find_nearest(Vector(p))[3]for p in V[:330]);c=qa(V,ts);out.append({'frame':f,'contacts':c,'belt_min_gap_mm':float(g*1000)});print('REOPEN',out[-1],flush=True)
dest.with_suffix('.json').write_text(json.dumps({'native_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'frames':rows,'reopened':out,'scope':'body/top/tunic/pants/panel, individual root and tails self, free tail cross; intentional first three joined rings/belt interface excluded'},indent=2))
