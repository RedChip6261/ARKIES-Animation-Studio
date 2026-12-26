"""Exact saved native source independent 96-frame pallu audit."""
import bpy,numpy as np,json,time
from pathlib import Path
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;s=bpy.context.scene;cloth=bpy.data.objects['Lakshmi continuous woven saree ribbon'];shirt=bpy.data.objects['Lakshmi connected fitted blouse'];skin=bpy.data.objects['Lakshmi master collision reference • full unmasked skin'];hero=next(o for o in s.objects if o.name.endswith('animated geometry'));body=next(o for o in s.objects if o.name.startswith('Lakshmi unique'));mod=cloth.modifiers['Native local pallu bend regularization before thickness'];mask=np.load(P/'expanded_pallu_fold_mask.npy');N=len(mask);active=np.flatnonzero(mask>1e-7);active_bool=mask>1e-7;baseline={x['frame']:x['new_roi_self_baseline']for x in json.loads((P.parent/'e002_acting_recovery/body_roi_baseline.json').read_text())};old_center=np.array([-.030133853,-.20927236,1.052572012]);new_center=np.array([-.026,-.161,.918]);r=bpy.data.objects['Lakshmi armature'];
def mesh(o,dg):
 ev=o.evaluated_get(dg);m=ev.to_mesh();m.calc_loop_triangles();v=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',v.ravel());mw=np.array(ev.matrix_world,dtype=float);v=v@mw[:3,:3].T+mw[:3,3];f=np.empty((len(m.loop_triangles),3),np.int32);m.loop_triangles.foreach_get('vertices',f.ravel());ev.to_mesh_clear();return v,f

def bvh(v,f):
 ids,iv=np.unique(f,return_inverse=True);return BVHTree.FromPolygons(v[ids].tolist(),iv.reshape(-1,3).tolist(),all_triangles=True)
def unique_nonadj(v,f,g=None):
 if g is None:g=f;same=True
 else:same=False
 a=bvh(v,f);b=a if same else bvh(v,g);p=np.array(a.overlap(b),np.int32).reshape(-1,2)
 if same:p=p[p[:,0]<p[:,1]]
 if not len(p):return 0
 p=p[~np.any(f[p[:,0]][:,:,None]==g[p[:,1]][:,None,:],axis=(1,2))];return len(p)
def region(v,f,c,r):return f[np.linalg.norm(v[f].mean(1)-c,axis=1)<r]
def current_pallu(v,f,bb,skinb,herob):
 pb=bvh(v,f);pairs=np.array(pb.overlap(bb),np.int32).reshape(-1,2);lb=v[f].mean(1);af=f[np.any(active_bool[f%N],axis=1)];return {'skin':len(pb.overlap(skinb)),'hero':len(pb.overlap(herob)),'old_roi':unique_nonadj(v,region(v,f,old_center,.12)),'new_roi':unique_nonadj(v,region(v,f,new_center,.085)),'active_to_whole_pairs_directed':unique_nonadj(v,af,f),'local_layer':int(np.sum(np.linalg.norm(lb[pairs[:,0]]-old_center,axis=1)<.12)),'global_layer':len(pairs)}
names={g.index:g.name for g in body.vertex_groups};def_dummy=0

def ids(*tags,threshold=.3):return np.array([v.index for v in body.data.vertices if any(names[g.group].startswith(tags) and g.weight>threshold for g in v.groups)],np.int32)
hands={sd:ids(sd+'-hand',sd+'-finger-',threshold=.45) for sd in 'lr'};torsoids=ids('pelvis','spine-','neck','head','l-thigh','r-thigh',threshold=.5);rows=[]
for frame in range(10,106):
 s.frame_set(frame);mod.show_viewport=False;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();v0,f0=mesh(cloth,dg);sv,sf=mesh(skin,dg);bv,bf=mesh(shirt,dg);hv,hf=mesh(hero,dg);v,f=mesh(body,dg);sb=bvh(sv,sf);bb=bvh(bv,bf);hb=bvh(hv,hf);source=current_pallu(v0,f0,bb,sb,hb);mod.show_viewport=True;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();v1,f1=mesh(cloth,dg);assert len(v0)==len(v1) and len(f0)==len(f1);after=current_pallu(v1,f1,bb,sb,hb)
 # All other body, hand and blouse pair gates still checked independently.
 hf2={sd:f[np.all(np.isin(f,hands[sd]),axis=1)]for sd in 'lr'};hbs={sd:bvh(v,ff)for sd,ff in hf2.items()};tb=bvh(v,f[np.all(np.isin(f,torsoids),axis=1)]);others={'shirt_skin':len(bb.overlap(sb)),'shirt_hero':len(bb.overlap(hb)),'shirt_self_local':unique_nonadj(bv,region(bv,bf,old_center,.12)),'actor':len(bvh(v,f).overlap(hb)),'elder_interhands':len(hbs['l'].overlap(hbs['r'])),'elder_hand_self':{sd:unique_nonadj(v,ff)for sd,ff in hf2.items()},'elder_hand_torso':{sd:len(hbs[sd].overlap(tb))for sd in 'lr'}}
 r={'frame':frame,'before':source,'after':after,'others':others,'max_evaluated_mm':float(np.max(np.linalg.norm(v1-v0,axis=1))*1000)};r['exact_original_baseline_roi']=baseline[frame];r['strict_zero_roi']=after['new_roi']==0;pass_local=all(after[k]==0 for k in ('skin','hero','old_roi','local_layer')) and after['new_roi']<=baseline[frame] and after['global_layer']<=source['global_layer'] and after['active_to_whole_pairs_directed']<=source['active_to_whole_pairs_directed'];r['pallu_pass']=pass_local;r['others_pass']=not any(others[k]for k in ('shirt_skin','shirt_hero','shirt_self_local','actor','elder_interhands'))and not any(others['elder_hand_self'].values())and not any(others['elder_hand_torso'].values());rows.append(r)
 print('AUDIT',frame,r['pallu_pass'],r['others_pass'],'local',source['new_roi'],after['new_roi'],'affected',source['active_to_whole_pairs_directed'],after['active_to_whole_pairs_directed'],'layer',source['global_layer'],after['global_layer'],'skin',after['skin'],flush=True)
 if frame%4==0 or not pass_local or not r['others_pass']:(P/'pallu_expanded_audit_partial.json').write_text(json.dumps(rows,indent=2))
(P/'pallu_expanded_audit.json').write_text(json.dumps(rows,indent=2));print('RESULT',len(rows),sum(r['pallu_pass'] for r in rows),sum(r['others_pass']for r in rows),flush=True)
