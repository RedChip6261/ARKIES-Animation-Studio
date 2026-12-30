import bpy,numpy as np,sys,pathlib,json,hashlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'));from contact_helpers import geom,tree,selfpairs
s=bpy.context.scene;dest=pathlib.Path(sys.argv[-1]);body=next(o for o in s.objects if 'continuous organic'in o.name);arm=next(o for o in s.objects if o.type=='ARMATURE');N=len(body.data.vertices);G=len(body.vertex_groups);hi=body.vertex_groups['head'].index;co=np.array([v.co[:]for v in body.data.vertices]);W=np.zeros((N,G))
for v in body.data.vertices:
 for g in v.groups:W[v.index,g.group]=g.weight
# Root cause: original nearest-three weights put actual muzzle and cheek vertices on chest/clavicle instead of head. Correct continuous anatomical region: face and skull rigid head, neck smooth blend to existing weights.
x,y,z=co.T;front=np.clip((-y-.028)/.047,0,1);front=front*front*(3-2*front);start=.210-.008*front;end=.250-.012*front
a=np.clip((z-start)/(end-start),0,1);a=a*a*(3-2*a)
# preserve lower neck and chest, all other bones and rest coordinates. Normalize source group weights.
Q=W*(1-a[:,None]);Q[:,hi]+=a;Q/=np.maximum(Q.sum(1,keepdims=True),1e-8)
ids=np.flatnonzero(a>1e-6)
for i in ids:
 for j in range(G):
  if Q[i,j]>1e-6:body.vertex_groups[j].add([int(i)],float(Q[i,j]),'REPLACE')
  else:body.vertex_groups[j].remove([int(i)])
bpy.context.view_layer.update()
rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();v,fs,e=geom(body);p=selfpairs(tree(v,fs),[set(x)for x in fs]);rows.append(len(p));print(f,len(p),flush=True)
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
dest.with_suffix('.json').write_text(json.dumps({'native_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'affected_vertices':len(ids),'full_head_vertices':int((a>.999).sum()),'body_self_by_frame':rows,'mouth_samples':[(int(i),float(W[i,hi]),float(Q[i,hi]))for i in (2688,2496,2493,2517,2699,2698,2693,6119,2690,2692,2691,6120)]},indent=2))
