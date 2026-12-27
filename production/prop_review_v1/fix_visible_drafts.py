import bpy,json,math
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi
P=Path.cwd()
bpy.ops.wm.open_mainfile(filepath=str(P/'ARKIES_Props_Independent_Scenes.blend'))
def col_of(id): return bpy.data.collections['PROP_'+id]
def clear(c):
    for o in list(c.objects):bpy.data.objects.remove(o,do_unlink=True)
def mesh(c,n,vs,fs,mat):
    m=bpy.data.meshes.new(n);m.from_pydata(vs,[],fs);m.update();o=bpy.data.objects.new(n,m);c.objects.link(o);o.data.materials.append(mat)
    for p in m.polygons:p.use_smooth=True
    return o
def curve(c,n,pts,r,mat,closed=False):
    q=bpy.data.curves.new(n,'CURVE');q.dimensions='3D';q.bevel_depth=r;q.bevel_resolution=2
    p=q.splines.new('POLY');p.points.add(len(pts)-1)
    for a,b in zip(p.points,pts):a.co=(*b,1)
    p.use_cyclic_u=closed;o=bpy.data.objects.new(n,q);c.objects.link(o);q.materials.append(mat);return o
def primitive(c,typ,n,mat,loc,scale):
    if typ=='ell':bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=loc)
    elif typ=='cube':bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=bpy.context.object;o.name=n;o.scale=scale
    for x in list(o.users_collection):x.objects.unlink(o)
    c.objects.link(o);o.data.materials.append(mat)
    for p in o.data.polygons:p.use_smooth=typ=='ell'
    return o
def mat(n):return bpy.data.materials[n]
def tube(c,n,path,rad,material,inner=False,segments=40,ripple=0):
    # Swept visual shell with an actual continuous opening and nested inner wall.
    vs=[];count=len(path);fs=[]
    for k,p0 in enumerate(path):
        p=Vector(p0);d=Vector(path[min(k+1,count-1)])-Vector(path[max(0,k-1)]);d.normalize()
        nrm=d.cross(Vector((0,1,0))).normalized();bi=d.cross(nrm).normalized()
        for i in range(segments):
            a=i*2*pi/segments;r=rad[k]*(1+ripple*cos(a*9)+.022*sin(k*.7))
            vs.append(tuple(p+(nrm*cos(a)+bi*sin(a))*r))
    for k in range(count-1):
        for i in range(segments):a=k*segments+i;b=k*segments+(i+1)%segments;fs.append((a,b,b+segments,a+segments))
    if inner:
        # ring lip, hollow interior down past mouth, plugged only deep inside.
        for xx,fac in [(count-1,.80),(count-4,.69),(count-8,.48)]:
            for i in range(segments):
                orig=Vector(vs[xx*segments+i]);p=Vector(path[xx]);vs.append(tuple(p+(orig-p)*fac))
        for k in range(3):
            a=(count-1+k)*segments
            for i in range(segments):fs.append((a+i,a+(i+1)%segments,a+segments+(i+1)%segments,a+segments+i))
        fs.append(tuple(range(len(vs)-segments,len(vs))))
    o=mesh(c,n,vs,fs,material);return o
fixes={}
for aid in ['P047','P066','P033','P034','P027','P057']:
    sc=next(s for s in bpy.data.scenes if s.name.startswith(aid));bpy.context.window.scene=sc;co=col_of(aid);clear(co)
    if aid=='P047':
        # Conch draft: continuous angular spiral shell. Chipped, uneven rim is part of shell rather than floating beads.
        pts=[];rs=[]
        for i in range(90):
            t=i/89;a=t*pi*2.65
            rr=.008+.072*t
            pts.append((rr*cos(a),.0,rr*sin(a)+.215-.15*t))
            rs.append(.009+.060*t**1.5)
        tube(co,'Continuous spiral mythical shell',pts,rs,mat('Ivory'),True,48,.09)
        # broken edge mark in the same body surface, not detachable pieces
        curve(co,'Dark shell scar',[(-.055,-.032,.16),(-.025,-.060,.12),(.005,-.063,.14),(.028,-.057,.115)],.0028,mat('Charcoal'))
        note='Replaced floating whorls with continuous ribbed spiral and hollow aperture; damaged magical relic design remains conceptual.'
    elif aid=='P066':
        pts=[(.22*cos(-.8+i*1.95/70),0,.24+.22*sin(-.8+i*1.95/70)) for i in range(71)]
        radii=[.015+.070*(i/70)**2.5 for i in range(71)]
        tube(co,'Single curved continuous ceremonial horn',pts,radii,mat('Ivory'),True,40,.02)
        note='Continuous tapered horn silhouette, no detached decorative ring.'
    elif aid=='P033':
        # Flat palm leaf form differs from invitation scroll (P035).
        for i in range(3):
            o=primitive(co,'cube','Bound flat palm leaf form',mat('Palm leaf'),(0,0,.006+i*.006),(.41,.11,.006))
            m=o.modifiers.new('Rounded leaf edges','BEVEL');m.width=.004;m.segments=3
        for k in range(4):curve(co,'Ink registration lines',[(-.17,.038-k*.022,.024),(-.04,.038-k*.022,.024),(.14-(k%2)*.06,.038-k*.022,.024)],.0015,mat('Dark ink'))
        curve(co,'Palm cord binding',[(-.19,-.058,.003),(-.19,-.066,.020),(-.19,-.042,.029),(-.19,.045,.028),(-.19,.060,.01)],.003,mat('Ochre straw'))
        note='Registration form is now a distinct flat bound palm-leaf card, not a duplicate invitation scroll.'
    elif aid=='P034':
        curve(co,'Palm leaf wood stylus',[(0,-.15,.008),(0,.17,.008)],.007,mat('Pale wood'))
        primitive(co,'ell','Dark ink pot',mat('Oxidized bronze'),(.09,.14,.025),(.048,.048,.025))
        primitive(co,'ell','Visible dark ink surface',mat('Charcoal'),(.09,.14,.046),(.032,.032,.005))
        curve(co,'Raised pot lip',[(.09+.038*cos(a),.14+.038*sin(a),.048) for a in [i*2*pi/48 for i in range(48)]],.004,mat('Antique gold'),True)
        note='Separate stylus and seated small ink vessel, no suspended blob.'
    elif aid=='P027':
        prof=[(.001,0),(.08,0),(.09,.014),(.13,.041),(.17,.09),(.166,.104),(.153,.104),(.145,.088),(.10,.019),(.001,.019)]
        vs=[(r*cos(i*2*pi/48),r*sin(i*2*pi/48),z) for r,z in prof for i in range(48)]
        fs=[(k*48+i,k*48+(i+1)%48,(k+1)*48+(i+1)%48,(k+1)*48+i) for k in range(len(prof)-1) for i in range(48)]
        mesh(co,'Covered earthen serving bowl',vs,fs,mat('Clay warm'))
        # Cotton drapes over bowl with uneven hanging edge.
        vs=[];fs=[];n=20
        for i in range(n):
            for j in range(n):
                x=-.18+.36*i/(n-1);y=-.18+.36*j/(n-1);r=math.hypot(x,y)
                z=.103+.014*sin(x*37+y*11)+.013*cos(y*26)-max(0,r-.145)*.48
                vs.append((x,y,z))
        for i in range(n-1):
            for j in range(n-1):
                a=i*n+j;fs.append((a,a+1,a+n+1,a+n))
        c=mesh(co,'Cotton cloth cover',vs,fs,mat('Indigo cotton'));c.modifiers.new('Cloth thickness','SOLIDIFY').thickness=.003
        note='Cotton drape over bowl visibly distinct from water surface.'
    elif aid=='P057':
        # Concept of same round mirror after break: two separated ring and face fragments.
        for side,off in [(-1,-.022),(1,.022)]:
            # Half disk, actual separation; brass perimeter matching P036.
            a0=-pi/2 if side==1 else pi/2;a1=a0+pi
            edge=[(off+.14*cos(a0+(a1-a0)*i/35),0,.22+.14*sin(a0+(a1-a0)*i/35)) for i in range(36)]
            vl=[(off,0,.22)]+edge
            f=[(0,i,i+1) for i in range(1,len(vl)-1)]
            z=mesh(co,'Separated silver mirror fragment',vl,f,mat('Polished silver'));z.modifiers.new('Fragile mirror thickness','SOLIDIFY').thickness=.010
            curve(co,'Broken half brass border',edge,.009,mat('Antique gold'))
        primitive(co,'ell','Original grip detached',mat('Aged teak'),(0,-.02,.028),(.025,.025,.055))
        note='Two physical mirror face fragments and detached grip, preserving original round silver/gold motif.'
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    pts=[];rows=[]
    for o in co.objects:
        if o.type not in ('MESH','CURVE'):continue
        ev=o.evaluated_get(dg);m=ev.to_mesh();pts.extend(ev.matrix_world@v.co for v in m.vertices);ev.to_mesh_clear()
    lo=Vector(tuple(min(p[i] for p in pts) for i in range(3)));hi=Vector(tuple(max(p[i] for p in pts) for i in range(3)));d=hi-lo;center=(lo+hi)/2;extent=max(d);cam=sc.camera
    for suff,di in [('front3q',(2.4,-4,2.5)),('reverse3q',(-3.3,4,2.4))]:
        cam.location=center+Vector(di).normalized()*extent*4;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=extent*1.38+min(d)*.35
        sc.render.filepath=str(P/'renders'/(aid+'_'+suff+'.png'));bpy.ops.render.render(write_still=True)
    for o in co.objects:
        ev=o.evaluated_get(dg);m=ev.to_mesh();m.calc_loop_triangles()
        rows.append(dict(vertices=[list((ev.matrix_world@v.co-center)/extent) for v in m.vertices],indices=[list(t.vertices) for t in m.loop_triangles],colors=[list(a.diffuse_color[:3]) if a else [.5,.47,.42] for a in m.materials] or [[.5,.47,.42]],face_material=[t.material_index for t in m.loop_triangles]));ev.to_mesh_clear()
    (P/'renders'/(aid+'.mesh.json')).write_text(json.dumps(rows,separators=(',',':')))
    fixes[aid]={'dimensions_m':[round(v,5) for v in d],'objects':len(co.objects),'visual_correction':note}
    cam.location=center+Vector((2.4,-4,2.5)).normalized()*extent*4;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
bpy.context.window.scene=next(s for s in bpy.data.scenes if s.name.startswith('P001'));bpy.ops.wm.save_as_mainfile(filepath=str(P/'ARKIES_Props_Independent_Scenes.blend'),compress=True)
p=json.loads((P/'corrections.json').read_text());p.update(fixes);(P/'corrections.json').write_text(json.dumps(p,indent=2))
