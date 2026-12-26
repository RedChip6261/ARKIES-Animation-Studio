import bpy,numpy as np,json,collections
from pathlib import Path
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;exec((P/'coherent_solver_defs.py').read_text())
center=np.array([-.026,-.161,.918]);s.frame_set(40);bpy.context.view_layer.update();last=cloth.modifiers.find('Native coherent shoulder residual before thickness');pre,pf,*_=evaluated(cloth,last);v,f,*_=evaluated(cloth)
def pairs(v,f):
 sel=f[np.linalg.norm(v[f].mean(1)-center,axis=1)<.085];bb=bvh(v,sel);a=np.array(bb.overlap(bb),dtype=np.int32).reshape(-1,2);a=a[a[:,0]<a[:,1]];a=a[~np.any(sel[a[:,0]][:,:,None]==sel[a[:,1]][:,None,:],axis=(1,2))]
 return sel[a]
q=pairs(v,f);preq=pairs(pre,pf);n=len(pre);cnt=collections.Counter();details=[]
for a,b in q:
 def layer(x):return 'outer' if (x<n).all() else 'inner' if (x>=n).all() else 'rim'
 l=tuple(sorted([layer(a),layer(b)]));cnt[l]+=1;details.append({'a':a.tolist(),'b':b.tolist(),'layer':l,'center':((v[a].mean(0)+v[b].mean(0))/2).tolist()})
sol=cloth.modifiers[-1];print('PRE',len(preq),'POST',len(q),'CATS',cnt,'thickness',sol.thickness,'offset',sol.offset,'group',sol.vertex_group,'clamp',sol.thickness_clamp,flush=True)
(P/'body_self_classification_f40.json').write_text(json.dumps({'pre_pairs':len(preq),'post_pairs':len(q),'classes':{str(k):x for k,x in cnt.items()},'details':details,'thickness':sol.thickness,'offset':sol.offset,'existing_vertex_group':sol.vertex_group},indent=2))
