"""Independent static source audit. Does not assert that the old cinematic
hand-to-hand interaction remains valid after rebinding; that is a later task."""
import bpy,sys,numpy as np,json,hashlib,math
from pathlib import Path
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from static_natural_poses import capture,restore,controlled
def hash_(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
base='../../motion/wrist_recovery/E002_V11_Krishna_Wrist_Yarn_Candidate.blend'
base=str(Path.cwd().parent/'wrist_recovery/E002_V11_Krishna_Wrist_Yarn_Candidate.blend')
new=str(Path.cwd()/'E002_Ammamma_Organic_Arm_Review_Candidate.blend')
def snapshot(path):
 bpy.ops.wm.open_mainfile(filepath=path);s=bpy.context.scene;r=bpy.data.objects['Lakshmi armature'];body=bpy.data.objects['Lakshmi unique elderly female body'];proxy=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'))
 co=np.array([v.co[:]for v in body.data.shape_keys.key_blocks['Basis'].data])
 return {'basis':co,'proxy':np.array([v.co[:]for v in proxy.data.vertices]),'topology':[tuple(p.vertices)for p in body.data.polygons],'keys':{k.name:np.array([v.co[:]for v in k.data])-co for k in body.data.shape_keys.key_blocks},'color':np.array([v.color[:]for v in body.data.color_attributes['Lakshmi painted skin and blouse'].data]),'assets':{o.name:{'mesh':hash_([v.co[:]for v in o.data.vertices]),'keys':{k.name:hash_([v.co[:]for v in k.data])for k in o.data.shape_keys.key_blocks}if o.data.shape_keys else None}for o in s.objects if o.type=='MESH' and o not in (body,proxy) and 'aged brass bangle' not in o.name},'rigs':{o.name:{b.name:hash_(b.matrix_local)for b in o.data.bones}for o in s.objects if o.type=='ARMATURE'},'actions':{a.name:hashlib.sha256(str([(f.data_path,f.array_index,[(tuple(k.co),tuple(k.handle_left),tuple(k.handle_right),k.interpolation)for k in f.keyframe_points])for f in a.fcurves]).encode()).hexdigest()for a in bpy.data.actions}}
a=snapshot(base);b=snapshot(new)
d=np.linalg.norm(b['basis']-a['basis'],axis=1);cd=np.linalg.norm(b['color']-a['color'],axis=1)
receipt=json.loads(Path('soft_rebuild_receipt.json').read_text());sr=json.loads(Path('organic_surface_receipt.json').read_text());allowed=set(receipt['sculpt_ids'])|set(sr['sculpt_ids']);paint=set(sr['paint_ids'])
outside=[i for i in range(len(d)) if i not in allowed];coutside=[i for i in range(len(cd))if i not in paint]
pres={'topology_same':a['topology']==b['topology'],'non_arm_geometry_unchanged_mm':float(d[outside].max()*1000),'non_hand_material_color_delta':float(cd[coutside].max()),'same_facial_key_relative_shape_max_mm':max(float(np.max(abs(a['keys'][k]-b['keys'][k])))*1000 for k in a['keys']),'body_proxy_basis_delta_mm':float(np.linalg.norm(b['basis']-b['proxy'],axis=1).max()*1000),'unrelated_mesh_changes':[n for n in a['assets']if a['assets'][n]!=b['assets'][n]],'rig_rest_same':a['rigs']==b['rigs'],'all_animation_actions_same':a['actions']==b['actions'],'actual_geometry_changed_vertices':int((d>1e-8).sum()),'actual_color_changed_vertices':int((cd>1e-8).sum())}
s=bpy.context.scene;r=bpy.data.objects['Lakshmi armature'];body=bpy.data.objects['Lakshmi unique elderly female body'];proxy=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));hero=next(o for o in s.objects if o.name.endswith('animated geometry'));cloth=next(o for o in s.objects if o.name.startswith('Lakshmi continuous woven')and not o.hide_render);shirt=next(o for o in s.objects if o.name.startswith('Lakshmi connected fitted blouse'));bang=[o for o in s.objects if 'aged brass bangle' in o.name]
def mesh(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();m.calc_loop_triangles();v=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',v);M=np.asarray(ev.matrix_world);v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3];f=np.empty(len(m.loop_triangles)*3,dtype=np.int32);m.loop_triangles.foreach_get('vertices',f);ev.to_mesh_clear();return v,f.reshape(-1,3)
def bvh(v,f):
 ii,iv=np.unique(f,return_inverse=True);return BVHTree.FromPolygons(v[ii].tolist(),iv.reshape(-1,3).tolist(),all_triangles=True)
names={g.index:g.name for g in body.vertex_groups}
def ids(sd,hand=False):
 tags=(sd+'-hand',sd+'-finger-')if hand else(sd+'-upper_arm',sd+'-forearm',sd+'-hand',sd+'-finger-')
 return [v.index for v in body.data.vertices if sum(g.weight for g in v.groups if names[g.group].startswith(tags))>.50]
edges=np.array([list(e.vertices)for e in body.data.edges]);cap=capture(r);results={};restV=None
def audit(label):
 global restV
 v,f=mesh(body);pv,pf=mesh(proxy);B=bvh(v,f);P=bvh(pv,pf);C=bvh(*mesh(cloth));S=bvh(*mesh(shirt));H=bvh(*mesh(hero));x={};R=[]
 for sd in 'lr':
  Aids=ids(sd);Hids=ids(sd,True);af=f[np.all(np.isin(f,Aids),axis=1)];hf=f[np.all(np.isin(f,Hids),axis=1)];A=bvh(v,af);Hand=bvh(v,hf)
  local_self=sum(i<j and not set(af[i])&set(af[j])for i,j in A.overlap(A))
  hand_self=sum(i<j and not set(hf[i])&set(hf[j])for i,j in Hand.overlap(Hand))
  e=edges[np.all(np.isin(edges,Hids),axis=1)];rr=1.
  if restV is not None:
   rr=np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=1)/np.maximum(1e-8,np.linalg.norm(restV[e[:,0]]-restV[e[:,1]],axis=1))
  p=r.pose.bones;w=p[sd+'-hand'].head;E=p[sd+'-forearm'].head;M=p[sd+'-finger-3-1'].head
  x[sd]={'arm_self_pairs':local_self,'hand_self_pairs':hand_self,'arm_actor_pairs':len(A.overlap(H)) if label=='old_action_frame82' else None,'wrist_flexion_deg':math.degrees((w-E).angle(M-w)),'hand_edge_ratio_lowhigh':list(np.percentile(rr,[5,95]))if not np.isscalar(rr) else [1.,1.],'compressed_edges_lt_0p55':int(np.sum(rr<.55)) if not np.isscalar(rr)else 0}
 rings={}
 for o in bang:
  rv,rf=mesh(o);rb=bvh(rv,rf);R.append(rb);rings[o.name]={'skin_cross':len(rb.overlap(B)),'nearest_skin_mm':float(min(B.find_nearest(p.tolist())[3]for p in rv)*1000),'other_actor_cross':len(rb.overlap(H))if label=='old_action_frame82'else None}
 x.update({'bangles':rings,'ring_ring_pairs':sum(len(R[i].overlap(R[j]))for i in range(len(R))for j in range(i+1,len(R))),'skin_saree_pairs':len(P.overlap(C)),'skin_blouse_pairs':len(P.overlap(S))})
 if label=='neutral':restV=v.copy()
 return x
for pose in ['neutral','flexed']:
 controlled(r,pose);results[pose]=audit(pose);print(pose,results[pose],flush=True)
restore(r,cap);s.frame_set(82);bpy.context.view_layer.update();results['old_action_frame82']=audit('old_action_frame82');print('old_action_frame82',results['old_action_frame82'],flush=True)
out={'preservation':pres,'static_pose_checks':results,'note':'Changed arm source is a static review candidate. Old action frame is inspected but not approved. Character-to-character contact and garment motion must be reauthored and verified after visual approval.'}
Path('static_arm_qa.json').write_text(json.dumps(out,indent=2));print('PRESERVE',pres,flush=True)
