"""Cyclic local-cloth trajectory refinement; preserve real pose support on every frame."""
import bpy,numpy as np,sys,pathlib,json,hashlib,math
from mathutils import Vector,Matrix
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'))
from contact_helpers import geom,tree,selfpairs
role,output=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(output);src=pathlib.Path(bpy.data.filepath);s=bpy.context.scene
o=next(o for o in s.objects if 'native connected shoulder and long mantle'in o.name);body,top,belt,lower=[next(a for a in s.objects if not a.hide_render and k in a.name.lower())for k in ['connected cc0 body','continuous fitted torso','native coherent woven continuous sash','native coherent single lower robe']]
srcP=[];C=[];N,W=140,33
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();p,fs,e=geom(o);c=geom(belt)[0].mean(0);srcP.append(p-c);C.append(c)
P=np.array(srcP);C=np.array(C);ns=len(P[0])//(N*W);FS=[set(x)for x in fs]
D=np.zeros((ns,N,W,3))
for i,t in enumerate(np.linspace(0,1,N)):
 ang=np.clip((t-.445)/.115,0,1)*math.pi;D[:,i,:,:]=[0,-math.cos(ang),math.sin(ang)]
D=D.reshape(-1,3)
# Native gait is exactly cyclic after subtracting measured moving belt centroid.
cyclic=float(np.linalg.norm(P[:24]-P[24:48],axis=-1).max()*1000)
base=P[:24]
weights=np.array([1,2,3,4,3,2,1],float);weights/=weights.sum()
S=sum(w*np.roll(base,k,axis=0) for k,w in zip(range(-3,4),weights))
# Use a smooth outward-support envelope for free cloth only. Small continuous sway, not a frozen garment.
a=base.reshape(24,ns,N,W,3);b=S.reshape(24,ns,N,W,3)
for i,t in enumerate(np.linspace(0,1,N)):
 if .40<t<.61:continue
 sg=-1 if t<.445 else 1
 y=a[:,:,i,:,1]*sg
 # A three-frame local upper envelope followed by temporal relaxation avoids sudden ray support switches.
 envelope=np.maximum.reduce([np.roll(y,k,axis=0)for k in (-2,-1,0,1,2)])
 smooth=sum(w*np.roll(envelope,k,axis=0)for k,w in zip(range(-3,4),weights))
 # Free fabric moves with gravity; maintain enough space to avoid clipping, limited by actual fit.
 b[:,:,i,:,1]=sg*(.65*smooth+.35*b[:,:,i,:,1]*sg+.004)
S=b.reshape(24,-1,3)
result=[];rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();T=[tree(v,g)for ob in [body,top,belt,lower]for v,g,e in [geom(ob)]];orig=P[f-1]+C[f-1];goal=S[(f-1)%24]+C[f-1];V=goal.copy()
 best=(1e12,None,None,None)
 # Outward local support corrections; preserve neighboring time-smoothed sections.
 for it in range(26):
  tt=tree(V,fs);ps=[set(tt.overlap(t))for t in T]+[selfpairs(tt,FS)];cnt=list(map(len,ps))
  if sum(cnt)<best[0]:best=(sum(cnt),V.copy(),cnt,it)
  if not sum(cnt):break
  mask=np.zeros((ns,N,W))
  for p in ps[:4]:
   for i,j in p:mask.ravel()[list(fs[i])]=1
  for i,j in ps[-1]:mask.ravel()[list(fs[i])+list(fs[j])]=1
  for k in range(2):
   m=mask.copy();m[:,1:-1]=np.maximum(m[:,1:-1],.6*(mask[:,:-2]+mask[:,2:]));m[:,:,1:-1]=np.maximum(m[:,:,1:-1],.6*(mask[:,:,:-2]+mask[:,:,2:]));mask=np.clip(m,0,1)
  # Move outward, not sideways through skin. Self-contact zones relax towards the known valid source.
  V+=D*mask.reshape(-1,1)*.0018
  if ps[-1]:V=V*(1-.18*mask.reshape(-1,1))+orig*(.18*mask.reshape(-1,1))
 if best[0]:
  # Conservative fallback only on affected frame; do not export a penetrating design.
  for blend in (.8,.6,.4,.2,0):
   V=orig+(goal-orig)*blend;tt=tree(V,fs);cnt=[len(tt.overlap(x))for x in T]+[len(selfpairs(tt,FS))]
   if sum(cnt)<best[0]:best=(sum(cnt),V.copy(),cnt,f'blend {blend}')
   if not sum(cnt):break
 _,V,c,it=best;result.append(V);rows.append({'frame':f,'contacts':c,'repair':str(it),'mean_change_mm':float(np.linalg.norm(V-orig,axis=1).mean()*1000)})
 print(role,rows[-1],flush=True)
# Same native mesh, materials and topology; rebuild pose keys with corrected trajectories.
s.frame_set(1);bpy.context.view_layer.update();m=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()),preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get());m.vertices.foreach_set('co',result[0].astype('f').ravel());m.update()
name=o.name;o.hide_render=True;o.hide_viewport=True;o.name='Archived unsmoothed '+name
p=bpy.data.objects.new(name,m);s.collection.objects.link(p);p.shape_key_add(name='Basis')
for f,V in enumerate(result[1:],2):
 k=p.shape_key_add(name=f'Native mantle stabilized pose {f:03}');k.data.foreach_set('co',V.astype('f').ravel())
 for t,v in ((f-1,0.),(f,1.),(f+1,0.)):k.value=v;k.keyframe_insert(data_path='value',frame=t)
 k.value=0
for fc in p.data.shape_keys.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
def metric(x):
 d=np.linalg.norm(np.diff(x,axis=0),axis=2)*1000
 return {'max_mm':float(d.max()),'worst_frame_p95_mm':float(max(np.percentile(d,95,axis=1))),'vertices_over30_total':int((d>30).sum())}
A=metric(P);B=metric(np.array(result)-C[:,None,:]);print('METRICS',A,B,'cycle difference',cyclic,flush=True)
dest.with_suffix('.json').write_text(json.dumps({'role':role,'source_sha':hashlib.sha256(src.read_bytes()).hexdigest(),'result_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'cycle_max_delta_mm':cyclic,'before':A,'after':B,'rows':rows},indent=2))
