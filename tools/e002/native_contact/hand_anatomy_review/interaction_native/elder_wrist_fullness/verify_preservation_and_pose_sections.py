"""Compare two actual .blend sources; verify exact topology, original bone/action data and untouched geometry."""
import bpy,numpy as np,json,hashlib
from pathlib import Path
BASE=str(Path.cwd().parent/'wrist_recovery/E002_V11_Krishna_Wrist_Yarn_Candidate.blend')
NEW=str(Path.cwd()/'E002_Ammamma_Wrist_Organic_Volume_Candidate.blend')
changed=set(json.load(open('refine_receipt.json'))['changed_ids'])
def hashvals(arr):
 return hashlib.sha256(np.asarray(arr,dtype='<f4').tobytes()).hexdigest()
def snapshot(path):
 bpy.ops.wm.open_mainfile(filepath=path);s=bpy.context.scene;r=bpy.data.objects['Lakshmi armature'];body=bpy.data.objects['Lakshmi unique elderly female body'];proxy=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'))
 d={};co=np.array([v.co[:] for v in body.data.shape_keys.key_blocks['Basis'].data]);d['basis']=co;d['keys']={k.name:np.array([v.co[:]for v in k.data])for k in body.data.shape_keys.key_blocks};d['proxy']=np.array([v.co[:]for v in proxy.data.vertices]);d['topology']=[tuple(p.vertices)for p in body.data.polygons]
 d['weights']=[{body.vertex_groups[g.group].name:g.weight for g in v.groups if body.vertex_groups[g.group].name!='Local wrist volume blend'}for v in body.data.vertices]
 d['asset_hashes']={}
 for o in s.objects:
  if o.type=='MESH' and o not in (body,proxy) and 'aged brass bangle' not in o.name:
   d['asset_hashes'][o.name]={'mesh':hashvals([v.co[:]for v in o.data.vertices]),'keys':{k.name:hashvals([v.co[:]for v in k.data])for k in o.data.shape_keys.key_blocks}if o.data.shape_keys else None,'world':hashvals(o.matrix_world)}
 d['rigs']={o.name:{b.name:hashvals(b.matrix_local)for b in o.data.bones}for o in s.objects if o.type=='ARMATURE'}
 d['actions']={a.name:hashlib.sha256(str([(f.data_path,f.array_index,[(tuple(k.co),tuple(k.handle_left),tuple(k.handle_right),k.interpolation)for k in f.keyframe_points])for f in a.fcurves]).encode()).hexdigest()for a in bpy.data.actions}
 names={g.index:g.name for g in body.vertex_groups};maps=[{names[g.group]:g.weight for g in v.groups}for v in body.data.vertices];geometry=[]
 for sd in 'lr':
  W=np.array(r.data.bones[sd+'-hand'].head_local);E=np.array(r.data.bones[sd+'-forearm'].head_local);F=(W-E)/np.linalg.norm(W-E);p=(co-W)@F;own=np.array([sum(w for n,w in m.items()if n in (sd+'-forearm',sd+'-hand') or n.startswith(sd+'-finger-'))for m in maps]);geometry.append((sd,(own>.3)&(p>-.10)&(p<.035)))
 def sections(v,f,o,sd,mask):
  fp=o.pose.bones[sd+'-forearm'];hp=o.pose.bones[sd+'-hand'];W=np.array(fp.tail);F=np.array(fp.tail-fp.head);F/=np.linalg.norm(F)
  X=np.array(o.pose.bones[sd+'-finger-2-1'].head-o.pose.bones[sd+'-finger-5-1'].head);X-=F.dot(X)*F;X/=np.linalg.norm(X);Z=np.cross(X,F);q=v-W;p=q@F;f=f[np.all(mask[f],axis=1)];t=v[f];result=[]
  for z0 in [-.045,-.035,-.025,-.015,-.005]:
   z=p[f]-z0;sel=(z.min(1)<0)&(z.max(1)>0);tt=t[sel];zz=z[sel];pts=[]
   for i,j in [(0,1),(1,2),(2,0)]:
    ok=(zz[:,i]*zz[:,j]<0)&(abs(zz[:,i]-zz[:,j])>1e-9);alpha=zz[ok,i]/(zz[ok,i]-zz[ok,j]);pts.extend(tt[ok,i]+alpha[:,None]*(tt[ok,j]-tt[ok,i]))
   pts=np.array(pts)
   if len(pts):result.append({'distance_mm':z0*1000,'width_mm':float(np.ptp((pts-W)@X)*1000),'depth_mm':float(np.ptp((pts-W)@Z)*1000),'section_points':len(pts)})
  return result
 d['pose']={}
 for fr in [1,49,82,108,144]:
  s.frame_set(fr);bpy.context.view_layer.update();ev=body.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();m.calc_loop_triangles();vs=np.array([v.co[:]for v in m.vertices]);fs=np.array([tuple(t.vertices)for t in m.loop_triangles]);ev.to_mesh_clear();d['pose'][fr]={'sections':{sd:sections(vs,fs,r,sd,mask)for sd,mask in geometry},'vertices':vs,'bones':{o.name:{b.name:hashvals(b.matrix)for b in o.pose.bones}for o in s.objects if o.type=='ARMATURE'}}
 return d
a=snapshot(BASE);b=snapshot(NEW)
delta=np.linalg.norm(b['basis']-a['basis'],axis=1);outside=np.ones(len(delta),bool);outside[list(changed)]=False
deltas={k:float(np.max(np.abs((b['keys'][k]-b['basis'])-(a['keys'][k]-a['basis']))))*1000 for k in a['keys']}
# Matrices read at load frame differ by save frame? compare only geometry and shape keys.
asset_changed=[n for n in a['asset_hashes'] if a['asset_hashes'][n]['mesh']!=b['asset_hashes'][n]['mesh'] or a['asset_hashes'][n]['keys']!=b['asset_hashes'][n]['keys']]
vg=bpy.data.objects['Lakshmi unique elderly female body'].vertex_groups.get('Local wrist volume blend')
dmask={v.index for v in bpy.data.objects['Lakshmi unique elderly female body'].data.vertices if any(g.group==vg.index and g.weight>1e-6 for g in v.groups)}
out={i for i in range(len(delta)) if i not in changed|dmask};pose={str(fr):{'before':a['pose'][fr]['sections'],'after':b['pose'][fr]['sections'],'bones_unchanged':a['pose'][fr]['bones']==b['pose'][fr]['bones'],'outside_vertex_delta_mm':float(np.max(np.linalg.norm(b['pose'][fr]['vertices'][list(out)]-a['pose'][fr]['vertices'][list(out)],axis=1))*1000)}for fr in a['pose']}
res={'body_topology_unchanged':a['topology']==b['topology'],'outside_basis_max_mm':float(delta[outside].max()*1000),'original_weights_unchanged':a['weights']==b['weights'],'shape_key_relative_delta_max_mm':deltas,'proxy_matches_basis':float(np.max(np.linalg.norm(b['proxy']-b['basis'],axis=1))*1000),'unrelated_mesh_changes':asset_changed,'rig_bones_unchanged':a['rigs']==b['rigs'],'all_actions_unchanged':a['actions']==b['actions'],'pose_sections':pose}
Path('preservation_and_pose_sections.json').write_text(json.dumps(res,indent=2));print('VERIFY',{k:v for k,v in res.items()if k!='pose_sections'},'pose outside',[(fr,x['outside_vertex_delta_mm'],x['bones_unchanged'])for fr,x in pose.items()],flush=True)
