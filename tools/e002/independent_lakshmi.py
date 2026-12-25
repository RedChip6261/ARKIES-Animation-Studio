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
            # Retain organically connected CC0 cheek/jaw topology; age-specific
            # soft jowls, malar pads and a slightly tapered chin, not a tiny jaw.
            jowl=math.exp(-(((ax-.048)/.019)**2+((z-1.350)/.023)**2))*front
            malar=math.exp(-(((ax-.047)/.020)**2+((z-1.397)/.018)**2))*front
            hollow=math.exp(-(((ax-.045)/.024)**2+((z-1.372)/.012)**2))*front
            x*=1-.065*jaw+.052*cheek+.027*jowl
            z-=.0038*jowl
            y-=.0046*malar+.0034*jowl
            y+=.0029*hollow
            # Lower orbit soft tissue and upper eyelid fold, continuous skin.
            lower_orbit=math.exp(-(((ax-.0275)/.019)**2+((z-1.408)/.0065)**2))*front
            upper_fold=math.exp(-(((ax-.0275)/.017)**2+((z-1.434)/.0075)**2))*front
            y-=.0018*lower_orbit+.0013*upper_fold
            tip=math.exp(-((ax/.017)**2+((z-1.391)/.021)**2))*front
            y+=.0047*tip
            # Preserve a definite bridge, round tip and alar volume; mildly
            # lengthen lower nose as age-related cartilage softening.
            alar=math.exp(-(((ax-.012)/.008)**2+((z-1.378)/.008)**2))*front
            y-=.0017*alar;z-=.0015*tip
            side=1 if x>=0 else -1
            dx=abs(x)-.02747032;dz=z-1.42179239
            orb=math.exp(-((dx/.026)**4+(dz/.022)**4))*front*_smoothstep(.008,.019,ax)
            x+=side*dx*.28*orb
            z+=dz*.29*orb
            mouth=math.exp(-((ax/.032)**4+((z-1.360)/.013)**4))*front
            x*=1+.06*mouth
            z+=.0011*mouth*_smoothstep(.009,.025,ax)
            # Upper/lower lip volume kept separate, neutral closed rest.
            verm=math.exp(-((ax/.024)**4+((z-1.362)/.0028)**2))*front
            lowerlip=math.exp(-((ax/.023)**4+((z-1.356)/.0032)**2))*front
            y-=.0012*verm+.0015*lowerlip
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
                v.co=(center.x+(x-cx)*HEAD_X*1.25,cy+(y-cy)*1.04*.99+.0017,center.z+(z-cz)*HEAD_Z*1.22)
            m=o.data.materials[0];b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(.84,.75,.56,1);b.inputs['Roughness'].default_value=.28
        elif 'warm iris' in o.name or ' pupil' in o.name:
            o.location=_head_point(o.location);o.location.y+=.0014
            o.scale.x*=1.28*HEAD_X;o.scale.z*=1.29*HEAD_Z;o.scale.y*=1.10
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
    brow=_material('Silver-charcoal arched eyebrows',(.057,.045,.034),.83)
    wrinkle=_material('Subtle natural crease',(.28,.117,.058),.92)
    for side in (-1,1):
        # The broad almond contour follows a slightly higher outer corner.
        coords=[];radii=[]
        for j in range(25):
            t=j/24;u=t*2-1
            x=side*(EYE_X+u*.0184);z=EYE_Z+.0074*math.sin(math.pi*t)+.0018*u
            coords.append((x,z));radii.append(.00015+.00103*math.sin(math.pi*t)**.62)
        _lid_curve(body,objects,bvh,'Lakshmi upper lid',coords,lash,radii)
        coords=[];radii=[]
        for j in range(25):
            t=j/24;u=t*2-1
            coords.append((side*(EYE_X+u*.0184),EYE_Z-.0049*math.sin(math.pi*t)+.0018*u))
            radii.append(.00011+.00047*math.sin(math.pi*t))
        _lid_curve(body,objects,bvh,'Lakshmi lower lid',coords,lower,radii)
        coords=[];radii=[]
        for j in range(28):
            t=j/27;u=2*t-1
            z=EYE_Z+.016+.0051*math.sin(math.pi*t)-.0035*u
            coords.append((side*(EYE_X+u*.024),z));radii.append(.00030+.00177*math.sin(math.pi*t)**.58)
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
    """Connected swept lock meshes following actual CC0 skull. A thin base
    prevents scalp holes; wedge-shaped locks and gathered coiled bun supply
    the major silhouette, material direction and volume."""
    scalp=next(o for o in objects if 'scalp' in o.name and o.type=='MESH')
    # Anatomical hairline: broken temporal wisps and a restrained centre part.
    for v in scalp.data.vertices:
        t=(v.index//64)/17;ang=math.tau*(v.index%64)/64
        front=max(0,-math.sin(ang));rear=max(0,math.sin(ang))
        side=abs(math.cos(ang));direction=Vector((math.cos(ang),math.sin(ang),0))
        part=front**45
        elevation=(.011*front**3+.006*part-.004*rear-.006*side**5
                   +.0017*math.sin(13*ang)+.0013*math.cos(19*ang))
        v.co.z+=elevation*max(0,1-t*4)
        center=Vector((0,-.021,v.co.z))
        hit,n,idx,d=bvh.ray_cast(center+direction*.27,-direction,.54)
        if hit is not None:
            v.co=hit+direction*(.0021+.0021*math.sin(math.pi*t))*(1-.56*part*(1-t))
        v.co.z+=.0047*_smoothstep(.72,1.,t)
    scalp.data.update()
    base=_material('Lakshmi charcoal silver under-groom',(.068,.065,.061),.79)
    scalp.data.materials[0]=base
    sub=scalp.modifiers.new('Smooth under-groom','SUBSURF');sub.levels=1;sub.render_levels=1
    scalp_bvh=BVHTree.FromPolygons([v.co for v in scalp.data.vertices],[list(p.vertices)for p in scalp.data.polygons])
    tones=[_material('Lakshmi swept locks %02d'%k,c,.76) for k,c in enumerate((
        (.095,.090,.083),(.108,.104,.098),(.128,.122,.115),(.088,.084,.079),(.119,.114,.108),(.104,.100,.094)
    ))]
    silver=[_material('Lakshmi individual silver %02d'%k,c,.82) for k,c in enumerate((
        (.108,.102,.095),(.155,.149,.142),(.195,.188,.180),(.086,.082,.078)
    ))]
    # Lock strips use real rounded cross section and tapered ends, projected
    # to the skull before their lift. Every point tied to the underlying base.
    verts=[];faces=[];mids=[]
    hairs=bpy.data.curves.new('Lakshmi gathered flowing individual hair','CURVE')
    hairs.dimensions='3D';hairs.resolution_u=1;hairs.bevel_depth=1.;hairs.bevel_resolution=1
    for mat in silver:hairs.materials.append(mat)
    def scalp_at(angle,row):
        row=max(0.,min(16.35,row));ri=int(row);rf=row-ri
        a=(angle%math.tau)*64/math.tau;ai=int(a)%64;af=a-int(a)
        def p(r):return scalp.data.vertices[r*64+ai].co.lerp(scalp.data.vertices[r*64+(ai+1)%64].co,af)
        loc=p(ri).lerp(p(ri+1),rf);q,n,_,_=scalp_bvh.find_nearest(loc)
        if q is None:return loc,Vector((0,0,1))
        radial=Vector((q.x,q.y+.021,q.z-1.44))
        if n.dot(radial)<0:n=-n
        return q,n.normalized()
    def strip(path,width,height,mat,bvh_surface,radial_from,texture=True):
        nrows=len(path);start=len(verts);columns=7;paths=[[] for _ in range(4)]
        for j,(center,normal) in enumerate(path):
            t=j/(nrows-1)
            tangent=(path[min(nrows-1,j+1)][0]-path[max(0,j-1)][0]).normalized()
            across=normal.cross(tangent).normalized()
            taper=max(.10,.60*(1-t)**4+.86*math.sin(math.pi*t)**.52)
            for i in range(columns):
                u=2*i/(columns-1)-1
                loc=center+across*(width*taper*u)
                q,n,_,_=bvh_surface.find_nearest(loc)
                if q is not None:
                    rad=radial_from(q)
                    if n.dot(rad)<0:n=-n
                    loc=q+n.normalized()*(.00018+height*taper*max(0,1-u*u)**.65)
                else:loc+=normal*.0006
                verts.append(tuple(loc))
                if i in (1,2,4,5):
                    paths[(1,2,4,5).index(i)].append((loc,normal))
            if j:
                for i in range(columns-1):
                    # Across tangent, then longitudinal; recalc normals later.
                    a=start+(j-1)*columns+i
                    faces.append((a,a+1,a+1+columns,a+columns));mids.append(mat)
        if texture:
            for k,points in enumerate(paths):
                sp=hairs.splines.new('POLY');sp.points.add(len(points)-1);sp.material_index=(mat+k)%len(silver)
                for j,(pt,(loc,n)) in enumerate(zip(sp.points,points)):
                    t=j/(len(points)-1)
                    pt.co=(*(loc+n*.00020),1);pt.radius=(.00008+.000025*k)*max(.06,math.sin(math.pi*t)**.46)
    skull_radial=lambda q:Vector((q.x,q.y+.021,q.z-1.44))
    # Long lock paths start along the central part/forehead, sweep across the
    # temple, wrap across the rear skull and terminate in the gathered knot.
    # Each lock is a longitudinal 7-column mesh rather than a painted stripe.
    for side in (-1,1):
        for k in range(12):
            f=k/11;path=[]
            for j in range(45):
                t=j/44
                # Start at successively higher points along the natural part.
                start_angle=.012+.045*(1-f)**2
                angle=4.71239+side*(start_angle+(2.9-start_angle)*t+.040*math.sin(3*math.pi*t+.47*k)*math.sin(math.pi*t))
                row=(.55+14.2*f)*(1-t)+(.10+2.8*f)*t+(4.6+1.25*f)*math.sin(math.pi*t)**.63
                row+=.52*math.sin(2*math.pi*t+.41*k)*math.sin(math.pi*t)
                path.append(scalp_at(angle,row))
            strip(path,.0106+.0022*math.sin(k*1.31),.00112+.00072*math.sin(k*.91)**2,k%len(tones),scalp_bvh,skull_radial)
    # Crown/part finishing lock panels fill the upper centre and travel
    # longitudinally toward the nape. Individual hair starts converge at
    # a slim part line, not an exposed smooth triangular patch.
    for side in (-1,1):
        for k in range(5):
            path=[]
            for j in range(46):
                t=j/45
                a=4.71239+side*(.015+(.065+.025*k)*math.sin(math.pi*t)+2.85*t)
                row=(12.1+.83*k)*(1-t)+(1.5+.45*k)*t+(4.2+.1*k)*math.sin(math.pi*t)
                path.append(scalp_at(a,row))
            strip(path,.010+.0007*k,.00125+.0003*(k%2),(k+2)%len(tones),scalp_bvh,skull_radial)
    # The narrow centre-part underlayer remains a real groom surface.
    # Q native close-up revealed discontinuous black self-shadows where
    # adjacent tapering lock edges alternated with the lower scalp base.
    # Evaluated rays confirmed no open skin hole in the upper hair region.
    # A soft, recessed 5.2-mm-wide longitudinal underlock bridges only
    # that small seam, follows the actual scalp and preserves the part.
    part_path=[]
    for j in range(45):
        t=j/44
        row=.18+15.82*t
        part_path.append(scalp_at(4.71239,row))
    strip(part_path,.0026,.00145,0,scalp_bvh,skull_radial,texture=False)
    # Rear crown-to-nape bundles cover the central gathering fan. Their
    # parallel taper feeds into the low bun; without these, the rear view
    # revealed a broad untextured under-groom patch in the actual V5 proof.
    for side in (-1,1):
        for k in range(7):
            path=[]
            f=k/6
            for j in range(46):
                t=j/45
                angle=math.pi/2+side*(.015+.73*f)*(.50+.50*math.sin(math.pi*t))
                angle+=side*.04*math.sin(2*math.pi*t+.3*k)*math.sin(math.pi*t)
                row=16.15*(1-t)+.15*t+.28*math.sin(math.pi*t+.4*k)
                path.append(scalp_at(angle,row))
            strip(path,.0100+.0017*math.sin(k*.89)**2,.00105+.0004*math.sin(k+.4)**2,(k+1)%len(tones),scalp_bvh,skull_radial)
    # Blend the rear gathering fan into side locks across their seam.
    # Actual V6 rear still exposed two narrow under-groom triangles here.
    for side in (-1,1):
        for k in range(4):
            path=[]
            for j in range(42):
                t=j/41
                angle=math.pi/2+side*(.68+.13*k)*(.72+.28*math.sin(math.pi*t))
                row=16.0*(1-t)+.22*t
                path.append(scalp_at(angle,row))
            strip(path,.0094,.00105,(k+2)%len(tones),scalp_bvh,skull_radial)
    # A few short irregular tapered wisps bridge the skin/hair boundary at
    # temples and part; their roots are attached under a lock, tips settle
    # on actual skin. No detached geometric decorations.
    for side in (-1,1):
        for k in range(11):
            ang=4.71239+side*(.22+.09*k)
            start,n=scalp_at(ang,1.10+.11*math.sin(k))
            end,n2=scalp_at(ang+side*.10,.05)
            sp=hairs.splines.new('POLY');sp.points.add(13);sp.material_index=k%len(silver)
            for j,pt in enumerate(sp.points):
                t=j/13
                loc=start.lerp(end,t)
                q,n0,_,_=bvh.find_nearest(loc)
                if q is not None:
                    if n0.dot(skull_radial(q))<0:n0=-n0
                    loc=q+n0.normalized()*(.0010+.0024*(1-t)+.00075*math.sin(math.pi*t))
                loc.z-=.004*(t**2)*(.55+.45*math.sin(k*2.3)**2)
                pt.co=(*loc,1);pt.radius=(.00016+.000025*(k%3))*max(.025,1-t)
    # Gathered low bun: reshape existing skin-weighted core, not a detached
    # round sphere. The forward half is seated at nape; flattened edge reads
    # as folded hair. Distinct surface-following coils create a knotted bun.
    bun=next((o for o in objects if 'bun' in o.name and o.type=='MESH'),None)
    if bun is not None:
        bun.location.y-=.012;bun.location.z+=.0045
        bun.scale.x*=.94;bun.scale.y*=.77;bun.scale.z*=.77
        for v in bun.data.vertices:
            x,y,z=v.co;phi=math.atan2(z,x)
            # Interleaving oval lobes, softly folded not a perfect sphere.
            ripple=1+.10*math.cos(3*phi+.9*y)+.035*math.sin(7*phi+.7*y)
            v.co.x*=ripple;v.co.z*=ripple*(1+.04*math.sin(3*x));v.co.y*=1+.035*math.cos(4*phi)
        bun.data.update();bun.data.materials[0]=tones[0]
        bpy.context.view_layer.update()
        bw=[bun.matrix_world@v.co for v in bun.data.vertices]
        bbvh=BVHTree.FromPolygons(bw,[list(p.vertices) for p in bun.data.polygons])
        bc=bun.location.copy()
        bnormal=lambda q:q-bc
        # Spiral sweep from outside around the flattened central fold.
        for k in range(7):
            path=[]
            for j in range(54):
                t=j/53
                a=math.tau*(k/7+1.20*t)
                r=.96*(1-t)+.17*t;local=Vector((r*math.cos(a),math.sqrt(max(.0,1-r*r)),r*math.sin(a)))
                if k%2:local.z*=.94
                loc=bun.matrix_world@local
                q,n,_,_=bbvh.find_nearest(loc)
                if q is None:continue
                if n.dot(q-bc)<0:n=-n
                path.append((q,n.normalized()))
            if len(path)>2:strip(path,.0065,.0011,(k+1)%len(tones),bbvh,bnormal)
        # Rear gathering locks physically span scalp to bun. Use continuous
        # surface switching with an interpolated short bridge at attachment.
        for side in (-1,1):
            for k in range(5):
                path=[]
                for j in range(27):
                    t=j/26
                    a=math.pi/2+side*(.58+.12*k)*(1-t)
                    p,n=scalp_at(a,5.0*(1-t)+.15)
                    target=bc+Vector((side*(.012+.004*k),-.023,.015-.001*k))
                    blend=_smoothstep(.65,1.,t)
                    loc=p.lerp(target,blend)
                    q0,n0,_,d0=scalp_bvh.find_nearest(loc)
                    q1,n1,_,d1=bbvh.find_nearest(loc)
                    q,n=(q1,n1) if q1 is not None and d1<d0 else (q0,n0)
                    if q is None:continue
                    rad=(q-bc) if blend>.8 else skull_radial(q)
                    if n.dot(rad)<0:n=-n
                    path.append((q,n.normalized()))
                # Attached narrow strands cross that join, rather than
                # letting a separate sphere appear from the rear.
                if len(path)>2:
                    sp=hairs.splines.new('POLY');sp.points.add(len(path)-1);sp.material_index=k%len(silver)
                    for j,(pt,(q,n)) in enumerate(zip(sp.points,path)):
                        t=j/(len(path)-1)
                        pt.co=(*(q+n*.0012),1);pt.radius=.00042*max(.15,math.sin(math.pi*t)**.34)
    mesh=bpy.data.meshes.new('Lakshmi constructed swept lock and coiled bun geometry')
    mesh.from_pydata(verts,[],faces);mesh.update()
    lockobj=bpy.data.objects.new('Lakshmi organic swept lock panels',mesh)
    body.users_collection[0].objects.link(lockobj)
    for material in tones:mesh.materials.append(material)
    for p,mid in zip(mesh.polygons,mids):p.material_index=mid;p.use_smooth=True
    # Correct face orientation by geometric outside direction. Recalculate
    # via bmesh so thin strips are consistently one-sided before solidify.
    import bmesh
    bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(mesh);bm.free()
    solid=lockobj.modifiers.new('Hair lock real thickness','SOLIDIFY');solid.thickness=.00065;solid.offset=-.7
    objects.append(lockobj)
    strands=bpy.data.objects.new('Lakshmi attached silver strands and wisps',hairs)
    body.users_collection[0].objects.link(strands);objects.append(strands)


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
    from master_clothing import refine_clothing
    refine_clothing(body,objects)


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
            # The former hard z=1.335 cutoff produced severe visible
            # angular chin/neck collapse: 39 of 1,863 edges exceeded 2x
            # rest length at the cut2 warning pose, even with all facial
            # shape keys zero. Blend original CC0 rig weights smoothly to
            # a rigid head instead. The anterior chin transfers earlier
            # than the nape; the lower neck retains its original binding.
            bone_names=set(rig.data.bones.keys())
            for v in o.data.vertices:
                x,y,z=v.co
                if z<1.275:continue
                anterior=_smoothstep(.045,.110,-y)
                w=_smoothstep(1.284-.011*anterior,1.379-.015*anterior,z)
                if w<=0:continue
                orig={o.vertex_groups[g.group].name:g.weight for g in v.groups
                      if o.vertex_groups[g.group].name in bone_names}
                weights={name:weight*(1-w) for name,weight in orig.items()}
                weights['head']=weights.get('head',0)+w
                for name in orig:o.vertex_groups[name].remove([v.index])
                mass=sum(weights.values())
                for name,weight in weights.items():
                    if weight>1e-6:o.vertex_groups[name].add([v.index],weight/mass,'REPLACE')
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
        o.parent=rig;o.parent_type='BONE';o.parent_bone=('l-forearm' if o.name.startswith('l aged brass') else 'r-forearm' if o.name.startswith('r aged brass') else 'head')
        bpy.context.view_layer.update();o.matrix_world=matrix
    # Finger and limb retarget from actual world paths. Rest head offsets
    # are maintained for torso; arms and legs follow contact markers.
    joints=np.fromfile(P/'joints.f32',dtype='<f4').reshape(meta['count'],len(meta['bones']),3)
    ids={n.split(' / ')[1]:i for i,n in enumerate(meta['bones']) if n.startswith('02 lakshmi')}
    B=rig.data.bones
    # Absolute limb target matrices must not inherit nonuniform parent
    # stretch, which produces sheared TRS keys and displaced wrists.
    for bone in B:
        if any(token in bone.name for token in ('-upper_arm','-forearm','-hand','-finger-','-thigh','-shin','-foot')):bone.inherit_scale='NONE'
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
            from master_hand_retarget import solve_hand
            master_data=props[frame].get('handRig',{}).get('lakshmi',{}).get(prefix)
            if solve_hand(B,matrices,handR,side,prefix,p,aim,master_data):continue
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
    # Original Telugu-script phoneme/viseme schedule with measured cue/sample
    # timing and waveform-informed coarticulation. No new speech or ASR forced-alignment claim.
    from master_telugu_performance import Performance,apply_actor_keys
    source=pathlib.Path(__file__).resolve().parents[2]/'audio/voices/E002'
    perf=Performance(source/'verified_timing.json')
    gaze_objects={o.name:(o,o.location.copy()) for o in objects if 'warm iris' in o.name or ' pupil' in o.name}
    head_inverse=B['head'].matrix_local.to_3x3().inverted()

    body.shape_key_add(name='Basis')
    talk=body.shape_key_add(name='Measured jaw opening')
    roundmouth=body.shape_key_add(name='Rounded vowel mouth')
    widemouth=body.shape_key_add(name='Wide vowel mouth')
    blink=body.shape_key_add(name='Natural eyelid blink')
    concern=body.shape_key_add(name='Worried quiet expression')
    warning=body.shape_key_add(name='Protective warning expression')
    warmth=body.shape_key_add(name='Warm reassurance expression')
    closemouth=body.shape_key_add(name='Bilabial lip closure')
    dental=body.shape_key_add(name='Tongue/dental mouth')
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
        # Actual lower and upper lip-loop morph surfaces: closed labials
        # compress gently around the existing resting lip line. Dental
        # profile narrows aperture; no separate tongue mesh is claimed.
        closemouth.data[v.index].co.z-=.18*(z-MOUTH_Z)*lips
        closemouth.data[v.index].co.y-=.0007*lips
        dental.data[v.index].co.z-=.0028*math.exp(-((z-(MOUTH_Z-.004))/.006)**2-(x/.024)**2)*front
        dental.data[v.index].co.x-=x*.045*lips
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
    for f in range(meta['count']):
        sec=(meta['frame48'][0]+round(f*48/meta['fps']))/48
        weights=perf.at(sec,'అమ్మమ్మ')
        apply_actor_keys(body,weights,f+1)
        # Subtle physical iris/pupil movement in the head bone's rest
        # coordinate frame, while head direction follows the authored rig.
        gx=float(weights.get('gaze_x',0));gy=float(weights.get('gaze_y',0))
        shift=head_inverse@Vector((.0016*gx,.00018*(gx*gx+gy*gy),.0012*gy))
        for eye,rest in gaze_objects.values():
            eye.location=rest+shift;eye.keyframe_insert('location',frame=f+1)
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
