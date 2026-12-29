"""Reuse a solved gait phase only when evaluated native source geometry matches,
not merely when frame indices match. Independently audit the translated cache."""
import bpy,numpy as np,sys,pathlib,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from contact_helpers import geom,tree,selfpairs
a=sys.argv[sys.argv.index('--')+1:];folder=pathlib.Path(a[0]);out=pathlib.Path(a[1]);s=bpy.context.scene
body=next(o for o in s.objects if o.type=='MESH'and('connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower())))
names=json.load(open(folder/'layer_qa.json'))['layer_names'];objs=[s.objects[n]for n in names];allobj=[body]+objs;rows=[];missing=[]
for f in range(25,50):
 if (folder/f'layer_qa_f{f:03}.npz').exists():continue
 prev=f-24
 if not (folder/f'layer_qa_f{prev:03}.npz').exists():missing.append(f);continue
 s.frame_set(prev);bpy.context.view_layer.update();A=[geom(o)for o in allobj];s.frame_set(f);bpy.context.view_layer.update();B=[geom(o)for o in allobj];delta=(B[0][0]-A[0][0]).mean(0)
 error=max(float(np.max(np.linalg.norm(v-w-delta,axis=1))*1000)for (v,_,_),(w,_,_) in zip(B,A))
 if error>.08:missing.append(f);continue
 g=np.load(folder/f'layer_qa_f{prev:03}.npz');cache={f'layer_{i}':(g[f'layer_{i}']+delta).astype('f')for i in range(len(objs))}
 bt=tree(B[0][0],B[0][1]);ts=[tree(cache[f'layer_{i}'],B[i+1][1])for i in range(len(objs))];contacts={}
 for i,t in enumerate(ts):
  contacts[f'layer_{i}/body']=len(t.overlap(bt));contacts[f'layer_{i}/self']=len(selfpairs(t,[set(x)for x in B[i+1][1]]))
  for j in range(i):contacts[f'layer_{i}/layer_{j}']=len(t.overlap(ts[j]))
 # Residual contact results are recorded, never silently reported as pass.
 np.savez_compressed(folder/f'layer_qa_f{f:03}.npz',**cache);r={'frame':f,'source_frame':prev,'source_equivalence_mm':error,'actual_contacts':contacts};rows.append(r);print(r,flush=True)
out.write_text(json.dumps({'reused':rows,'missing':missing,'scope':'native geometry equivalence and independent evaluated contacts'},indent=2))
