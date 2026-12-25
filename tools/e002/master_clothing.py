"""E002 reusable collision-aware elderly sari. Rest geometry in metres/Y-front.
No screen-space hiding: a fitted shell, continuous front-over-shoulder-back
pallu, pleated wrap and post-skin collision correction against full body proxy.
"""
import math
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

def smooth(a,b,x):
    t=max(0.,min(1.,(x-a)/(b-a)));return t*t*(3-2*t)

def _weights(body, ids, p, restricted=False):
    w={}
    for i in ids:
        v=body.data.vertices[i]; d=1/max(.002,(v.co-p).length)**2
        for g in v.groups:
            n=body.vertex_groups[g.group].name
            if restricted and n not in ('pelvis','spine-4','spine-3','spine-2','spine-1','neck'):continue
            w[n]=w.get(n,0)+d*g.weight
    total=sum(w.values())
    return {n:x/total for n,x in w.items()} if total else {'spine-2':1.}

def _apply_weights(ob, maps, rig):
    for n in rig.data.bones.keys():
        g=ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n)
    for v,weights in zip(ob.data.vertices,maps):
        for g in list(v.groups):ob.vertex_groups[g.group].remove([v.index])
        for n,w in weights.items():
            if w>1e-4 and ob.vertex_groups.get(n):ob.vertex_groups[n].add([v.index],w,'REPLACE')
    mod=ob.modifiers.new('Cloth stable body skin','ARMATURE');mod.object=rig;mod.use_deform_preserve_volume=True

def _mesh(body,objects,name,verts,faces,materials,weights,rig,material_ids=None):
    m=bpy.data.meshes.new(name);m.from_pydata(verts,[],faces);m.update()
    o=bpy.data.objects.new(name,m);body.users_collection[0].objects.link(o);objects.append(o)
    for ma in materials:m.materials.append(ma)
    for f in m.polygons:
        f.use_smooth=True
        if material_ids:f.material_index=material_ids[f.index]
    _apply_weights(o,weights,rig)
    return o

def _surface_proxy(body,objects,rig):
    o=body.copy();o.data=body.data.copy();o.name='Lakshmi master collision reference • full unmasked skin'
    body.users_collection[0].objects.link(o);objects.append(o)
    for m in list(o.modifiers):
        if m.type!='ARMATURE':o.modifiers.remove(m)
    o.hide_render=True;o.display_type='WIRE';o.hide_select=True
    return o

def _clearance_nodes(ob,proxy,margin):
    """Evaluated full-body signed nearest-surface clearance, including outside
    vertices closer than margin; leave all farther cloth points untouched."""
    g=bpy.data.node_groups.new(ob.name+' minimum clearance','GeometryNodeTree')
    g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    n=g.nodes;l=g.links
    gi=n.new('NodeGroupInput');go=n.new('NodeGroupOutput')
    pos=n.new('GeometryNodeInputPosition');normal=n.new('GeometryNodeInputNormal')
    target=n.new('GeometryNodeObjectInfo');target.transform_space='RELATIVE';target.inputs['Object'].default_value=proxy
    proximity=n.new('GeometryNodeProximity');proximity.target_element='FACES'
    l.new(target.outputs['Geometry'],proximity.inputs[0]);l.new(pos.outputs[0],proximity.inputs['Sample Position'])
    sample=n.new('GeometryNodeSampleNearestSurface');sample.data_type='FLOAT_VECTOR'
    l.new(target.outputs['Geometry'],sample.inputs['Mesh']);l.new(normal.outputs[0],sample.inputs['Value']);l.new(pos.outputs[0],sample.inputs['Sample Position'])
    diff=n.new('ShaderNodeVectorMath');diff.operation='SUBTRACT';l.new(pos.outputs[0],diff.inputs[0]);l.new(proximity.outputs['Position'],diff.inputs[1])
    normalise=n.new('ShaderNodeVectorMath');normalise.operation='NORMALIZE';l.new(sample.outputs['Value'],normalise.inputs[0])
    dot=n.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';l.new(diff.outputs[0],dot.inputs[0]);l.new(normalise.outputs[0],dot.inputs[1])
    less=n.new('ShaderNodeMath');less.operation='LESS_THAN';less.inputs[1].default_value=margin;l.new(dot.outputs['Value'],less.inputs[0])
    scale=n.new('ShaderNodeVectorMath');scale.operation='SCALE';scale.inputs['Scale'].default_value=margin;l.new(normalise.outputs[0],scale.inputs[0])
    add=n.new('ShaderNodeVectorMath');add.operation='ADD';l.new(proximity.outputs['Position'],add.inputs[0]);l.new(scale.outputs[0],add.inputs[1])
    st=n.new('GeometryNodeSetPosition');l.new(gi.outputs['Geometry'],st.inputs['Geometry']);l.new(less.outputs[0],st.inputs['Selection']);l.new(add.outputs[0],st.inputs['Position']);l.new(st.outputs[0],go.inputs['Geometry'])
    m=ob.modifiers.new('Minimum signed body clearance','NODES');m.node_group=g

def _collision_mod(ob,proxy,offset=.004,sub=1,thickness=.0021):
    if sub:
        s=ob.modifiers.new('Fine woven surface','SUBSURF');s.levels=sub;s.render_levels=sub
    c=ob.modifiers.new('Post-skin body collision clearance','SHRINKWRAP')
    c.target=proxy;c.wrap_method='NEAREST_SURFACEPOINT';c.wrap_mode='OUTSIDE';c.offset=offset+.006
    if thickness:
        # Correct the single cloth mid-surface first. Solidifying earlier
        # projects both layers onto the same contact shell and z-fights.
        ss=ob.modifiers.new('Collision refinement before thickness','SUBSURF');ss.subdivision_type='SIMPLE';ss.levels=2 if 'waist wrap' in ob.name else 1;ss.render_levels=ss.levels
        cc=ob.modifiers.new('Final outside clearance','SHRINKWRAP');cc.target=proxy;cc.wrap_method='NEAREST_SURFACEPOINT';cc.wrap_mode='OUTSIDE';cc.offset=.009
        _clearance_nodes(ob,proxy,.018 if 'waist wrap' in ob.name else .014)
        t=ob.modifiers.new('Fabric thickness after clearance','SOLIDIFY');t.thickness=thickness;t.offset=0


def fit_bangles(body,objects):
    """Measure the actual elder wrist and center each rigid ornament on the
    proximal forearm. Caller must parent these to l-/r-forearm, not hand."""
    rig=next(o for o in objects if o.type=='ARMATURE')
    for side in ('l','r'):
        bone=rig.data.bones[side+'-forearm'];axis=(bone.tail_local-bone.head_local).normalized()
        orient=axis.to_track_quat('Z','Y');u=orient@Vector((1,0,0));v=orient@Vector((0,1,0))
        rings=sorted((o for o in objects if o.name.startswith(side+' aged brass')),key=lambda o:o.name)
        for j,o in enumerate(rings):
            c=bone.tail_local-axis*(.013+.010*j)
            coords=[]
            for pt in body.data.vertices:
                q=pt.co-c
                if abs(q.dot(axis))<.014 and (q-axis*q.dot(axis)).length<.075:
                    coords.append((q.dot(u),q.dot(v)))
            if len(coords)<4:continue
            au=sorted(a for a,b in coords);av=sorted(b for a,b in coords)
            lo=int(.04*(len(coords)-1));hi=int(.96*(len(coords)-1))
            uc=(au[lo]+au[hi])/2;vc=(av[lo]+av[hi])/2
            ru=max(.014,(au[hi]-au[lo])/2+.0039);rv=max(.014,(av[hi]-av[lo])/2+.0039)
            o.location=c+u*uc+v*vc;o.rotation_mode='QUATERNION';o.rotation_quaternion=orient
            o.scale=(min(1.28,ru/.027),min(1.28,rv/.027),.70)
            o['master_forearm_parent']=side+'-forearm'
def _seat_shape(skirt,rig):
    """Pose-space seated drape target, inverse-skinned to a reusable
    corrective shape. Seat pose uses anatomically forward thighs.
    Driver blends corrective as thighs flex; post-skin collision remains."""
    saved={p.name:p.matrix_basis.copy() for p in rig.pose.bones}
    try:
        for side in ('l','r'):
            p=rig.pose.bones[side+'-thigh'];p.rotation_mode='XYZ';p.rotation_euler[0]=-1.28
            p=rig.pose.bones[side+'-shin'];p.rotation_mode='XYZ';p.rotation_euler[0]=1.10
        bpy.context.view_layer.update()
        def midpoint(a,b):
            return (a+b)*.5
        hip=midpoint(rig.pose.bones['l-thigh'].head,rig.pose.bones['r-thigh'].head)+Vector((0,0,.105))
        knee=midpoint(rig.pose.bones['l-shin'].head,rig.pose.bones['r-shin'].head)
        ankle=midpoint(rig.pose.bones['l-foot'].head,rig.pose.bones['r-foot'].head)+Vector((0,0,.14))
        # A smooth Bezier spans the broad seated lap and drops to ankle level.
        def center(t):
            return ((1-t)**2)*hip+2*(1-t)*t*(knee+Vector((0,-.09,.035)))+t*t*ankle
        def tangent(t):
            return 2*(1-t)*(knee+Vector((0,-.09,.035))-hip)+2*t*(ankle-knee-Vector((0,-.09,.035)))
        mats={p.name:p.matrix@rig.data.bones[p.name].matrix_local.inverted() for p in rig.pose.bones}
        low=min(v.co.z for v in skirt.data.vertices);high=max(v.co.z for v in skirt.data.vertices)
        skirt.shape_key_add(name='Basis');seat=skirt.shape_key_add(name='Sitting • posed lap and hem')
        for v,k in zip(skirt.data.vertices,seat.data):
            x,y,z=v.co;t=max(0,min(1,(high-z)/max(.001,high-low)))
            c=center(t);tan=tangent(t);front=Vector((0,tan.z,-tan.y)).normalized()
            # The fabric extends all the way over both knees and opens before the feet.
            rr=y+.035
            width=1.09+.10*math.sin(math.pi*t)
            desired=c+Vector((x*width,0,0))-front*rr
            # Let the broad hanging lower cloth cover the forward shin, not taper into toes.
            desired.y-=.027*math.sin(math.pi*t)**2
            deform=Matrix(((0.,0.,0.,0.),)*4);mass=0.
            for g in v.groups:
                n=skirt.vertex_groups[g.group].name
                if n in mats and g.weight>0:
                    deform+=mats[n]*g.weight;mass+=g.weight
            if mass>.001:
                deform*=1/mass;k.co=deform.inverted_safe()@desired
        for mod in skirt.modifiers:
            if mod.type=='ARMATURE':mod.use_deform_preserve_volume=False
        fc=seat.driver_add('value');dv=fc.driver;dv.type='SCRIPTED'
        for name,bone in [('lf','l-thigh'),('rt','r-thigh')]:
            var=dv.variables.new();var.name=name;var.type='TRANSFORMS';target=var.targets[0]
            target.id=rig;target.bone_target=bone;target.transform_type='ROT_X';target.transform_space='LOCAL_SPACE'
        dv.expression='min(1,max(0,(-lf-rt-.22)/1.75))'
    finally:
        for name,matrix in saved.items():rig.pose.bones[name].matrix_basis=matrix
        bpy.context.view_layer.update()

def refine_clothing(body,objects):
    rig=next(o for o in objects if o.type=='ARMATURE')
    fit_bangles(body,objects)
    old_blouse=next(o for o in objects if o.name=='blouse')
    old_front=next(o for o in objects if o.name=='sari pleated diagonal pallu')
    old_tail=next(o for o in objects if o.name=='pallu trailing behind left shoulder')
    old_skirt=next(o for o in objects if o.name=='sari lower wrap - conformed cloth')
    cloth,border=old_front.data.materials[:2];blouse=old_blouse.data.materials[0]
    for o in (old_blouse,old_front,old_tail,old_skirt):o.hide_render=True;o.hide_viewport=True
    verts=[v.co.copy() for v in body.data.vertices]
    faces=[list(p.vertices) for p in body.data.polygons]
    proxy=_surface_proxy(body,objects,rig)
    # Real fitted blouse, constructed from connected skin topology (not painted clothing).
    def garment_vertex(v):
        x,y,z=v;ax=abs(x)
        collar=1.249+.054*smooth(.035,.13,ax)+.025*smooth(-.045,.022,y)
        if ax>.17:collar=1.38-.28*(ax-.17)
        return .825<z<collar and ax<.252
    selected=[p for p in body.data.polygons if all(garment_vertex(verts[k]) for k in p.vertices)]
    inds=sorted({k for f in selected for k in f.vertices});imap={k:i for i,k in enumerate(inds)}
    topv=[verts[k]+body.data.vertices[k].normal.normalized()*.0045 for k in inds]
    topf=[[imap[k] for k in f.vertices] for f in selected]
    topw=[_weights(body,[k],verts[k]) for k in inds]
    top=_mesh(body,objects,'Lakshmi connected fitted blouse',topv,topf,[blouse],topw,rig)
    # Match the actor's skinning method exactly: dual-quaternion cloth on a
    # linear-skinned body can diverge at the same weighted shoulder vertex.
    skinmod=next(m for m in body.modifiers if m.type=='ARMATURE')
    next(m for m in top.modifiers if m.type=='ARMATURE').use_deform_preserve_volume=skinmod.use_deform_preserve_volume
    # Smooth only the sleeve opening boundary, not the elderly body or
    # blouse silhouette. Its connected real topology remains editable.
    edges={}
    for face in topf:
        for a,b in zip(face,face[1:]+face[:1]):
            k=tuple(sorted((a,b)));edges[k]=edges.get(k,0)+1
    boundary={k for e,count in edges.items() if count==1 for k in e if abs(topv[k].x)>.167}
    cuff=top.vertex_groups.new(name='Tailored soft sleeve hem')
    if boundary:
        cuff.add(list(boundary),1.,'REPLACE')
        inner={k for e in edges for k in e if any(x in boundary for x in e)}-boundary
        if inner:cuff.add(list(inner),.35,'REPLACE')
        sm=top.modifiers.new('Smooth tailored sleeve opening','SMOOTH');sm.vertex_group=cuff.name;sm.factor=.42;sm.iterations=4
    _collision_mod(top,proxy,.006,1,.0016)
    # Torso-only surface rays: don't attach the pallu to a swinging forearm.
    torsop=[]
    for f in faces:
        if max(abs(verts[k].x) for k in f)<.207 and min(verts[k].z for k in f)>.78 and max(verts[k].z for k in f)<1.33:
            torsop.append(f)
    bvh=BVHTree.FromPolygons(verts,torsop,all_triangles=False)
    def probe(x,z,back):
        y=1 if back else -1
        # progressively narrow the outer shoulder ray, never reach arm surface.
        for _ in range(8):
            p,n,idx,d=bvh.ray_cast(Vector((x,y,z)),Vector((0,-y,0)),2)
            if p is not None:return p,n,torsop[idx]
            x*=.98;z=min(z,1.295)
        p,n,idx,d=bvh.find_nearest(Vector((x,.06 if back else -.08,z)))
        return p,n,torsop[idx]
    pv=[];pw=[];pf=[];mids=[];cols=19;rows=75
    # Three contiguous sections, no disconnected front/back overlay.
    for j in range(rows):
        t=j/(rows-1)
        for k in range(cols):
            u=k/(cols-1)-.5;wave=.0022*(.5+.5*math.cos(8*math.pi*u))
            if t<.50:
                s=t/.50;x=-.115+.217*s+u*(.125-.032*s);z=.875+.407*s-u*.038
                p,n,ids=probe(x,z,False);q=p+n.normalized()*(.009+wave)
            elif t<.64:
                s=(t-.50)/.14;x=.102+u*.093
                front,_,fi=probe(x,1.282-u*.042,False)
                back,_,bi=probe(x,1.282-u*.042,True)
                y=front.y*(1-s)+back.y*s
                q=Vector((x,y,max(front.z,back.z)+.017*math.sin(math.pi*s)+.009+wave))
                ids=fi+bi
            else:
                s=(t-.64)/.36;x=.102+u*(.093+.041*s);z=1.282-.415*s-u*.038
                p,n,ids=probe(x,z,True);q=p+n.normalized()*(.010+wave+.015*s*s)
            pv.append(q);pw.append(_weights(body,ids,q,True))
    for j in range(rows-1):
        for k in range(cols-1):
            i=j*cols+k;pf.append((i,i+1,i+cols+1,i+cols));mids.append(1 if k in (0,1,cols-3,cols-2) or j in (0,rows-2) else 0)
    drape=_mesh(body,objects,'Lakshmi continuous waist shoulder pallu',pv,pf,[cloth,border],pw,rig,mids)
    _collision_mod(drape,proxy,.005,1,.0026)
    # Reuse CC0 helper skirt topology; maintain hem/waist with smooth pelvis/leg weights.
    sv=[];sw=[]
    upper=max(v.co.z for v in old_skirt.data.vertices)
    for v in old_skirt.data.vertices:
        x,y,z=v.co;t=smooth(upper-.19,upper-.025,z)
        angle=math.atan2(y+.035,x)
        front=max(0.,-math.sin(angle));fold=.0035*math.cos(9*angle+.9*z)*(1-t)
        pleat=.019*front**5*math.cos(x*125)*(1-.75*t)
        scale=1.055-.045*t
        sv.append((x*scale+fold*math.cos(angle),-.035+(y+.035)*(scale+.035)+fold*math.sin(angle)-pleat,z))
        pelvis=.92-.30*(1-smooth(.19,.82,z));leg=1-pelvis;left=.50+.22*(2*smooth(-.10,.10,x)-1);shin=.50*(1-smooth(.22,.61,z))
        sw.append({'pelvis':pelvis,'l-thigh':leg*left*(1-shin),'r-thigh':leg*(1-left)*(1-shin),'l-shin':leg*left*shin,'r-shin':leg*(1-left)*shin})
    skirt=_mesh(body,objects,'Lakshmi waist wrap and gravity pleats',sv,[list(p.vertices) for p in old_skirt.data.polygons],[cloth,border],sw,rig,[p.material_index for p in old_skirt.data.polygons])
    _seat_shape(skirt,rig)
    _collision_mod(skirt,proxy,.004,1,.0028)
    # Never remove skin beneath an animated garment: a raised hem must
    # reveal real calves and knees. The unmasked proxy is still the
    # collision target; visible clipping remains a defect, not a mask trick.
    for m in (cloth,border,blouse):
        if not m.use_nodes:continue
        b=m.node_tree.nodes.get('Principled BSDF')
        if b:
            b.inputs['Roughness'].default_value=.88
            if 'Specular IOR Level' in b.inputs:b.inputs['Specular IOR Level'].default_value=.22
            if 'Sheen Weight' in b.inputs:b.inputs['Sheen Weight'].default_value=.14
            nt=m.node_tree
            noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=185;noise.inputs['Detail'].default_value=2
            bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.17;bump.inputs['Distance'].default_value=.0010
            nt.links.new(noise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],b.inputs['Normal'])
    global LAST_CLOTHING_RESULT
    LAST_CLOTHING_RESULT={'body_proxy':proxy,'blouse':top,'pallu':drape,'skirt':skirt}
    return LAST_CLOTHING_RESULT

def diagnostics(result,depsgraph):
    """Actual evaluated triangle overlap count, not a claim of zero silhouette clipping."""
    def tree(o):
        e=o.evaluated_get(depsgraph);me=e.to_mesh()
        try:
            v=[e.matrix_world@p.co for p in me.vertices]
            return BVHTree.FromPolygons(v,[list(p.vertices)for p in me.polygons])
        finally:e.to_mesh_clear()
    b=tree(result['body_proxy'])
    return {n:len(tree(o).overlap(b)) for n,o in result.items() if n!='body_proxy'}
