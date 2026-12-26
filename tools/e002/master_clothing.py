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
def _seat_shape(skirt,rig,region=None,limits=None):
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
        low,high=limits or (min(v.co.z for v in skirt.data.vertices),max(v.co.z for v in skirt.data.vertices))
        skirt.shape_key_add(name='Basis');seat=skirt.shape_key_add(name='Sitting • posed lap and hem')
        for vi,(v,k) in enumerate(zip(skirt.data.vertices,seat.data)):
            if region is not None and region[vi]<=0:continue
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
                deform*=1/mass;target=deform.inverted_safe()@desired;k.co=v.co.lerp(target,region[vi]) if region is not None else target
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
    def garment_field(v,w):
        x,y,z=v;ax=abs(x)
        neck=1.249+.054*smooth(.035,.13,ax)+.025*smooth(-.045,.022,y)
        shoulder=1.38-.28*(ax-.17)
        blend=smooth(.155,.185,ax)
        collar=neck*(1-blend)+shoulder*blend
        side='l' if x>=0 else 'r'
        arm=rig.data.bones[side+'-upper_arm'];axis=(arm.tail_local-arm.head_local).normalized()
        along=(v-arm.head_local).dot(axis)
        arm_influence=sum(w.get(side+'-'+part,0.) for part in ('upper_arm','forearm','hand'))
        arm_blend=smooth(.15,.72,arm_influence)
        # Short sleeve opening lies perpendicular to its own humerus,
        # preserving the V11 torso contour and exact interpolated weights.
        sleeve=(.252-ax)*(1-arm_blend)+(.115-along)*arm_blend
        return min(z-.825,collar-z,sleeve)
    topv=[];topf=[];topw=[];top_index={}
    def blouse_point(p,w):
        key=tuple(round(q,7) for q in p)
        if key not in top_index:
            top_index[key]=len(topv);topv.append(p.copy());topw.append(w)
        return top_index[key]
    for poly in faces:
        ring=[]
        for k in poly:
            p=verts[k];w=_weights(body,[k],p);ring.append((p,w,garment_field(p,w)))
        if not any(d>=0 for p,w,d in ring):continue
        out=[]
        for (p,w,d),(q,x,e) in zip(ring,ring[1:]+ring[:1]):
            if d>=0:out.append((p,w))
            if (d>=0)!=(e>=0):
                t=d/(d-e);out.append((p.lerp(q,t),{k:w.get(k,0.)*(1-t)+x.get(k,0.)*t for k in set(w)|set(x)}))
        face=[blouse_point(p,w) for p,w in out]
        if len(set(face))>=3:topf.append(face)
    top=_mesh(body,objects,'Lakshmi connected fitted blouse',topv,topf,[blouse],topw,rig)
    # Match the actor's skinning method exactly: dual-quaternion cloth on a
    # linear-skinned body can diverge at the same weighted shoulder vertex.
    skinmod=next(m for m in body.modifiers if m.type=='ARMATURE')
    next(m for m in top.modifiers if m.type=='ARMATURE').use_deform_preserve_volume=skinmod.use_deform_preserve_volume
    # Fitted blouse tracks the existing body EXACTLY. Projecting a skinned
    # shell to unrelated nearest arm/chest faces caused clustered foldovers.
    # Offset the paired body topology along its post-skin normal instead.
    edges={}
    for face in topf:
        for a,b in zip(face,face[1:]+face[:1]):
            k=tuple(sorted((a,b)));edges[k]=edges.get(k,0)+1
    cuffids={k for e,count in edges.items() if count==1 for k in e if abs(topv[k].x)>.167}
    if cuffids:
        cuff=top.vertex_groups.new(name='Tailored sleeve boundary')
        cuff.add(list(cuffids),1.,'REPLACE')
        sm=top.modifiers.new('Soften connected cuff edge','SMOOTH');sm.vertex_group=cuff.name;sm.factor=.18;sm.iterations=1
    # Pull only the cut collar lip closer to its anatomically paired skin.
    # Physical clearance fades from ~2.8 mm at the neckline to 7 mm on
    # the panel; no nearest-surface projection or extra body inflation.
    neckids={k for e,count in edges.items() if count==1 for k in e if abs(topv[k].x)<.157 and topv[k].z>1.20}
    adjtop={i:set() for i in range(len(topv))}
    for f in topf:
        for a,b in zip(f,f[1:]+f[:1]):adjtop[a].add(b);adjtop[b].add(a)
    nearneck={j for k in neckids for j in adjtop[k]}-neckids
    fit=top.vertex_groups.new(name='Close fitted collar seam')
    fit.add(list(range(len(topv))),1.,'REPLACE')
    if neckids:fit.add(list(neckids),.40,'REPLACE')
    if nearneck:fit.add(list(nearneck),.72,'REPLACE')
    sub=top.modifiers.new('Soft sleeve opening subdivision','SUBSURF');sub.levels=1;sub.render_levels=1
    # Modest fabric relaxation over central bust, rather than imprinting
    # every tiny body-topology detail. Keep the underlying identity intact.
    bust=top.vertex_groups.new(name='Central blouse fabric smooth')
    for i,(x,y,z) in enumerate(topv):
        w=smooth(.025,.045,abs(x))*(1-smooth(.115,.15,abs(x)))*(1-smooth(-.025,.015,y))*smooth(.99,1.05,z)*(1-smooth(1.145,1.205,z))
        if w>0:bust.add([i],w,'REPLACE')
    relax=top.modifiers.new('Modest bust fabric relaxation','SMOOTH')
    relax.factor=.28;relax.iterations=3;relax.vertex_group=bust.name
    dis=top.modifiers.new('Paired skin normal fabric clearance','DISPLACE')
    dis.direction='NORMAL';dis.strength=.007;dis.mid_level=0.;dis.vertex_group=fit.name
    sol=top.modifiers.new('Fitted blouse physical thickness','SOLIDIFY');sol.thickness=.0018;sol.offset=1.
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
    lowerfaces=[f for f in faces if max(verts[k].z for k in f)<1.03 and max(abs(verts[k].x) for k in f)<.263]
    lowerbvh=BVHTree.FromPolygons(verts,lowerfaces,all_triangles=False)
    sv=[];sw=[]
    upper=max(v.co.z for v in old_skirt.data.vertices)
    for v in old_skirt.data.vertices:
        x,y,z=v.co;t=smooth(upper-.19,upper-.025,z)
        angle=math.atan2(y+.035,x)
        front=max(0.,-math.sin(angle));fold=.0035*math.cos(9*angle+.9*z)*(1-t)
        pleat=.011*front**5*(1+math.cos(x*125))*(1-.75*t)
        scale=1.025-.035*t
        back=max(0.,math.sin(angle));yscale=scale+.025-.105*back**3
        q=Vector((x*scale+fold*math.cos(angle),-.035+(y+.035)*yscale+fold*math.sin(angle)-pleat,z))
        pelvis=.92-.30*(1-smooth(.19,.82,z));leg=1-pelvis;left=.50+.22*(2*smooth(-.10,.10,x)-1);shin=.50*(1-smooth(.22,.61,z))
        w={'pelvis':pelvis,'l-thigh':leg*left*(1-shin),'r-thigh':leg*(1-left)*(1-shin),'l-shin':leg*left*shin,'r-shin':leg*(1-left)*shin}
        anchor=smooth(.64,.82,z)
        if anchor>0:
            radial=Vector((math.cos(angle),math.sin(angle),0))
            mid=Vector((0,-.035,z))
            hit,n,idx,d=lowerbvh.ray_cast(mid+radial*.65,-radial,1.3)
            if hit is not None:
                ease=.010+.024*(1-smooth(.76,.93,z))
                q=q.lerp(hit+n.normalized()*ease,anchor)
                tied=_weights(body,lowerfaces[idx],hit,False)
                w={key:val*(1-anchor) for key,val in w.items()}
                for key,val in tied.items():w[key]=w.get(key,0)+val*anchor
        sv.append(tuple(q));sw.append(w)
    skirt_faces=[list(p.vertices) for p in old_skirt.data.polygons]
    skirt_bvh=BVHTree.FromPolygons([Vector(v) for v in sv],skirt_faces,all_triangles=False)
    def skirt_layer(x,z,back):
        side=1 if back else -1
        pt,n,idx,d=skirt_bvh.ray_cast(Vector((x,side,z)),Vector((0,-side,0)),2)
        return (pt+n.normalized()*.010) if pt is not None else None
    # Continuous, surface-paired fabric strip. Clip the actual body's
    # connected triangles at an analytic crossover line. This uses the
    # actor's own skin weights rather than a grid snapping to arbitrary
    # posed arm/chest faces, preventing cauliflower foldovers and trim tears.
    def strip(v):
        x,y,z=v
        t=smooth(.855,1.284,z)
        # Linear rising diagonal on chest; smoothly joins fixed rear strip
        # at shoulder. The side transition is at the torso mid-plane.
        diag=-.115+.217*max(0.,min(1.,(z-.855)/.429))
        rear=.101
        back=smooth(-.015,.065,y)
        cx=diag*(1-back)+rear*back
        half=.066-.019*t
        cross=(x-cx)/half
        bottom=(.851*(1-back)+.825*back)
        # Avoid neck/arm faces outside the shoulder bridge.
        field=min(half*(1-abs(cross)),z-bottom,1.322-z)
        return field,cross
    pv=[];pw=[];pf=[];param=[];index={}
    bf=[]
    body.data.calc_loop_triangles()
    for tr in body.data.loop_triangles:
        ids=list(tr.vertices)
        if min(verts[k].z for k in ids)<.78 or max(verts[k].z for k in ids)>1.36 or max(abs(verts[k].x) for k in ids)>.225:continue
        bf.append(ids)
    def vertex(p,w,u):
        key=tuple(round(q,7) for q in p)
        if key not in index:
            index[key]=len(pv);pv.append(p.copy());pw.append(w);param.append(max(0.,min(1.,.5+.5*u)))
        return index[key]
    for ids in bf:
        ring=[]
        for k in ids:
            p=verts[k];d,u=strip(p);ring.append((p,_weights(body,[k],p),d,u))
        out=[]
        for start,finish in zip(ring,ring[1:]+ring[:1]):
            p,w,d,u=start;q,x,e,v=finish
            if d>=0:out.append(start)
            if (d>=0)!=(e>=0):
                t=d/(d-e)
                r=p.lerp(q,t);rw={k:w.get(k,0)*(1-t)+x.get(k,0)*t for k in set(w)|set(x)}
                out.append((r,rw,0.,u*(1-t)+v*t))
        if len(out)>=3:
            f=[vertex(p,w,u) for p,w,d,u in out]
            if len(set(f))>=3:pf.append(f)
    # A short free-hanging rear tail is sewn to the same surface boundary,
    # not a detached rigid plate. It settles over the upper skirt, preserves
    # the width/border coordinate, and follows pelvis rather than arm.
    edges={};dirs={}
    for f in pf:
        for a,b in zip(f,f[1:]+f[:1]):
            e=tuple(sorted((a,b)));edges[e]=edges.get(e,0)+1;dirs[e]=(a,b)
    tail_edges=[dirs[e] for e,count in edges.items() if count==1 and all(pv[k].y>.015 and pv[k].z<.86 for k in e)]
    nextrows={};tail_fix={}
    for j in range(1,5):
        for k in {q for e in tail_edges for q in e}:
            t=j/4;v=pv[k].copy();v.z-=.135*t
            sk=skirt_layer(v.x,v.z,True)
            if sk is not None:
                # start at real panel boundary, ease over actual skirt curve.
                v.y=v.y*(1-t)+sk.y*t
            else:v.y+=.010*t
            key=(j,k);nextrows[key]=len(pv);tail_fix[len(pv)]=min(1.,t*2);pv.append(v);param.append(param[k])
            w={name:val*(1-.85*t) for name,val in pw[k].items()};w['pelvis']=w.get('pelvis',0.)+.85*t;pw.append(w)
        for a,b in tail_edges:
            p0=a if j==1 else nextrows[(j-1,a)];p1=b if j==1 else nextrows[(j-1,b)]
            pf.append((p1,p0,nextrows[(j,a)],nextrows[(j,b)]))
    if not pv:raise RuntimeError('Pallu topology clip yielded no surface')
    ma=cloth.copy();ma.name='Continuous pallu cloth and woven gold edging'
    nt=ma.node_tree
    bs=nt.nodes.get('Principled BSDF')
    attr=nt.nodes.new('ShaderNodeAttribute');attr.attribute_name='Master pallu width'
    ramp=nt.nodes.new('ShaderNodeValToRGB');rr=ramp.color_ramp
    green=tuple(cloth.diffuse_color);gold=tuple(border.diffuse_color)
    rr.elements[0].position=0.;rr.elements[0].color=gold
    rr.elements[1].position=1.;rr.elements[1].color=gold
    for t,c in ((.09,gold),(.105,green),(.895,green),(.91,gold)):
        el=rr.elements.new(t);el.color=c
    nt.links.new(attr.outputs['Fac'],ramp.inputs[0]);nt.links.new(ramp.outputs[0],bs.inputs['Base Color'])
    drape=_mesh(body,objects,'Lakshmi continuous waist shoulder pallu',pv,pf,[ma],pw,rig)
    skinmod=next(m for m in body.modifiers if m.type=='ARMATURE')
    next(m for m in drape.modifiers if m.type=='ARMATURE').use_deform_preserve_volume=skinmod.use_deform_preserve_volume
    at=drape.data.attributes.new(name='Master pallu width',type='FLOAT',domain='POINT')
    for v,u in zip(at.data,param):v.value=u
    # Smooth only paired fabric surface, then offset outward as one mid-sheet.
    sub=drape.modifiers.new('Continuous cloth smooth surface','SUBSURF');sub.levels=1;sub.render_levels=1
    dis=drape.modifiers.new('Pallu above fitted blouse','DISPLACE');dis.direction='NORMAL';dis.strength=.012;dis.mid_level=0.
    relief=drape.vertex_groups.new(name='Subtle gravity fold relief')
    for i,(p,u) in enumerate(zip(pv,param)):
        if .10<u<.90:
            amp=.35+.55*(.5+.5*math.cos(5*math.pi*u))
            if p.y>.02:amp=min(1.,amp+.10)
            relief.add([i],amp,'REPLACE')
    fold=drape.modifiers.new('Soft physical cloth ridges','DISPLACE');fold.direction='NORMAL';fold.strength=.0035;fold.mid_level=0.;fold.vertex_group=relief.name
    # Small front gold trim margin at the central bust/upper waist only.
    trim=drape.vertex_groups.new(name='Front woven edge clearance')
    for i,(p,u) in enumerate(zip(pv,param)):
        w=(1-smooth(.06,.16,min(u,1-u)))*(1-smooth(-.02,.03,p.y))*smooth(.94,1.01,p.z)*(1-smooth(1.18,1.24,p.z))
        if w>0:trim.add([i],w,'REPLACE')
    tm=drape.modifiers.new('Localized front border layer margin','DISPLACE')
    tm.direction='NORMAL';tm.strength=.0015;tm.mid_level=0.;tm.vertex_group=trim.name
    # Reuse CC0 helper skirt topology; maintain hem/waist with smooth pelvis/leg weights.
    skirt=_mesh(body,objects,'Lakshmi waist wrap and gravity pleats',sv,[list(p.vertices) for p in old_skirt.data.polygons],[cloth,border],sw,rig,[p.material_index for p in old_skirt.data.polygons])
    _seat_shape(skirt,rig)
    _collision_mod(skirt,proxy,.008,1,.0028)
    # The wrap's upper rim must follow the actual bending waist, not the
    # nearby hands or forearms that contact the waist during the thread scene.
    # Only connected torso/hip faces from the real body, with exact skin
    # weights, can serve as this narrow post-skin fitting target.
    waist_names={'pelvis','spine-1','spine-2','spine-3','spine-4'}
    def is_waist_vertex(i):
        p=verts[i]
        return (.77<p.z<1.105 and abs(p.x)<.22 and
                sum(w for n,w in _weights(body,[i],p).items() if n in waist_names)>.72)
    waist_faces=[f for f in faces if all(is_waist_vertex(i) for i in f)]
    if not waist_faces:raise RuntimeError('No independent waist guide faces')
    waist_ids=sorted({i for f in waist_faces for i in f});waist_map={i:j for j,i in enumerate(waist_ids)}
    guide=_mesh(body,objects,'Lakshmi waist-only connected skin guide',
                [verts[i] for i in waist_ids],[[waist_map[i] for i in f] for f in waist_faces],
                [],[_weights(body,[i],verts[i]) for i in waist_ids],rig)
    guide.hide_render=True;guide.hide_select=True;guide.display_type='WIRE'
    next(m for m in guide.modifiers if m.type=='ARMATURE').use_deform_preserve_volume=skinmod.use_deform_preserve_volume
    # Detect actual upper boundary edge loops, never infer from frame pose.
    rim_edges={};adj={i:set() for i in range(len(sv))}
    for f in skirt_faces:
        for a,b in zip(f,f[1:]+f[:1]):
            k=tuple(sorted((a,b)));rim_edges[k]=rim_edges.get(k,0)+1
            adj[a].add(b);adj[b].add(a)
    rim={i for e,num in rim_edges.items() if num==1 for i in e if sv[i][2]>upper-.10}
    if not rim:raise RuntimeError('No top wrap boundary ring')
    rim_group=skirt.vertex_groups.new(name='Tailored anatomical waist rim')
    rim_group.add(list(rim),1.,'REPLACE')
    nxt={j for i in rim for j in adj[i]}-rim
    if nxt:rim_group.add(list(nxt),.48,'REPLACE')
    next2={j for i in nxt for j in adj[i]}-rim-nxt
    if next2:rim_group.add(list(next2),.10,'REPLACE')
    # Fade this upright tailoring correction out whenever the actual seated
    # lap shape becomes active. Otherwise nearest torso targets can pull the
    # corrected upper ring through the deeply flexed thigh/pelvis geometry.
    zero=skirt.vertex_groups.new(name='No seated rim deformation')
    fade=skirt.modifiers.new('Fade standing waist fit during seated corrective','VERTEX_WEIGHT_MIX')
    fade.vertex_group_a=rim_group.name;fade.vertex_group_b=zero.name;fade.default_weight_b=0.
    fade.mix_mode='MUL';fade.mix_set='A';fade.mask_constant=0.
    fc=fade.driver_add('mask_constant');dv=fc.driver;dv.type='SCRIPTED'
    for name,bone in [('lf','l-thigh'),('rt','r-thigh')]:
        var=dv.variables.new();var.name=name;var.type='TRANSFORMS';target=var.targets[0]
        target.id=rig;target.bone_target=bone;target.transform_type='ROT_X';target.transform_space='LOCAL_SPACE'
    dv.expression='min(1,max(0,(-lf-rt-.22)/.8))'
    skirt.modifiers.move(len(skirt.modifiers)-1,len(skirt.modifiers)-2)
    wfix=skirt.modifiers.new('Only waist rim follows connected torso','SHRINKWRAP')
    wfix.target=guide;wfix.vertex_group=rim_group.name;wfix.wrap_method='NEAREST_SURFACEPOINT';wfix.wrap_mode='ABOVE_SURFACE';wfix.offset=.010
    # Fit before physical thickness; retain lower-body and seated corrections.
    skirt.modifiers.move(len(skirt.modifiers)-1,len(skirt.modifiers)-2)
    hem=skirt.modifiers.new('Tailored waist lip edge smoothing','SMOOTH')
    hem.factor=.38;hem.iterations=2;hem.vertex_group=rim_group.name
    skirt.modifiers.move(len(skirt.modifiers)-1,len(skirt.modifiers)-2)
    margin=skirt.modifiers.new('Tailored waist lip physical seam clearance','DISPLACE')
    margin.direction='NORMAL';margin.strength=.0015;margin.mid_level=0.;margin.vertex_group=rim_group.name
    skirt.modifiers.move(len(skirt.modifiers)-1,len(skirt.modifiers)-2)
    # Actual A knee slit is a sharply turned surface normal, not skin or a
    # topology hole. Relax only the rest-mapped front-left patch (x-.073,
    # z.518), on the final single midsurface, without extra outward volume.
    foldfix=skirt.vertex_groups.new(name='Localized knee crease relaxation')
    for i,(x,y,z) in enumerate(sv):
        knee_w=(1-smooth(.035,.070,abs(x+.073)))*(1-smooth(.06,.11,abs(z-.518)))
        # Cut24 stove-lit thigh dent ray maps to rest x+.064,z.669.
        thigh_w=(1-smooth(.035,.072,abs(x-.064)))*(1-smooth(.055,.105,abs(z-.669)))
        w=max(knee_w,thigh_w)*(1-smooth(-.065,-.035,y))
        if w>0:foldfix.add([i],w,'REPLACE')
    fadeK=skirt.modifiers.new('Fade knee relaxation in seated pose','VERTEX_WEIGHT_MIX')
    fadeK.vertex_group_a=foldfix.name;fadeK.vertex_group_b=zero.name;fadeK.default_weight_b=0.
    fadeK.mix_mode='MUL';fadeK.mix_set='A';fadeK.mask_constant=0.
    fc=fadeK.driver_add('mask_constant');dv=fc.driver;dv.type='SCRIPTED'
    for name,bone in [('lf','l-thigh'),('rt','r-thigh')]:
        var=dv.variables.new();var.name=name;var.type='TRANSFORMS';target=var.targets[0]
        target.id=rig;target.bone_target=bone;target.transform_type='ROT_X';target.transform_space='LOCAL_SPACE'
    dv.expression='min(1,max(0,(-lf-rt-.22)/.8))'
    skirt.modifiers.move(len(skirt.modifiers)-1,len(skirt.modifiers)-2)
    knee=skirt.modifiers.new('Localized knee fold relaxation','SMOOTH')
    knee.factor=.60;knee.iterations=6;knee.vertex_group=foldfix.name
    skirt.modifiers.move(len(skirt.modifiers)-1,len(skirt.modifiers)-2)
    # Rear continuation is still one sewn panel. Its hanging lower edge follows
    # the evaluated wrap itself, rather than the uncorrected rest skirt or an
    # inflated independent pelvis shell. Keep a small blend across the sewn
    # waist seam and physically separate both fabric layers by 4 mm.
    if tail_fix:
        tail_group=drape.vertex_groups.new(name='Rear pallu wrap following')
        for i,p in enumerate(pv):
            # Upper wrap overlaps the rear drape before its sewn extension;
            # carry the actual continuous strip outward at the overlap too,
            # not just the final rows. No buried segment or detached flap.
            if p.y>.015 and p.z<.985:
                value=max(0.,min(1.,(.985-p.z)/.055))
                if value>0:tail_group.add([i],value,'REPLACE')

        swrap=drape.modifiers.new('Rear pallu follows evaluated saree wrap','SHRINKWRAP')
        # Use the single outward-normal wrap midsurface, not its two-sided
        # finished thickness (whose inner face can trap the drape).
        carrier=skirt.copy();carrier.name='Rear drape wrap midsurface carrier'
        skirt.users_collection[0].objects.link(carrier);objects.append(carrier);carrier.hide_render=True
        carrier.hide_select=True;carrier.display_type='WIRE'
        for mod in list(carrier.modifiers):
            if mod.type=='SOLIDIFY':carrier.modifiers.remove(mod)
        swrap.target=carrier;swrap.vertex_group=tail_group.name
        swrap.wrap_method='NEAREST_SURFACEPOINT';swrap.wrap_mode='OUTSIDE';swrap.offset=.012
    sol=drape.modifiers.new('Pallu physical thickness','SOLIDIFY');sol.thickness=.0024;sol.offset=1.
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
    from true_saree import rebuild
    LAST_CLOTHING_RESULT=rebuild(body,objects,rig,{'body_proxy':proxy,'blouse':top,'pallu':drape,'skirt':skirt})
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
