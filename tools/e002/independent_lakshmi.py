"""Retarget the existing independent elderly-female mesh to E002 joints.
This is an experimental replacement, not an approved production character."""
import bpy,math,numpy as np, pathlib, os,json,subprocess
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
def _smoothstep(a,b,x):
    t=max(0.,min(1.,(x-a)/(b-a)))
    return t*t*(3.-2.*t)

def _blend(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))

# Head proportion and skin landmarks are measured from the original CC0 mesh.
HEAD_X=1.115
HEAD_Z=1.115
HEAD_PIVOT=1.335
EYE_X=.02747032*HEAD_X
EYE_Z=HEAD_PIVOT+(1.42179239-HEAD_PIVOT)*HEAD_Z
MOUTH_Z=HEAD_PIVOT+(1.360-HEAD_PIVOT)*HEAD_Z

def _head_point(v):
    x,y,z=v
    t=_smoothstep(1.320,1.365,z)
    return Vector((x*(1+(HEAD_X-1)*t),y,HEAD_PIVOT+(z-HEAD_PIVOT)*(1+(HEAD_Z-1)*t)))

def _material(name,c,rough=.8):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*c,1)
    b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough
    return m

def _lid_curve(body,objects,bvh,name,coords,mat,radii):
    # A hand-shaped actual 3D eyelid or crease on the original skin surface.
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.resolution_u=2
    c.bevel_depth=1.;c.bevel_resolution=2
    spline=c.splines.new('POLY');spline.points.add(len(coords)-1)
    for p,xyz,r in zip(spline.points,coords,radii):
        x,z=xyz
        point,normal,index,d=bvh.ray_cast(Vector((x,-1.,z)),Vector((0,1,0)),2)
        if point is None:point=Vector((x,-.105,z))
        p.co=(*Vector((x,point.y-.00085,z)),1);p.radius=r
    o=bpy.data.objects.new(name,c);body.users_collection[0].objects.link(o);c.materials.append(mat);objects.append(o)
    return o

def _make_head(body,objects):
    # An original stylized elderly design sculpted from the existing topology.
    # No Krishna mesh, image cutout, or new shared body.
    original=[v.co.copy() for v in body.data.vertices]
    for v,co in zip(body.data.vertices,original):
        x,y,z=co;ax=abs(x);front=_smoothstep(.040,.101,-y)
        if z>1.325:
            # Wider expressive orbits, fuller upper cheeks, tapered feminine
            # jaw, shorter soft nose, and a quiet closed-mouth smile.
            jaw=math.exp(-((z-1.346)/.038)**2)*front
            cheek=math.exp(-((z-1.387)/.024)**2)*front
            x*=1-.145*jaw+.045*cheek
            tip=math.exp(-((ax/.017)**2+((z-1.391)/.021)**2))*front
            y+=.0085*tip
            side=1 if x>=0 else -1
            dx=abs(x)-.02747032;dz=z-1.42179239
            orb=math.exp(-((dx/.026)**4+(dz/.022)**4))*front*_smoothstep(.008,.019,ax)
            x+=side*dx*.47*orb
            z+=dz*.56*orb
            mouth=math.exp(-((ax/.032)**4+((z-1.360)/.013)**4))*front
            x*=1+.10*mouth
            z+=.0028*mouth*_smoothstep(.009,.025,ax)
            v.co=_head_point((x,y,z))
        elif .91<z<1.26:
            # Modest softly aged chest silhouette, no enlarged sculpted bust.
            bust=math.exp(-(((ax-.076)/.085)**2+((z-1.109)/.10)**2))*front
            v.co.y+=.014*bust
    body.data.update()
    # Broad eyes retain original mesh/actual eyeball. The original helper is
    # an ellipsoid; grow it to the opening, then maintain recessed placement.
    for o in list(objects):
        if any(tag in o.name for tag in ('soft grey eyebrow','age crease','age fold','swept silver strand')):
            o.hide_render=True;o.hide_viewport=True
        if 'original eyeball' in o.name:
            pts=o.data.vertices;cx=sum(v.co.x for v in pts)/len(pts);cz=sum(v.co.z for v in pts)/len(pts);cy=sum(v.co.y for v in pts)/len(pts)
            center=_head_point((cx,cy,cz))
            for v in pts:
                x,y,z=v.co
                v.co=(center.x+(x-cx)*HEAD_X*1.41,cy+(y-cy)*1.04*.99+.0017,center.z+(z-cz)*HEAD_Z*1.49)
            m=o.data.materials[0];b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(.84,.75,.56,1);b.inputs['Roughness'].default_value=.28
        elif 'warm iris' in o.name or ' pupil' in o.name:
            o.location=_head_point(o.location);o.location.y+=.0014
            o.scale.x*=1.49*HEAD_X;o.scale.z*=1.54*HEAD_Z;o.scale.y*=1.10
            ma=o.data.materials[0];b=ma.node_tree.nodes.get('Principled BSDF')
            b.inputs['Base Color'].default_value=(.075,.030,.012,1) if 'iris' in o.name else (.006,.003,.002,1)
            b.inputs['Roughness'].default_value=.23
        elif o.name=='bindi':
            o.location=_head_point(o.location);o.scale.x*=.83;o.scale.z*=.92
        elif 'scalp' in o.name:
            for v in o.data.vertices:v.co=_head_point(v.co)
        elif 'bun' in o.name:
            o.location=_head_point(o.location);o.scale.x*=1.19;o.scale.z*=1.1;o.scale.y*=1.12

    # Actual dark upper lid contour and soft expressive arched eyebrows.
    bvh=BVHTree.FromPolygons([v.co for v in body.data.vertices],[list(p.vertices)for p in body.data.polygons])
    lash=_material('Soft deep brown upper eyelid',(.047,.021,.012),.83)
    lower=_material('Warm elderly lower lid',(.123,.047,.023),.87)
    brow=_material('Silver-charcoal arched eyebrows',(.132,.112,.093),.80)
    wrinkle=_material('Subtle natural crease',(.28,.117,.058),.92)
    for side in (-1,1):
        # The broad almond contour follows a slightly higher outer corner.
        coords=[];radii=[]
        for j in range(25):
            t=j/24;u=t*2-1
            x=side*(EYE_X+u*.0206);z=EYE_Z+.0092*math.sin(math.pi*t)+.0018*u
            coords.append((x,z));radii.append(.00015+.00140*math.sin(math.pi*t)**.62)
        _lid_curve(body,objects,bvh,'Lakshmi upper lid',coords,lash,radii)
        coords=[];radii=[]
        for j in range(25):
            t=j/24;u=t*2-1
            coords.append((side*(EYE_X+u*.0206),EYE_Z-.0060*math.sin(math.pi*t)+.0018*u))
            radii.append(.00011+.00059*math.sin(math.pi*t))
        _lid_curve(body,objects,bvh,'Lakshmi lower lid',coords,lower,radii)
        coords=[];radii=[]
        for j in range(28):
            t=j/27;u=2*t-1
            z=EYE_Z+.019+.0074*math.sin(math.pi*t)-.0035*u
            coords.append((side*(EYE_X+u*.024),z));radii.append(.00030+.00205*math.sin(math.pi*t)**.58)
        _lid_curve(body,objects,bvh,'Hand-shaped silver brow',coords,brow,radii)
        # Short under-eye folds, expressive but not cartoon whiskers.
        for k in range(2):
            coords=[];radii=[]
            for j in range(16):
                t=j/15;coords.append((side*(EYE_X-.008+.031*t),EYE_Z-.013-k*.004+.003*t*t))
                radii.append(.000045+.00019*math.sin(math.pi*t))
            _lid_curve(body,objects,bvh,'Fine lower eye crease',coords,wrinkle,radii)
        # Glancing cheek smile fold, softly tapered.
        coords=[];radii=[]
        for j in range(17):
            t=j/16;coords.append((side*(.018+.017*t),MOUTH_Z+.022-.026*t))
            radii.append(.00006+.00026*math.sin(math.pi*t))
        _lid_curve(body,objects,bvh,'Soft smile fold',coords,wrinkle,radii)
    gold=_material('Worn golden ear studs',(.56,.32,.075),.38)
    gold.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=.68
    for side in (-1,1):
        z=HEAD_PIVOT+(1.368-HEAD_PIVOT)*HEAD_Z
        x=side*.075*HEAD_X
        point,normal,index,d=bvh.ray_cast(Vector((x,-1,z)),Vector((0,1,0)),2)
        if point is None:
            x*=.94;point,normal,index,d=bvh.ray_cast(Vector((x,-1,z)),Vector((0,1,0)),2)
        if point is not None:
            bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,location=point+Vector((0,-.0021,0)))
            stud=bpy.context.object;stud.name='Lakshmi worn gold stud';stud.scale=(.004,.002,.004)
            stud.data.materials.append(gold)
            for poly in stud.data.polygons:poly.use_smooth=True
            for co in list(stud.users_collection):co.objects.unlink(stud)
            body.users_collection[0].objects.link(stud);objects.append(stud)
    # Tiny actual water surface on the lower cheek, visible only on the
    # authored final emotional beat. No postprocess or painted overlay.
    tear=_material('Real clear tear moisture',(.94,.95,.98),.09)
    b=tear.node_tree.nodes.get('Principled BSDF');b.inputs['Transmission Weight'].default_value=.92;b.inputs['IOR'].default_value=1.333
    coords=[];radii=[]
    for j in range(24):
        t=j/23;coords.append((-.041-.0055*t,EYE_Z-.009-.034*t))
        radii.append(.00009+.00087*math.sin(math.pi*t)**.50)
    tearob=_lid_curve(body,objects,bvh,'Lakshmi final cheek tearline',coords,tear,radii)
    tearob.hide_render=True;tearob.data.bevel_factor_end=0.
    return original,bvh

def _groom(body,objects,bvh):
    scalp=next(o for o in objects if 'scalp' in o.name)
    # Sculpt a real swept, centre-parted cap with broad lock relief and fine
    # strand detail. The cap is not a helmet: the hairline dips over temples
    # and individual overlapping lock valleys run toward the crown.
    hm=scalp.data.materials[0];hm.diffuse_color=(.21,.205,.19,1)
    hnt=hm.node_tree;hbs=hnt.nodes.get('Principled BSDF');hbs.inputs['Roughness'].default_value=.78;hbs.inputs['Specular IOR Level'].default_value=.22
    uv=scalp.data.uv_layers.new(name='Groom UV')
    for poly in scalp.data.polygons:
        inds=[scalp.data.loops[j].vertex_index for j in poly.loop_indices]
        seam=max(k%64 for k in inds)-min(k%64 for k in inds)>48
        for j,k in zip(poly.loop_indices,inds):
            u=(k%64)/64
            if seam and u<.25:u+=1
            uv.data[j].uv=(u,(k//64)/17)
    attr=scalp.data.color_attributes.new(name='Silver lock tones',type='FLOAT_COLOR',domain='POINT')
    for v in scalp.data.vertices:
        t=(v.index//64)/17;ang=math.tau*(v.index%64)/64
        frontal=max(0,-math.sin(ang));back=max(0,math.sin(ang))
        # uneven hairline with natural central part. Do not move the crown.
        lift=(.025*frontal**3-.008*frontal**20-.004*back+.0030*math.cos(7*ang))
        v.co.z+=lift*max(0,1-t*3.5)
        delta=math.atan2(math.sin(ang-4.71239),math.cos(ang-4.71239))
        sweep=math.copysign(.78*math.sin(min(abs(delta),math.pi/2)),delta) if abs(delta)<math.pi/2 else .12*math.sin(ang)
        theta=ang+sweep*t
        direction=Vector((math.cos(ang),math.sin(ang),0))
        center=Vector((0,-.021,v.co.z))
        hit,n,index,d=bvh.ray_cast(center+direction*.27,-direction,.54)
        ridge=.5+.5*math.cos(14*theta+4.2*t+.43*math.sin(3*ang))
        part=math.exp(-((math.atan2(math.sin(ang-4.71239),math.cos(ang-4.71239))/.115)**2))*max(0.,1-t*.9)
        mass=(.0038+.0084*ridge**1.9)*(.22+.78*math.sin(math.pi*t))*(1-.74*part)
        if hit is not None:
            v.co=hit+direction*mass
        # Maintain scalp clearance over the enlarged sculpted crown.
        v.co.z+=.0065*_smoothstep(.72,1.,t)
        # A smooth cap crown under the swept locks.
        tone=(.040+.175*ridge**.7)*(.91+.11*math.cos(ang*3+t*2))*(1-.52*part)
        attr.data[v.index].color=(tone*1.07,tone*1.025,tone*.96,1)
    scalp.data.update()
    vc=hnt.nodes.new('ShaderNodeVertexColor');vc.layer_name='Silver lock tones'
    hnt.links.new(vc.outputs['Color'],hbs.inputs['Base Color'])
    tc=hnt.nodes.new('ShaderNodeTexCoord');mapping=hnt.nodes.new('ShaderNodeVectorMath');mapping.operation='MULTIPLY';mapping.inputs[1].default_value=(120,1.9,1)
    hnt.links.new(tc.outputs['UV'],mapping.inputs[0])
    tex=hnt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=1.6;tex.inputs['Detail'].default_value=2.;hnt.links.new(mapping.outputs[0],tex.inputs['Vector'])
    hb=hnt.nodes.new('ShaderNodeBump');hb.inputs['Strength'].default_value=.22;hb.inputs['Distance'].default_value=.001
    hnt.links.new(tex.outputs['Fac'],hb.inputs['Height']);hnt.links.new(hb.outputs[0],hbs.inputs['Normal'])
    sub=scalp.modifiers.new('Smooth deep swept locks','SUBSURF');sub.levels=1;sub.render_levels=1
    # Real attached silver strands follow the sculpted scalp surface. Their
    # varying dark/silver tones and tapered widths read as hair at 720p,
    # never as floating curls or detached ribbons.
    scalp_bvh=BVHTree.FromPolygons([v.co for v in scalp.data.vertices],[list(p.vertices)for p in scalp.data.polygons])
    tones=[_material('Salt-pepper strand %d'%k,c,.84) for k,c in enumerate(((.075,.070,.063),(.115,.107,.098),(.24,.226,.205),(.11,.102,.091)))]
    cu=bpy.data.curves.new('Tapered real silver scalp strands','CURVE');cu.dimensions='3D';cu.resolution_u=1;cu.bevel_depth=1.;cu.bevel_resolution=1
    # The path stays on the actual scalp. Use many narrow strands, grouped
    # in swept flows around the distinct center part.
    for k in range(52):
        start=math.tau*k/52
        spline=cu.splines.new('POLY');spline.points.add(20)
        spline.material_index=k%len(tones)
        for j,pt in enumerate(spline.points):
            t=.025+.90*j/20
            delta=math.atan2(math.sin(start-4.71239),math.cos(start-4.71239))
            sweep=math.copysign(.84*math.sin(min(abs(delta),math.pi/2)),delta) if abs(delta)<math.pi/2 else .12*math.sin(start)
            u=(start-sweep*t+.08*math.sin(2*start)*t*t)%(2*math.pi)
            ring=t*17;ri=min(16,int(ring));rf=ring-ri
            a=u*64/(2*math.pi);ai=int(a)%64;af=a-int(a)
            def row(r):
                return scalp.data.vertices[r*64+ai].co.lerp(scalp.data.vertices[r*64+(ai+1)%64].co,af)
            loc=row(ri).lerp(row(ri+1),rf)
            # Closest point on scalp outer surface and small outward relief.
            q,n,idx,d=scalp_bvh.find_nearest(loc)
            if q is not None:
                radial=Vector((q.x,q.y+.021,.025))
                if n.dot(radial)<0:n=-n
                loc=q+n.normalized()*.00085
            pt.co=(*loc,1);pt.radius=(.00017+.00009*(k%3))*max(.06,math.sin(math.pi*j/20)**.50)
    strand=bpy.data.objects.new('Lakshmi smooth attached individual silver groom',cu)
    body.users_collection[0].objects.link(strand)
    for m in tones:cu.materials.append(m)
    objects.append(strand)

    for o in objects:
        if 'bun' in o.name:
            bm=_material('Coiled silver-grey low bun',(.13,.125,.115),.64);o.data.materials[0]=bm
            for v in o.data.vertices:
                x,y,z=v.co;phi=math.atan2(z,x);q=1+.035*math.sin(13*phi+3*y)
                v.co*=q
            nt=bm.node_tree;b=nt.nodes.get('Principled BSDF')
            noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=28;noise.inputs['Detail'].default_value=2
            r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.048,.043,.036,1);r.color_ramp.elements[1].color=(.29,.27,.24,1)
            nt.links.new(noise.outputs['Fac'],r.inputs[0]);nt.links.new(r.outputs[0],b.inputs['Base Color'])

def refine_lakshmi_rest(body,objects):
    original,bvh=_make_head(body,objects)
    _groom(body,objects,bvh)
    skin=body.data.materials[0];skin.diffuse_color=(.315,.134,.063,1)
    nt=skin.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.73
    body.data.color_attributes.new(name='Lakshmi painted skin and blouse',type='FLOAT_COLOR',domain='POINT')
    body.data.attributes.new(name='Lakshmi cloth coverage',type='FLOAT',domain='POINT')
    color=body.data.color_attributes['Lakshmi painted skin and blouse'];clothMask=body.data.attributes['Lakshmi cloth coverage']
    for v,co in zip(body.data.vertices,original):
        x,y,z=co;ax=abs(x)
        base=(.315,.134,.063,1);front=_smoothstep(.055,.108,-y)
        cheek=math.exp(-(((ax-.044)/.027)**2+((z-1.387)/.028)**2))*front
        base=_blend(base,(.49,.195,.086,1),.26*cheek)
        lip=math.exp(-((x/.023)**4+((z-1.360)/.0062)**4))*front
        base=_blend(base,(.215,.040,.033,1),.85*lip)
        lower=math.exp(-(((ax-.027)/.021)**2+((z-1.407)/.0055)**2))*front
        base=_blend(base,(.22,.073,.036,1),.45*lower)
        upper=math.exp(-(((ax-.027)/.022)**2+((z-1.432)/.0060)**2))*front
        base=_blend(base,(.125,.047,.024,1),.48*upper)
        shade=math.exp(-((ax/.010)**2+((z-1.376)/.0045)**2))*front
        base=_blend(base,(.115,.043,.025,1),.38*shade)
        neckline=1.265+.048*_smoothstep(.03,.12,ax)
        if y>-.055:neckline+=.040*_smoothstep(-.055,.025,y)
        if ax>.175:neckline=1.385-.29*max(0,ax-.18)
        torso=_smoothstep(.786,.816,z)*(1-_smoothstep(neckline-.004,neckline+.006,z))
        if ax>.175:torso*=1-_smoothstep(.205,.249,ax)
        fabric=(.040,.132,.067,1)
        hem=math.exp(-((z-neckline+.006)/.0047)**2)*torso
        fabric=_blend(fabric,(.084,.194,.092,1),.45*hem)
        color.data[v.index].color=_blend(base,fabric,torso);clothMask.data[v.index].value=torso
    vc=nt.nodes.new('ShaderNodeVertexColor');vc.layer_name='Lakshmi painted skin and blouse';nt.links.new(vc.outputs['Color'],bs.inputs['Base Color'])
    attr=nt.nodes.new('ShaderNodeAttribute');attr.attribute_name='Lakshmi cloth coverage'
    rough=nt.nodes.new('ShaderNodeMapRange');rough.inputs['To Min'].default_value=.69;rough.inputs['To Max'].default_value=.92
    nt.links.new(attr.outputs['Fac'],rough.inputs[0]);nt.links.new(rough.outputs[0],bs.inputs['Roughness'])
    # Modest material grain; use actual sculpt/rig for character identity.
    skinNoise=nt.nodes.new('ShaderNodeTexNoise');skinNoise.inputs['Scale'].default_value=185;skinNoise.inputs['Detail'].default_value=2
    bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.065;bump.inputs['Distance'].default_value=.00065
    nt.links.new(skinNoise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
    for o in objects:
        if o.name=='blouse':
            # Actual body paint represents the close-fitting blouse; retain
            # the original helper in the editable scene, not in the render.
            o.hide_render=True
        if o.name in ('sari pleated diagonal pallu','pallu trailing behind left shoulder','sari lower wrap - conformed cloth'):
            # True body-surface drape: raycast the actual torso mesh, then
            # transfer the nearest original body polygon's skin weights.
            # This retains cloth attachment through animation, without
            # unphysical nearest-point jumps after the armature deforms.
            if 'pallu' in o.name:
                rear='trailing' in o.name
                sign=1 if rear else -1
                cols=9 if rear else 11
                for v in o.data.vertices:
                    x,y,z=v.co
                    if rear:z-=.018*_smoothstep(1.23,1.29,z)
                    for trial in range(16):
                        hit,pt,n,idx=body.ray_cast(Vector((x,sign*1.,z)),Vector((0,-sign,0)))
                        if hit:break
                        x*=.965
                    if not hit:continue
                    # A thin conforming fabric shell with restrained pleats.
                    u=(v.index%cols)/(cols-1)
                    wave=.0013*(.5+.5*math.cos(5*math.pi*u))
                    v.co=pt+n.normalized()*(.0075+wave)
                    poly=body.data.polygons[idx]
                    weighted={}
                    total=0.
                    for k in poly.vertices:
                        bv=body.data.vertices[k]
                        w=1/max(.002,(pt-bv.co).length)**2
                        total+=w
                        for g in bv.groups:
                            name=body.vertex_groups[g.group].name
                            if o.vertex_groups.get(name):weighted[name]=weighted.get(name,0.)+w*g.weight
                    for g in list(v.groups):o.vertex_groups[g.group].remove([v.index])
                    mass=sum(weighted.values())
                    if mass:
                        for name,weight in weighted.items():
                            o.vertex_groups[name].add([v.index],weight/mass,'REPLACE')
            else:
                upper=max(v.co.z for v in o.data.vertices)
                for v in o.data.vertices:
                    x,y,z=v.co;t=_smoothstep(upper-.15,upper-.015,z)
                    # A narrower sari column with asymmetric real hanging
                    # folds rather than an inflated balloon around the legs.
                    scale=.83-.105*t
                    a=math.atan2(y+.035,x);fold=(.004+.004*(1-t))*math.sin(13*a+.7*z)
                    v.co.x=x*scale+fold*math.cos(a);v.co.y=-.035+(y+.035)*(scale+.035)+fold*math.sin(a)
                    # Stable skirt skin weights: waist stays on pelvis,
                    # hanging cloth gently follows both legs toward the hem.
                    pelvis=.83-.24*(1-_smoothstep(.18,.80,z))
                    leg=1-pelvis;left=_smoothstep(-.075,.075,x)
                    shin=.58*(1-_smoothstep(.22,.61,z))
                    ws={'pelvis':pelvis,'l-thigh':leg*left*(1-shin),'r-thigh':leg*(1-left)*(1-shin),'l-shin':leg*left*shin,'r-shin':leg*(1-left)*shin}
                    for g in list(v.groups):o.vertex_groups[g.group].remove([v.index])
                    for key,w in ws.items():
                        if w>.0001:o.vertex_groups[key].add([v.index],w,'REPLACE')
            for ma in o.data.materials:
                if not ma.use_nodes or ma.get('woven_refinement'):continue
                ma['woven_refinement']=True
                n=ma.node_tree;b=n.nodes.get('Principled BSDF')
                b.inputs['Roughness'].default_value=.84
                tex=n.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=155;tex.inputs['Detail'].default_value=2
                bq=n.nodes.new('ShaderNodeBump');bq.inputs['Strength'].default_value=.18;bq.inputs['Distance'].default_value=.0015
                n.links.new(tex.outputs['Fac'],bq.inputs['Height']);n.links.new(bq.outputs[0],b.inputs['Normal'])
            sub=o.modifiers.new('Smooth woven drape','SUBSURF');sub.levels=1;sub.render_levels=1
            solid=o.modifiers.new('Woven cloth thickness','SOLIDIFY');solid.thickness=.003;solid.offset=0

    g=body.vertex_groups.new(name='Hidden skin entirely inside opaque sari')
    for v,co in zip(body.data.vertices,original):
        x,y,z=co
        if .102<z<.892 and abs(x)<.223:g.add([v.index],1.0,'REPLACE')
    mask=body.modifiers.new('Sari inner body occlusion only','MASK')
    mask.vertex_group=g.name;mask.invert_vertex_group=True;mask.threshold=.5


def replace_lakshmi(hero,meta,props,P,asset):
    asset=pathlib.Path(asset)
    if not asset.is_file():raise FileNotFoundError(asset)
    with bpy.data.libraries.load(str(asset),link=False) as (source,dest):
        dest.objects=[n for n in source.objects if n not in ['key','fill','rim','review']]
    objects=[o for o in dest.objects if o and o.type not in ('LIGHT','CAMERA')]
    col=bpy.data.collections.new('Independent Lakshmi • elderly female');bpy.context.scene.collection.children.link(col)
    for o in objects:col.objects.link(o)
    rig=next(o for o in objects if o.type=='ARMATURE')
    body=next(o for o in objects if o.name.startswith('Lakshmi unique'))
    refine_lakshmi_rest(body,objects)
    for o in objects:
        if o.type!='MESH' or not any(m.type=='ARMATURE' for m in o.modifiers):continue
        if o==body:
            head=o.vertex_groups.get('head')
            for v in o.data.vertices:
                if v.co.z>1.335:
                    for g in list(v.groups):o.vertex_groups[g.group].remove([v.index])
                    head.add([v.index],1,'REPLACE')
        elif 'scalp' in o.name or 'bun' in o.name:
            head=o.vertex_groups.get('head')
            for v in o.data.vertices:
                for g in list(v.groups):o.vertex_groups[g.group].remove([v.index])
                head.add([v.index],1,'REPLACE')
    # Keep the visible outer sari; unlike the old nearest-surface projection,
    # these conformed drapes retain their rest pleats and stable skin weights.

    # Hide only the old Lakshmi slice after the existing cache modifier;
    # never alter Krishna's approved geometry, ordering or cache.
    g=hero.vertex_groups.new(name='Krishna only')
    for part in meta['slices']:
        if part['slot']==0:g.add(list(range(part['start'],part['start']+part['count'])),1,'REPLACE')
    mask=hero.modifiers.new('Keep unchanged Krishna cache only','MASK');mask.vertex_group=g.name;mask.threshold=.5
    for o in objects:
        if o==rig or any(m.type=='ARMATURE' for m in o.modifiers):continue
        matrix=o.matrix_world.copy()
        o.parent=rig;o.parent_type='BONE';o.parent_bone=('l-hand' if o.name.startswith('l aged brass') else 'r-hand' if o.name.startswith('r aged brass') else 'head')
        bpy.context.view_layer.update();o.matrix_world=matrix
    # Finger and limb retarget from actual world paths. Rest head offsets
    # are maintained for torso; arms and legs follow contact markers.
    joints=np.fromfile(P/'joints.f32',dtype='<f4').reshape(meta['count'],len(meta['bones']),3)
    ids={n.split(' / ')[1]:i for i,n in enumerate(meta['bones']) if n.startswith('02 lakshmi')}
    B=rig.data.bones
    def aim(b,start,end,R):
        rest=R@b.matrix_local.to_3x3()
        direction=(end-start);length=direction.length
        if length<1e-5:return Matrix.Translation(start)@rest.to_4x4()
        q=(rest@Vector((0,1,0))).normalized().rotation_difference(direction.normalized())
        M=(q.to_matrix()@rest).to_4x4();M.translation=start
        # Keep width/depth unchanged, scale only the bone's longitudinal axis.
        for i in range(3):M[i][1]*=min(1.25,max(.76,length/max(b.length,.001)))
        return M
    def target_pose(frame):
        p=lambda n:Vector(joints[frame,ids[n]])
        x=(p('NearUpperArm')-p('FarUpperArm')).normalized();x.z=0;x.normalize();up=Vector((0,0,1));y=up.cross(x).normalized()
        R=Matrix((x,y,up)).transposed();base=Matrix.Translation(p('Pelvis')-R@B['pelvis'].head_local)@R.to_4x4()
        matrices={b.name:base@b.matrix_local for b in B}
        for side,prefix in [('l','Near'),('r','Far')]:
            mp=[('upper_arm','UpperArm','Forearm'),('forearm','Forearm','Hand'),('hand','Hand','Digit1_0'),('thigh','Thigh','Shin'),('shin','Shin','Foot')]
            for n,a,b in mp:
                name=side+'-'+n;matrices[name]=aim(B[name],p(prefix+a),p(prefix+b),R)
            n=side+'-foot';M=base@B[n].matrix_local;M.translation=p(prefix+'Foot');matrices[n]=M
            hand=side+'-hand'
            def basis(w,mid,index,pinky):
                Y=(mid-w).normalized();X=(index-pinky);X=(X-Y*X.dot(Y)).normalized();Z=X.cross(Y).normalized()
                return Matrix((X,Y,Z)).transposed()
            W=B[hand].head_local;mid=B[side+'-finger-3-1'].head_local
            # MakeHuman digit 1 = thumb, 2 = index, 3 = middle, 5 = little.
            restBasis=basis(W,mid,B[side+'-finger-2-1'].head_local,B[side+'-finger-5-1'].head_local)
            sourceBasis=basis(p(prefix+'Hand'),p(prefix+'Digit1_0'),p(prefix+'Digit0_0'),p(prefix+'Digit3_0'))
            handR=sourceBasis@restBasis.inverted()
            HM=(handR@B[hand].matrix_local.to_3x3()).to_4x4();HM.translation=p(prefix+'Hand');matrices[hand]=HM
            for finger,native in [(1,4),(2,0),(3,1),(4,2),(5,3)]:
                for seg in range(1,4):
                    key=f'{side}-finger-{finger}-{seg}'
                    if key not in B:continue
                    bone=B[key];parent=bone.parent
                    # Use the child's real rest attachment transformed by its
                    # parent, never overwrite the finger root with another model's marker.
                    A=matrices[parent.name]@parent.matrix_local.inverted()@bone.head_local
                    fromSrc=p(prefix+f'Digit{native}_{max(0,seg-1)}')
                    toSrc=p(prefix+f'Digit{native}_{min(2,seg)}')
                    direction=toSrc-fromSrc
                    if direction.length<.0001:direction=handR@(bone.tail_local-bone.head_local)
                    E=A+direction.normalized()*bone.length
                    matrices[key]=aim(bone,A,E,handR)
        # Match head position and chin direction, maintaining facial geometry.
        M=base@B['head'].matrix_local
        h=(props[frame].get('lakshmiHead') or {})
        if h.get('forward') and h.get('up'):
            F=Vector(h['forward']).normalized();U=Vector(h['up']).normalized()
            if F.length>.9 and U.cross(F).length>.01:
                X=U.cross(F).normalized();Y=-F;Z=X.cross(Y).normalized()
                HR=Matrix((X,Y,Z)).transposed()
                M=(HR@B['head'].matrix_local.to_3x3()).to_4x4()
        M.translation=p('Head')+R@Vector((0,0,.064));matrices['head']=M
        for bone in rig.pose.bones:
            b=bone.bone;M=matrices[b.name];parent=b.parent
            kwargs={} if parent is None else {'parent_matrix':matrices[parent.name],'parent_matrix_local':parent.matrix_local}
            bone.rotation_mode='QUATERNION'
            bone.matrix_basis=b.convert_local_to_pose(M,b.matrix_local,invert=True,**kwargs)
            bone.keyframe_insert('location',frame=frame+1);bone.keyframe_insert('rotation_quaternion',frame=frame+1);bone.keyframe_insert('scale',frame=frame+1)
    for f in range(meta['count']):target_pose(f)
    # Measured envelope for grandmother's mouth only; no generated audio.
    source=pathlib.Path(__file__).resolve().parents[2]/'audio/voices/E002'
    timing=json.loads((source/'verified_timing.json').read_text())
    PCM=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(source/timing['master_flac']),'-f','s16le','-']),'<i2')

    body.shape_key_add(name='Basis')
    talk=body.shape_key_add(name='Measured jaw opening')
    roundmouth=body.shape_key_add(name='Rounded vowel mouth')
    widemouth=body.shape_key_add(name='Wide vowel mouth')
    blink=body.shape_key_add(name='Natural eyelid blink')
    concern=body.shape_key_add(name='Worried quiet expression')
    warning=body.shape_key_add(name='Protective warning expression')
    warmth=body.shape_key_add(name='Warm reassurance expression')
    for v in body.data.vertices:
        x,y,z=v.co;ax=abs(x);front=_smoothstep(.045,.110,-y)
        # Open the original jaw/lip loops with a natural closed resting pose.
        influence=math.exp(-((z-(MOUTH_Z-.0045))/.014)**2-(x/.034)**2)*front
        talk.data[v.index].co.z-=.0078*influence
        talk.data[v.index].co.y-=.0018*influence
        lips=math.exp(-((x/.034)**4+((z-MOUTH_Z)/.010)**4))*front
        roundmouth.data[v.index].co.x-=x*.21*lips
        roundmouth.data[v.index].co.y-=.0028*lips
        widemouth.data[v.index].co.x+=x*.17*lips
        widemouth.data[v.index].co.z+=.0017*lips*_smoothstep(.012,.025,ax)
        eyeZ=EYE_Z;dx=ax-EYE_X;dz=z-eyeZ
        orbital=math.exp(-((dx/.025)**4+(dz/.015)**4))*_smoothstep(.088,.112,-y)
        blink.data[v.index].co.z-=dz*.94*orbital
        blink.data[v.index].co.y-=.0025*orbital
        mouthcorner=math.exp(-(((ax-.024)/.013)**2+((z-MOUTH_Z)/.011)**2))*front
        browinner=math.exp(-(((ax-.012)/.014)**2+((z-eyeZ-.020)/.015)**2))*front
        cheek=math.exp(-(((ax-.047)/.025)**2+((z-eyeZ+.036)/.026)**2))*front
        concern.data[v.index].co.z-=.0031*mouthcorner
        concern.data[v.index].co.z+=.0023*browinner
        concern.data[v.index].co.x-=math.copysign(.0012*browinner,x)
        warning.data[v.index].co.z-=.0028*browinner
        warning.data[v.index].co.z-=.0028*max(0,dz/.015)*orbital
        warning.data[v.index].co.z-=.0018*mouthcorner
        warmth.data[v.index].co.z+=.0058*mouthcorner+.0024*cheek
        warmth.data[v.index].co.x+=math.copysign(.0022*mouthcorner,x)
        warmth.data[v.index].co.z-=.0034*max(0,dz/.016)*orbital
    # Actual separate sculpted brow/lid curves also animate, following the
    # same pronounced expression timing instead of remaining stuck in place.
    for o in objects:
        if o.type!='CURVE' or not o.name.startswith(('Hand-shaped silver brow','Lakshmi upper lid','Lakshmi lower lid')):continue
        o.shape_key_add(name='Basis')
        for name in ('Concern brow','Protective brow','Warm brow'):
            key=o.shape_key_add(name=name)
            for k,pt in enumerate(key.data):
                co=pt.co;ax=abs(co.x);inner=1-_smoothstep(.012,.063,ax)
                if 'brow' in o.name:
                    dz=(.0045*inner-.0009*(1-inner)) if name=='Concern brow' else (-.0038*inner if name=='Protective brow' else .0014-.0013*inner)
                else:
                    dz=-.0018 if 'upper' in o.name and name in ('Protective brow','Warm brow') else .0012 if 'lower' in o.name and name=='Warm brow' else 0
                pt.co.z+=dz
    def emotion_window(sec,lo,hi):
        return _smoothstep(lo-.60,lo+.60,sec)*(1-_smoothstep(hi-.45,hi+.55,sec))
    for f in range(meta['count']):
        start=(meta['frame48'][0]+round(f*48/meta['fps']))*1000
        end=min(len(PCM),start+1000);sec=start/48000
        active=any(c['speaker_te']=='అమ్మమ్మ' and c['start_sample']<=start<c['end_sample'] for c in timing['cues'])
        # Existing exact audio only. Spectral bands estimate broad vowel
        # rounding/spread; this is audio-conditioned articulation, no claim
        # of phoneme-accurate Telugu tracking or newly generated speech.
        a=PCM[max(0,start-500):min(len(PCM),start+1500)].astype(float)
        rms=np.sqrt(np.mean(a*a)) if active and len(a)>0 else 0
        gate=_smoothstep(300.,1800.,rms)
        talk.value=min(1.,rms/3500)*gate
        if active and len(a)>512 and gate>0:
            power=np.abs(np.fft.rfft(a*np.hanning(len(a))))**2
            hz=np.fft.rfftfreq(len(a),1/48000)
            low=power[(hz>=220)&(hz<980)].sum()
            middle=power[(hz>=980)&(hz<2100)].sum()
            hi=power[(hz>=2100)&(hz<4200)].sum()
            ratio=(middle+hi+1)/(low+1)
            roundmouth.value=gate*(1-_smoothstep(.32,1.45,ratio))*.86
            widemouth.value=gate*_smoothstep(.40,2.0,ratio)*.70
        else:roundmouth.value=0.;widemouth.value=0.
        for k in (talk,roundmouth,widemouth):k.keyframe_insert('value',frame=f+1)
        phase=(sec+1.13)%4.87
        blink.value=max(0.,1.-abs(phase-.11)/.105)**1.6
        blink.keyframe_insert('value',frame=f+1)
        concern.value=max(emotion_window(sec,70,76),emotion_window(sec,84,90))
        warning.value=emotion_window(sec,36,42)
        warmth.value=emotion_window(sec,134.4,140.0)
        for k in (concern,warning,warmth):k.keyframe_insert('value',frame=f+1)
        for o in objects:
            if o.type=='CURVE' and o.name.startswith(('Hand-shaped silver brow','Lakshmi upper lid','Lakshmi lower lid')):
                for name,k in [('Concern brow',concern),('Protective brow',warning),('Warm brow',warmth)]:
                    if o.data.shape_keys:
                        q=o.data.shape_keys.key_blocks[name];q.value=k.value;q.keyframe_insert('value',frame=f+1)
                if 'lid' in o.name:
                    o.hide_render=blink.value>.72;o.keyframe_insert('hide_render',frame=f+1)
            elif o.name.startswith('Lakshmi final cheek tearline'):
                o.hide_render=not(137.0<sec<139.70)
                o.data.bevel_factor_end=_smoothstep(137.0,138.05,sec)*(1-_smoothstep(139.35,139.70,sec))
                o.data.keyframe_insert('bevel_factor_end',frame=f+1)
                o.keyframe_insert('hide_render',frame=f+1)
    bpy.context.scene.frame_set(1)
    return rig
