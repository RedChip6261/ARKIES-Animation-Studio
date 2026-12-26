import bpy,numpy as np,json,math
from pathlib import Path
from scipy.spatial import cKDTree
P=Path(__file__).resolve().parent;exec((P/'coherent_solver_defs.py').read_text())
ROI=np.array([-.026,-.161,.918]);last=cloth.modifiers.find('Native coherent shoulder residual before thickness');print('LAST',last,flush=True)
s.frame_set(36);v,f,n,ed,_=evaluated(cloth,last);A=adjacency(len(v),ed)
control_mesh=bpy.data.meshes.new('Pallu local fold relaxation vectors');control_mesh.from_pydata([(0,0,0)]*len(v),[],[]);control=bpy.data.objects.new('Pallu local fold relaxation vectors',control_mesh);cloth.users_collection[0].objects.link(control);control.hide_render=True
mod=cloth.modifiers.new('Native local folded-surface self-contact correction','NODES');gn=bpy.data.node_groups.new('Native indexed fold contact correction','GeometryNodeTree');mod.node_group=gn
gn.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');gn.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
ns=gn.nodes;ls=gn.links;inp=ns.new('NodeGroupInput');out=ns.new('NodeGroupOutput');info=ns.new('GeometryNodeObjectInfo');info.transform_space='RELATIVE';info.inputs['Object'].default_value=control;idx=ns.new('GeometryNodeInputIndex');pos=ns.new('GeometryNodeInputPosition');sam=ns.new('GeometryNodeSampleIndex');sam.data_type='FLOAT_VECTOR';sam.domain='POINT';sett=ns.new('GeometryNodeSetPosition');ls.new(info.outputs['Geometry'],sam.inputs['Geometry']);ls.new(pos.outputs['Position'],sam.inputs['Value']);ls.new(idx.outputs['Index'],sam.inputs['Index']);ls.new(inp.outputs['Geometry'],sett.inputs['Geometry']);ls.new(sam.outputs['Value'],sett.inputs['Offset']);ls.new(sett.outputs['Geometry'],out.inputs['Geometry'])
bpy.context.view_layer.objects.active=cloth
while cloth.modifiers.find(mod.name)>last+1:bpy.ops.object.modifier_move_up(modifier=mod.name)
zeros=np.zeros_like(v);def_dummy=0

def setd(d):
 control_mesh.vertices.foreach_set('co',d.astype(np.float32).ravel());control_mesh.update();bpy.context.view_layer.update()
def pairs(v,f):
 sel=f[np.linalg.norm(v[f].mean(1)-ROI,axis=1)<.085];b=bvh(v,sel);p=np.array(b.overlap(b),np.int32).reshape(-1,2);p=p[p[:,0]<p[:,1]];p=p[~np.any(sel[p[:,0]][:,:,None]==sel[p[:,1]][:,None,:],axis=(1,2))];return sel[p]
rows=[]
for frame in [36,40,52]:
 s.frame_set(frame);setd(zeros);v,f,n,ed,_=evaluated(cloth,last);vf,ff,*_=evaluated(cloth);sv,sf,*_=evaluated(proxy);bskin=bvh(sv,sf);bv,bf,*_=evaluated(shirt);shirtb=bvh(bv,bf);hv,hf,*_=evaluated(hero);herob=bvh(hv,hf);p=pairs(vf,ff);N=len(v);seed=np.unique(p.ravel())%N;skin_orig=len(bvh(vf,ff).overlap(bskin));layer0=len(bvh(vf,ff).overlap(shirtb)); print('BASE',frame,len(p),'seeds',len(seed),'skin',skin_orig,'layer',layer0,flush=True)
 if not len(p):continue
 # Geodesic weights so visible unrelated folds and border aren't flattened.
 w=np.zeros(N);w[seed]=1.;
 for j in range(5):w=np.maximum(w,.85*(A@w))
 # diffuse influence on connected mesh; preserve nearby folded silhouette.
 for j in range(4):w=.6*w+.4*(A@w)
 for factor,steps in [(0.5,2),(0.5,5),(0.5,10),(0.6,18),(0.6,30),(0.7,50)]:
  x=v.copy()
  for j in range(steps):x+=factor*w[:,None]*(A@x-x)
  d=x-v;setd(d);y,yf,*_=evaluated(cloth);qb=bvh(y,yf);r={'frame':frame,'factor':factor,'steps':steps,'self':len(pairs(y,yf)),'skin':len(qb.overlap(bskin)),'hero':len(qb.overlap(herob)),'layer':len(qb.overlap(shirtb)),'oldroi':self_local(y,yf),'maxmm':float(np.max(np.linalg.norm(d,axis=1))*1000)};rows.append(r);print('FOLD',r,flush=True)
  if r['self']==r['skin']==r['hero']==r['oldroi']==0 and r['layer']<=layer0:np.save(P/f'pass_{frame}.npy',d);break
 (P/'fold_probe_results.json').write_text(json.dumps(rows,indent=2));
