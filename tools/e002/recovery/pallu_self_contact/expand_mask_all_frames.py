import bpy,numpy as np,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;exec((P/'coherent_solver_defs.py').read_text());ROI=np.array([-.026,-.161,.918]);mod=cloth.modifiers['Native local pallu bend regularization before thickness'];last=cloth.modifiers.find(mod.name)-1;mask=np.load(P/'fixed_pallu_fold_mask.npy');N=len(mask);control=bpy.data.objects['Pallu persistent connected-topology fold mask'];source_counts=json.loads((P.parent/'e002_acting_recovery/body_coupled_preflight.json').read_text());seeds=set();r=[]
# Compact triangle query for region only; source counts skip frames with zero.
def mesh(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=ev.to_mesh();me.calc_loop_triangles();v=np.empty((len(me.vertices),3),np.float32);me.vertices.foreach_get('co',v.ravel());mw=np.array(ev.matrix_world,dtype=float);v=v@mw[:3,:3].T+mw[:3,3];f=np.empty((len(me.loop_triangles),3),np.int32);me.loop_triangles.foreach_get('vertices',f.ravel());ev.to_mesh_clear();return v,f
def pairs(v,f):
 sel=f[np.linalg.norm(v[f].mean(1)-ROI,axis=1)<.085];ids,iv=np.unique(sel,return_inverse=True);B=BVHTree.FromPolygons(v[ids].tolist(),iv.reshape(-1,3).tolist(),all_triangles=True);p=np.array(B.overlap(B),np.int32).reshape(-1,2);p=p[p[:,0]<p[:,1]];p=p[~np.any(sel[p[:,0]][:,:,None]==sel[p[:,1]][:,None,:],axis=(1,2))];return sel[p]
mod.show_viewport=False
for row in source_counts:
 if not row['new_roi_self']:continue
 f=row['frame'];s.frame_set(f);bpy.context.view_layer.update();v,ff=mesh(cloth);p=pairs(v,ff);seeds.update((np.unique(p.ravel())%N).tolist());r.append({'f':f,'pairs':len(p),'seeds':len(seeds)});assert len(p)==row['new_roi_self'],(f,len(p),row['new_roi_self'])
 if len(r)%8==0:print('SEEDS',f,len(p),len(seeds),flush=True);(P/'expanded_mask_seeds_partial.json').write_text(json.dumps(r,indent=2))
s.frame_set(36);v,f,n,ed,m=evaluated(cloth,last,True);A=adjacency(N,ed);w=np.zeros(N);w[list(seeds)]=1
for j in range(5):w=np.maximum(w,.85*(A@w))
for j in range(4):w=.6*w+.4*(A@w)
border=set()
for p in m.polygons:
 if 'border' in m.materials[p.material_index].name.lower() or 'gold' in m.materials[p.material_index].name.lower():border.update(p.vertices)
w[list(border)]=0.;np.save(P/'expanded_pallu_fold_mask.npy',w.astype(np.float32));(P/'expanded_mask_seeds.json').write_text(json.dumps(r,indent=2));print('FULL_SEEDS',len(seeds),'active',sum(w>1e-7),'border_move',float(w[list(border)].max()),flush=True)
co=np.zeros((N,3),np.float32);co[:,0]=w;control.data.vertices.foreach_set('co',co.ravel());control.data.update();mod.show_viewport=True;bpy.context.view_layer.update();s.frame_set(10);bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_D01_Coupled_Pallu_ExpandedNativeFold_Candidate.blend'),compress=True)
