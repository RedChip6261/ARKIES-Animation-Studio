import bpy,numpy as np,sys,pathlib,json,hashlib
a=sys.argv[sys.argv.index('--')+1:];role=a[0];dest=pathlib.Path(a[1]);assert role in ('student','boy')
s=bpy.context.scene;arm=next(o for o in s.objects if o.type=='ARMATURE');head=next(b for b in arm.data.bones if b.name.lower()=='head')
eyes=[o for o in s.objects if o.type=='MESH'and 'source fitted eye paint' in o.name.lower()];assert len(eyes)==2
ez=np.mean([np.array([tuple(o.matrix_world@v.co)for v in o.data.vertices])[:,2].mean()for o in eyes])
# Exact world-space common deformation applied to the integrated skull, sculpt detail meshes, fitted eye/lid/brow overlays, ears, and both hair layers.
# Age/role-specific jaw and cheeks, preserving upper skull, hair silhouette, body, all facial shape keys and head weights.
def transform(P,hair=False):
 Q=P.copy();x,y,z=P.T;dz=z-ez
 gate=np.clip((dz+.108)/.033,0,1);gate=gate*gate*(3-2*gate)
 front=np.clip((-y-.012)/.065,0,1);front=front*front*(3-2*front)
 jaw=np.exp(-((dz+.061)/.024)**2);cheek=np.exp(-((dz+.036)/.026)**2)
 # Chins remain joined to neck, cheeks gently sculpted. Every corresponding surface follows same map.
 if role=='student':
  Q[:,0]+=x*(-.090*jaw-.045*cheek)*gate*front
  Q[:,2]-=.0035*jaw*gate*front
  Q[:,1]+=.0028*cheek*front*gate*np.exp(-((np.abs(x)-.052)/.020)**2)
  Q[:,1]-=.0018*np.exp(-((dz+.025)/.018)**2)*np.exp(-(x/.020)**2)*front
 else:
  Q[:,0]+=x*(.075*cheek+.045*jaw)*gate*front
  Q[:,2]+=.0046*jaw*gate*front
  Q[:,1]-=.0020*cheek*front*gate*np.exp(-((np.abs(x)-.045)/.026)**2)
  Q[:,1]-=.0010*np.exp(-((dz+.025)/.018)**2)*np.exp(-(x/.026)**2)*front
 # Keep role reference straight side fringe versus irregular short tuft. Both native cap and lock surfaces follow identical bounded warp.
 if hair:
  fw=np.exp(-((dz-.029)/.027)**2)*np.clip((-y-.048)/.055,0,1)
  if role=='student':Q[:,2]+=fw*(.004*np.tanh(x/.034))
  else:Q[:,2]+=fw*(.0035*np.sin(70*x)+.0018*np.sin(125*x+.7))
 return Q
reports=[]
for o in s.objects:
 if o.type!='MESH' or o.hide_render:continue
 name=o.name.lower()
 if not any(x in name for x in ('sunforge','face •','hair •','integrated cc0 body')):continue
 M=np.array(o.matrix_world);I=np.array(o.matrix_world.inverted());hair='hair •' in name or 'scalp locks' in name
 groups=[g.name for g in o.vertex_groups];shape_names=[k.name for k in o.data.shape_keys.key_blocks]if o.data.shape_keys else []
 dat=[(k.name,k.data)for k in o.data.shape_keys.key_blocks]if o.data.shape_keys else [('mesh',o.data.vertices)]
 maxd=0;affected=0
 for name2,d in dat:
  X=np.empty(len(d)*3,np.float32);d.foreach_get('co',X);X=X.reshape(-1,3);P=X@M[:3,:3].T+M[:3,3];Q=transform(P,hair);Y=Q@I[:3,:3].T+I[:3,3];delta=np.linalg.norm(Q-P,axis=1)
  if max(delta)>maxd:maxd=float(max(delta))
  affected=max(affected,int(np.count_nonzero(delta>1e-6)))
  d.foreach_set('co',Y.astype('f').ravel())
 o.data.update();reports.append({'object':o.name,'keys_preserved':shape_names,'groups_preserved':groups,'max_mm':maxd*1000,'affected':affected})
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);dest.with_suffix('.json').write_text(json.dumps({'role':role,'native_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'eye_z':float(ez),'objects':reports},indent=2))
