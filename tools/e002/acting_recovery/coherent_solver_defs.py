import bpy, numpy as np, json, sys, math,time
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
from scipy import sparse
from scipy.sparse.linalg import spsolve, factorized
P=Path(__file__).resolve().parent
s=bpy.context.scene
cloth=next(o for o in s.objects if o.name.startswith('Lakshmi continuous woven') and not o.hide_render)
shirt=next(o for o in s.objects if o.name.startswith('Lakshmi connected fitted blouse'))
proxy=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'))
hero=next(o for o in s.objects if o.name.endswith('animated geometry'))
body=next(o for o in s.objects if o.name.startswith('Lakshmi unique'))
CENTER=np.array([-.030133853,-.20927236,1.052572012])
def evaluated(o,last=None,make_mesh=False):
    mods=[(m,m.show_viewport) for m in o.modifiers]
    if last is not None:
        for i,(m,v) in enumerate(mods):m.show_viewport=(i<=last)
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg); me=ev.to_mesh();me.calc_loop_triangles()
    v=np.empty((len(me.vertices),3),np.float32);me.vertices.foreach_get('co',v.ravel())
    mw=np.array(ev.matrix_world,dtype=float);v=v@mw[:3,:3].T+mw[:3,3]
    f=np.empty((len(me.loop_triangles),3),np.int32);me.loop_triangles.foreach_get('vertices',f.ravel())
    normals=np.empty((len(me.vertices),3),np.float32);me.vertices.foreach_get('normal',normals.ravel());normals=normals@np.linalg.inv(mw[:3,:3])
    normals=normals/np.maximum(np.linalg.norm(normals,axis=1,keepdims=True),1e-10)
    ed=np.empty((len(me.edges),2),np.int32);me.edges.foreach_get('vertices',ed.ravel())
    data=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=dg) if make_mesh else None
    ev.to_mesh_clear()
    for m,q in mods:m.show_viewport=q
    bpy.context.view_layer.update()
    return v,f,normals,ed,data

def bvh(v,f):
    # Retain indices for deterministic QA.
    return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
def self_local(v,f,center=CENTER,r=.12):
    sel=f[np.linalg.norm(v[f].mean(1)-center,axis=1)<r]
    bb=bvh(v,sel)
    return int(sum(a<c and not np.intersect1d(sel[a],sel[c]).size for a,c in bb.overlap(bb)))
def signs(v,b):
    # nearest actual skin triangle and signed perpendicular clearance.
    ret=[b.find_nearest(Vector(p)) for p in v]
    p=np.array([tuple(i[0]) for i in ret]);n=np.array([tuple(i[1]) for i in ret]);delta=v-p
    return np.einsum('ij,ij->i',delta,n),p,n
def adjacency(n,ed):
    rows=np.r_[ed[:,0],ed[:,1]];cols=np.r_[ed[:,1],ed[:,0]]
    A=sparse.coo_matrix((np.ones(len(rows)),(rows,cols)),shape=(n,n)).tocsr()
    deg=np.asarray(A.sum(1)).ravel();return sparse.diags(1/np.maximum(deg,1))@A

def local_mask(base,inner=.105,outer=.195):
    r=np.linalg.norm(base-CENTER,axis=1);t=np.clip((outer-r)/(outer-inner),0,1);return t*t*(3-2*t)
def count_pairs(v,f,ob,r=.12):
    pa=bvh(v,f).overlap(ob);return len(pa),int(sum(np.linalg.norm(v[f[a]].mean(0)-CENTER)<r for a,b in pa))
def solve(base,old,f,ed,obstacles,clear=0.004,inner=.105,outer=.195,steps=70,sm=.40,geom=.03,initial_smooth=50):
    A=adjacency(len(base),ed);w=local_mask(base,inner,outer);roi=np.flatnonzero(w>1e-5)
    d=old-base; init=d.copy()
    for j in range(initial_smooth):d+=(.52*w[:,None])*(A@d-d);d[w==0]=init[w==0]
    x=base+d
    # d smoothing across actual connected topology, obstacle correction becomes
    # a coherent field via graph diffusion; no independent hard snap.
    for k in range(steps):
        corr=np.zeros_like(x)
        for ob,margin,limit in obstacles:
            sd,p,n=signs(x[roi],ob)
            needed=np.maximum(0,margin-sd)
            if limit is not None:needed[np.linalg.norm(x[roi]-p,axis=1)>limit]=0
            current=corr[roi]
            extra=np.maximum(needed-np.einsum('ij,ij->i',current,n),0)
            corr[roi]=current+n*extra[:,None]
        # local correction in transition taper, smooth before applying
        for j in range(3):corr+=(.43*w[:,None])*(A@corr-corr);corr[w==0]=0
        x+=.85*w[:,None]*corr
        d=x-base;d+=sm*w[:,None]*(A@d-d)
        x=base+d
        if geom:x+=geom*w[:,None]*(A@x-x)
        x[w==0]=old[w==0]
    return x,w
def assign_candidate(o,base_mesh,worldverts,name):
    # actual fitted surface prior to thickness; original untouched in source.
    obj=bpy.data.objects.new(name,base_mesh)
    o.users_collection[0].objects.link(obj)
    obj.matrix_world=o.matrix_world.copy()
    mm=np.array(obj.matrix_world,dtype=float);loc=(worldverts-mm[:3,3])@np.linalg.inv(mm[:3,:3]).T
    base_mesh.vertices.foreach_set('co',loc.astype(np.float32).ravel());base_mesh.update()
    origmod=next(m for m in o.modifiers if m.type=='SOLIDIFY')
    q=obj.modifiers.new('Physical fabric thickness after coherent collision solve','SOLIDIFY')
    for k in ['thickness','offset','use_rim','use_even_offset','use_rim_only','material_offset','material_offset_rim','thickness_clamp']:
        setattr(q,k,getattr(origmod,k))
    return obj
def stats(v,f,name,skin_b,layer_b=None):
    p=count_pairs(v,f,skin_b); result={'skin':p[0],'skin_local':p[1],'self_local':self_local(v,f)}
    if layer_b:result['layer'],result['layer_local']=count_pairs(v,f,layer_b)
    print(name,result,flush=True)
    return result


