"""Recheck a native seated opening on selected frames, without rendering or writing a .blend."""
import bpy, numpy as np, json, sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cloth_patch import apply

def tree(v,faces):
    start=int(faces.min())
    return BVHTree.FromPolygons(v[start:faces.max()+1].tolist(),(faces-start).tolist(),all_triangles=True)

def geo(obj):
    e=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m=e.data
    m.calc_loop_triangles()
    f=np.empty((len(m.loop_triangles),3),np.int32)
    m.loop_triangles.foreach_get("vertices",f.ravel())
    v=np.empty((len(m.vertices),3),np.float32)
    m.vertices.foreach_get('co',v.ravel())
    return v@np.array(e.matrix_world.to_3x3()).T+np.array(e.matrix_world.translation),f

intervals={'210':[(31302,34662)],'218':[(36261,39621)],'229':[(45269,45869)],'230':[(45869,46469)],
           'hands':[(24399,26675),(28597,28839),(28927,29703)],'belt':[(43445,45269)],
           'shin':[(30750,31302),(35709,36261)],'vest':[(39621,41693)]}
solids=['Veranda capstone 2','Veranda capstone 3','Continuous veranda masonry base',
        'Staggered red stone riser.010','Staggered red stone riser.011','Staggered red stone riser.012',
        'Lakshmi unique elderly female body','Lakshmi continuous woven saree ribbon','Lakshmi connected fitted blouse',
        'Buttermilk work stool','l aged brass bangle','r aged brass bangle','l aged brass bangle.001','r aged brass bangle.001']

def audit(obj,scene):
    v,t=geo(obj)
    groups={k:t[np.logical_or.reduce([(t[:,0]>=a)&(t[:,0]<b) for a,b in r])] for k,r in intervals.items()}
    trees={k:tree(v,faces) for k,faces in groups.items()}
    fixed={name:tree(*geo(scene.objects[name])) for name in solids}
    contacts={}
    result={}
    for k in ('210','218','229','230'):
        for j,q in trees.items():
            if j<k: continue
            hits=trees[k].overlap(q)
            if j==k:
                hits=[(a,b) for a,b in hits if a<b and not set(groups[k][a]).intersection(groups[k][b])]
            result[k+'-'+j]=len(hits)
        a,b=intervals[k][0]
        sample=v[a:b]
        dz=sample[sample[:,1]>-.075,2]-.440
        result[k+'-seat']=int((dz<0).sum())
        result[k+'-min_height_mm']=round(1000*float(dz.min()),3) if len(dz) else None
        contacts[k]={name:len(trees[k].overlap(q)) for name,q in fixed.items()}
    contacts['saree_blouse_global_pairs']=len(fixed[solids[7]].overlap(fixed[solids[8]]))
    contacts['saree_skin']=len(fixed[solids[7]].overlap(fixed[solids[6]]))
    contacts['blouse_skin']=len(fixed[solids[8]].overlap(fixed[solids[6]]))
    return dict(metrics=result,contacts=contacts)

scene=bpy.context.scene
obj=apply()
mod=obj.modifiers['E002 seated dhoti • bend and seat clearance']
frames=[int(s) for s in sys.argv[sys.argv.index('--')+1:]] if '--' in sys.argv else [1]
assert frames and 1<=min(frames)<=max(frames)<=216
for frame in frames:
    scene.frame_set(frame)
    out={'frame':frame}
    for mode in ('before','after'):
        mod.show_viewport=(mode=='after')
        bpy.context.view_layer.update()
        out[mode]=audit(obj,scene)
    print('CLOTH_QA '+json.dumps(out,sort_keys=True),flush=True)
