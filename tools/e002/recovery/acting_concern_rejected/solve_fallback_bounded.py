"""One bounded local fabric correction attempt for smaller concern pose anchors."""
import sys,numpy as np,json
from pathlib import Path
from scipy.spatial import cKDTree
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P));from concern_fallback_native import *
source=json.loads((P.parent/'pallu_recovery/pallu_blouse_combined_audit.json').read_text());ROI=np.array([-.026,-.161,.918]);s.frame_set(43);bpy.context.view_layer.update()
def carrier(o,label):
 last=next(i for i,m in enumerate(o.modifiers)if m.type=='SOLIDIFY')-1;v,f,n,ed,m=evaluated(o,last,True);N=len(v);A=adjacency(N,ed);border=set()
 for p in m.polygons:
  if m.materials and ('border' in m.materials[p.material_index].name.lower()or'gold'in m.materials[p.material_index].name.lower()):border.update(p.vertices)
 cm=bpy.data.meshes.new(label);cm.from_pydata([(0.,0.,0.)]*N,[],[]);ctrl=bpy.data.objects.new(label,cm);o.users_collection[0].objects.link(ctrl);ctrl.hide_render=True;mod=o.modifiers.new(label,'NODES');gn=bpy.data.node_groups.new(label,'GeometryNodeTree');mod.node_group=gn;gn.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');gn.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');ns=gn.nodes;ls=gn.links;inp=ns.new('NodeGroupInput');out=ns.new('NodeGroupOutput');inf=ns.new('GeometryNodeObjectInfo');inf.transform_space='RELATIVE';inf.inputs['Object'].default_value=ctrl;idx=ns.new('GeometryNodeInputIndex');pos=ns.new('GeometryNodeInputPosition');sam=ns.new('GeometryNodeSampleIndex');sam.data_type='FLOAT_VECTOR';sam.domain='POINT';st=ns.new('GeometryNodeSetPosition');ls.new(inf.outputs['Geometry'],sam.inputs['Geometry']);ls.new(pos.outputs['Position'],sam.inputs['Value']);ls.new(idx.outputs['Index'],sam.inputs['Index']);ls.new(inp.outputs['Geometry'],st.inputs['Geometry']);ls.new(sam.outputs['Value'],st.inputs['Offset']);ls.new(st.outputs['Geometry'],out.inputs['Geometry']);bpy.context.view_layer.objects.active=o
 while o.modifiers.find(mod.name)>last+1:bpy.ops.object.modifier_move_up(modifier=mod.name)
 def set_field(d):cm.vertices.foreach_set('co',d.astype(np.float32).ravel());cm.update();bpy.context.view_layer.update()
 return last,A,np.array(sorted(border),np.int32),set_field,np.zeros_like(v)
pc=carrier(cloth,'Fallback local coherent pallu skin separation');sc=carrier(shirt,'Fallback local blouse curvature separation')
def local_pairs(v,f,center=CENTER,r=.12):
 sel=f[np.linalg.norm(v[f].mean(1)-center,axis=1)<r];q=bvh(v,sel);a=np.array(q.overlap(q),np.int32).reshape(-1,2);a=a[a[:,0]<a[:,1]];return sel[a[~np.any(sel[a[:,0]][:,:,None]==sel[a[:,1]][:,None,:],axis=(1,2))]]
rows=[]
for ff in [43,28,64]:
 pc[3](pc[4]);sc[3](sc[4]);metrics=pose(ff);sv,sf,*_=evaluated(proxy);skinb=bvh(sv,sf);hv,hf,*_=evaluated(hero);herob=bvh(hv,hf);vv,ff0,*_=evaluated(body);v,f,*_=evaluated(cloth,pc[0]);vf,ft,*_=evaluated(cloth);pairs=bvh(vf,ft).overlap(skinb);pts=vf[np.unique(ft[np.unique([a for a,b in pairs])].ravel())] if pairs else np.empty((0,3));d=np.zeros_like(v);w=np.zeros(len(v));depth=0
 if len(pts):
  sd,p,n=signs(pts,skinb);depth=float(np.maximum(0,-sd).max()*1000);dist,_=cKDTree(pts).query(v);w=np.clip((.043-dist)/.028,0,1);w=w*w*(3-2*w);w[pc[2]]=0.;roi=np.flatnonzero(w>1e-6);x=v.copy()
  for j in range(35):
   sd,q,n=signs(x[roi],skinb);corr=np.zeros_like(x);corr[roi]=np.maximum(0,.0035-sd)[:,None]*n
   for i in range(4):corr+=.4*w[:,None]*(pc[1]@corr-corr);corr[w==0]=0
   x+=.85*w[:,None]*corr;d=x-v;d+=.45*w[:,None]*(pc[1]@d-d);d[w==0]=0;x=v+d
  pc[3](d)
 # actual blouse outer fold correction before original thickness, 5 steps,
 # graph-local weight from exact current overlapping seed vertices.
 bv,bf,*_=evaluated(shirt,sc[0]);vv0,ff1,*_=evaluated(shirt);q=local_pairs(vv0,ff1);N=len(bv);sw=np.zeros(N);sd=np.zeros_like(bv)
 if len(q):
  sw[np.unique(q.ravel())%N]=1
  for j in range(4):sw=np.maximum(sw,.85*(sc[1]@sw))
  for j in range(3):sw=.65*sw+.35*(sc[1]@sw)
  sw[sc[2]]=0;x=bv.copy()
  for j in range(5):x+=.5*sw[:,None]*(sc[1]@x-x)
  sd=x-bv;sc[3](sd)
 pv,pf,*_=evaluated(cloth);bv,bf,*_=evaluated(shirt);pb=bvh(pv,pf);bb=bvh(bv,bf);r0={'frame':ff,'pallu_before':len(pairs),'pallu_depth_mm':depth,'pallu_max_delta_mm':float(np.linalg.norm(d,axis=1).max()*1000),'blouse_before':len(q),'blouse_max_delta_mm':float(np.linalg.norm(sd,axis=1).max()*1000),'pallu_skin':len(pb.overlap(skinb)),'shirt_skin':len(bb.overlap(skinb)),'pallu_hero':len(pb.overlap(herob)),'shirt_hero':len(bb.overlap(herob)),'actor':len(bvh(vv,ff0).overlap(herob)),'shirt_local_self':len(local_pairs(bv,bf)),'pallu_old_local':len(local_pairs(pv,pf)),'pallu_new_roi':len(local_pairs(pv,pf,ROI,.085)),'global_layer':len(pb.overlap(bb)),'prior_global_layer':source[ff-10]['pallu']['global_layer'],'local_layer':count_pairs(pv,pf,bb)[1]};r0['pass']=all(r0[k]==0 for k in ('pallu_skin','shirt_skin','pallu_hero','shirt_hero','actor','shirt_local_self','pallu_old_local','pallu_new_roi','local_layer')) and r0['pallu_max_delta_mm']<=8 and r0['blouse_max_delta_mm']<=2 and r0['global_layer']<=r0['prior_global_layer'];rows.append(r0);print('BOUNDED',r0,flush=True);(P/'fallback_bounded_fabric_probe.json').write_text(json.dumps(rows,indent=2))
 if not r0['pass']:break
 np.savez_compressed(P/f'fallback_anchor_{ff}.npz',pallu=d,blouse=sd)
