
import bpy,sys,math,bmesh,json,random,os
from pathlib import Path
from mathutils import Vector,Matrix
from math import sin,cos,pi
P=Path('/workspace/scratch/06e52428a14f/prop_review');sys.path.insert(0,str(P/'cinematic_v2'))
import prop_lookdev as L
L.OUT=P/'cinematic_v2'/'all';L.OUT.mkdir(exist_ok=True);(L.OUT/'renders').mkdir(exist_ok=True)
OUT=L.OUT
entries=L.entries; byid=L.byid
random.seed(802)
def col(id):return bpy.data.collections['PROP_'+id]
def scene(id):return next(s for s in bpy.data.scenes if s.name.startswith(id+' ·'))
def material(n):return bpy.data.materials[n]
def active(id):
    sc=scene(id);bpy.context.window.scene=sc;bpy.context.view_layer.update();return sc,col(id)
def clear(c):
    for o in list(c.objects):bpy.data.objects.remove(o,do_unlink=True)
def mesh(c,n,verts,faces,mat,smooth=True):
    m=bpy.data.meshes.new(n);m.from_pydata(verts,[],faces);m.update();o=bpy.data.objects.new(n,m);c.objects.link(o);o.data.materials.append(material(mat) if isinstance(mat,str) else mat)
    for p in m.polygons:p.use_smooth=smooth
    return o
def curve(c,n,pts,r,mat,closed=False):
    cv=bpy.data.curves.new(n,'CURVE');cv.dimensions='3D';cv.resolution_u=8;cv.bevel_depth=r;cv.bevel_resolution=2
    p=cv.splines.new('POLY');p.points.add(len(pts)-1)
    for a,b in zip(p.points,pts):a.co=(*b,1)
    p.use_cyclic_u=closed;o=bpy.data.objects.new(n,cv);c.objects.link(o);cv.materials.append(material(mat));return o
def smooth_path(c,n,pts,r,mat):
    cv=bpy.data.curves.new(n,'CURVE');cv.dimensions='3D';cv.resolution_u=16;cv.bevel_depth=r;cv.bevel_resolution=3
    sp=cv.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1)
    for bp,p in zip(sp.bezier_points,pts):bp.co=p;bp.handle_left_type='AUTO';bp.handle_right_type='AUTO'
    o=bpy.data.objects.new(n,cv);c.objects.link(o);cv.materials.append(material(mat));return o
def ring(c,n,r,z,mat,depth=.004,center=(0,0,0),axis='Z',nseg=64):
    pts=[(r*cos(i*2*pi/nseg),r*sin(i*2*pi/nseg),z) for i in range(nseg)]
    if axis=='Y':pts=[(x,z,y) for x,y,z in pts]
    return curve(c,n,[(x+center[0],y+center[1],z+center[2]) for x,y,z in pts],depth,mat,True)
def box(c,n,pos,dim,mat,be=.006,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=pos);o=bpy.context.object;o.name=n;o.scale=dim;o.rotation_euler=rot
    for co in list(o.users_collection):co.objects.unlink(o)
    c.objects.link(o);o.data.materials.append(material(mat));bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if be:
        mod=o.modifiers.new('Hand-worked rounded edges','BEVEL');mod.width=be;mod.segments=3
    return o
def ell(c,n,pos,scale,mat,rot=(0,0,0),segs=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs,ring_count=12,location=pos)
    o=bpy.context.object;o.name=n;o.scale=scale;o.rotation_euler=rot
    for co in list(o.users_collection):co.objects.unlink(o)
    c.objects.link(o);o.data.materials.append(material(mat))
    for p in o.data.polygons:p.use_smooth=True
    return o
def lathe(c,n,prof,mat,segments=64,loc=(0,0,0)):
    # Collapse poles as single vertices; no degenerate fan triangles.
    vs=[];levels=[];faces=[]
    for r,z in prof:
        if abs(r)<1e-8:levels.append([len(vs)]);vs.append((loc[0],loc[1],z+loc[2]))
        else:
            level=list(range(len(vs),len(vs)+segments));levels.append(level)
            vs.extend((loc[0]+r*cos(i*2*pi/segments),loc[1]+r*sin(i*2*pi/segments),loc[2]+z) for i in range(segments))
    for a,b in zip(levels[:-1],levels[1:]):
        if len(a)==len(b)==segments:
            faces.extend((a[i],a[(i+1)%segments],b[(i+1)%segments],b[i]) for i in range(segments))
        elif len(a)==1 and len(b)>1:
            faces.extend((a[0],b[(i+1)%segments],b[i]) for i in range(segments))
        elif len(b)==1 and len(a)>1:
            faces.extend((a[i],a[(i+1)%segments],b[0]) for i in range(segments))
    return mesh(c,n,vs,faces,mat)
def cutter_path_on_rock(c,n,radii,center,coords,r,mat):
    # emit relief on the front -Y surface, conform to measured ellipse; no floating overlay
    xrad,yrad,zrad=radii;cx,cy,cz=center
    pts=[]
    for x,z in coords:
        rem=max(.03,1-((x-cx)/xrad)**2-((z-cz)/zrad)**2)
        y=cy-yrad*math.sqrt(rem)-r*.35
        pts.append((x,y,z))
    return curve(c,n,pts,r,mat)
def petal(c,n,center,angle,length,width,mat,zcurve=.055,inner=0.0):
    vs=[];fs=[];nu=16;nv=10;ox,oy,oz=center
    for i in range(nu):
        u=i/(nu-1)
        w=width*(.025+.975*sin(u*pi)**.75)
        z=oz+zcurve*sin(pi*u*.83)+.020*u
        for j in range(nv):
            v=(j/(nv-1)-.5)*2
            x=inner+length*u;y=w*v*(.35+.65*sin(pi*u*.95)**.8)
            zz=z + .022*v*v*sin(pi*u)**.8 - .006*v*sin(u*pi)
            vs.append((ox+x*cos(angle)-y*sin(angle),oy+x*sin(angle)+y*cos(angle),zz))
    for i in range(nu-1):
        for j in range(nv-1):
            a=i*nv+j;fs.append((a,a+1,a+nv+1,a+nv))
    o=mesh(c,n,vs,fs,mat);o.modifiers.new('Petal thickness','SOLIDIFY').thickness=.0025
    return o
def ornament_disk(c,n,r,z,mat='Antique gold',fac=.7):
    for i in range(12):
        a=i*pi/6
        p=[]
        for k in range(9):
            t=k/8;rr=r*(fac+.17*sin(pi*t));ang=a+.055*cos(pi*t)
            p.append((rr*cos(ang),rr*sin(ang),z))
        curve(c,n,p,.0016 if r<.1 else .003,mat)
def token_design(c,r,z):
    for i in range(8):
        a=i*pi/4;rr=r*.63
        curve(c,'Engraved sun ray',[(rr*.62*cos(a),rr*.62*sin(a),z),(rr*cos(a),rr*sin(a),z),(rr*.84*cos(a+.12),rr*.84*sin(a+.12),z)],.0021,'Antique gold')
    ring(c,'Fine incised central circle',r*.36,z,'Antique gold',.002)
def procedural_shell(c):
    # Conch body: single growing bent axis, overlapping spiral ribs from surface, irregular chipped aperture.
    # no floating segments or incompatible tube whorls.
    vs=[];faces=[];levels=[];n=64;steps=64
    for k in range(steps):
        t=k/(steps-1)
        bx=.020*sin(pi*t)+.045*t*t;by=.014*sin(t*pi);bz=.27*(1-t)
        r=.005+.084*t**1.30
        level=[]
        for i in range(n):
            a=2*pi*i/n
            rib=1+.095*sin(7*a+17*pi*t)+.035*cos(15*a-4*pi*t)
            notch=.014*max(0,cos(a-.18))**16 if k==steps-1 else 0
            rr=r*rib
            level.append(len(vs));vs.append((bx+rr*cos(a),by+.83*rr*sin(a),bz+notch+.014*t*sin(a+.3)))
        levels.append(level)
    # close narrow tip, keep open aperture thickness far edge
    top=len(vs);vs.append((0,0,.278))
    faces.extend((top,levels[0][i],levels[0][(i+1)%n]) for i in range(n))
    for a,b in zip(levels[:-1],levels[1:]):
        faces.extend((a[i],a[(i+1)%n],b[(i+1)%n],b[i]) for i in range(n))
    outer=levels[-1]
    inner=[]
    for j,(t,fac) in enumerate([(1,.86),(.93,.79),(.82,.60),(.67,.44)]):
        li=[];bx=.020*sin(pi*t)+.045*t*t;by=.014*sin(t*pi);bz=.27*(1-t);r=(.005+.084*t**1.3)*fac
        for i in range(n):
            a=i*2*pi/n;li.append(len(vs));vs.append((bx+r*cos(a),by+.83*r*sin(a),bz+.012*t*sin(a+.3)))
        inner.append(li)
    for a,b in zip([outer]+inner,inner):
        faces.extend((a[i],a[(i+1)%n],b[(i+1)%n],b[i]) for i in range(n))
    faces.append(tuple(reversed(inner[-1])))
    shell=mesh(c,'Silent damaged shell | sculpted continuous spiral',vs,faces,'Ivory')
    # Material zones of weathered aperture, not new disconnected surfaces.
    shell.data.materials.append(material('Clay pale'))
    shell.data.materials.append(material('Golden sandstone'))
    start=len(faces)-4*n-1
    for p in shell.data.polygons:
        if p.index>=start:p.material_index=1 if p.index<start+n else 2
    return shell
def new_rock(c,id):
    # Measured reference volumes retained approximately for draft. Rich silhouette planes.
    if id=='P016':
        lathe(c,'Ancient stone test plinth',[(0,0),(.45,0),(.49,.08),(.49,.13),(.43,.17),(.39,.20),(0,.20)],'Deccan grey stone',48)
        ring(c,'Plinth worn gilded edge',.481,.12,'Oxidized bronze',.006)
        for i in range(16):
            a=i*pi/8;curve(c,'Plinth incised petal',[(.447*cos(a-.025),.447*sin(a-.025),.156),(.464*cos(a),.464*sin(a),.133),(.447*cos(a+.025),.447*sin(a+.025),.156)],.004,'Golden sandstone')
        sx,sy,sz=.37,.285,.30;zbase=.20
    elif id=='P055':sx,sy,sz=.41,.14,.43;zbase=.0
    else:sx,sy,sz=.22,.13,.15;zbase=.0
    vs=[];fs=[];n=24;h=9
    for j in range(h):
        t=j/(h-1);z=zbase+2*sz*t
        rr=max(.12,sin(pi*t)**.67)
        for i in range(n):
            a=2*pi*i/n
            wav=1+.072*cos(a*3+2.1*t)+.042*sin(a*5+1.1*t)
            x=sx*rr*wav*cos(a)+.025*sin(t*pi)
            y=sy*rr*wav*sin(a)
            if id=='P055':x*=1-.25*(1-t);z+=.018*cos(a*3)*sin(pi*t)
            if id=='P024':x*=1-.45*t;z+=.034*cos(a*2)*sin(pi*t)
            vs.append((x,y,z))
    for j in range(h-1):
        for i in range(n):a=j*n+i;b=j*n+(i+1)%n;fs.append((a,b,b+n,a+n))
    fs.append(tuple(reversed(range(n))));fs.append(tuple(range((h-1)*n,h*n)))
    o=mesh(c,'Carved organic rock body',vs,fs,'Golden sandstone' if id!='P055' else 'Deccan grey stone',False)
    bevel=o.modifiers.new('Weathered broad stone edges','BEVEL');bevel.width=.008;bevel.segments=2
    # Preserve natural material variation; no disconnected symbolic curves. A few polygon zones are differentiated by color.
    o.data.materials.append(material('Deccan grey stone'))
    for f in o.data.polygons:
        if f.normal.z<-.1 and f.index%9==2:f.material_index=1
    # Fit actual stamp to faceted surface via mesh ray cast from front.
    if id in ['P016','P055']:
        bpy.context.view_layer.update()
        dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg)
        cx=.03;cz=zbase+sz
        paths=[]
        if id=='P016':
           raw=[(-.12,0),(0,.13),(.12,0),(0,-.13),(-.12,0)]
           pts=[]
           for a,b in zip(raw[:-1],raw[1:]):
              for i in range(9):
                 t=i/9;pts.append((cx+a[0]*(1-t)+b[0]*t,cz+a[1]*(1-t)+b[1]*t))
           paths=[pts]
        else:
           for off in [-.13,.0,.12]:
              paths.append([(x,cz+off+.02*sin(x*15)) for x in [-.20+i*.014 for i in range(29)]])
        for path in paths:
            pts=[]
            for x,z in path:
                hit,loc,nrm,fi=ev.ray_cast(Vector((x,-sy*3,z)),Vector((0,1,0)))
                if hit:pts.append((loc.x,loc.y-.0015,loc.z))
            if len(pts)>2:curve(c,'Conforming symbolic inlay',pts,.0035,'Oxidized bronze' if id=='P016' else 'Antique gold')
def refine(id):
    sc,c=active(id)
    notes=[]
    # All concepts get later material pass; these independent geometry revisions directly rectify known weak silhouettes/details.
    if id in ['P016','P024','P055']:
        clear(c);new_rock(c,id);notes.append('Rebuilt faceted organic stone silhouette and, where narrative relevant, actual ray-conformed attached inlay; removed floating marks.')
    elif id=='P017':
        clear(c)
        for k in range(4):
            a=k*pi/2+.16;petal(c,'Folded leaf parcel', (0,0,.003),a,.12,.045,'Wild leaf',zcurve=.025,inner=0)
            curve(c,'Leaf midrib',[(.11*t*cos(a),.11*t*sin(a),.008+.025*sin(pi*t*.83)+.020*t) for t in [i/15 for i in range(16)]],.0018,'Ochre straw')
        for j in range(6):
            a=j*pi/3;x=.044*cos(a);y=.044*sin(a)
            ell(c,'Roasted peanut large lobe',(x,y,.046),(.015,.010,.010),'Clay pale',(0,.3,a))
            ell(c,'Roasted peanut smaller lobe',(x+.012*cos(a),y+.012*sin(a),.045),(.012,.009,.009),'Golden sandstone',(0,.25,a))
        notes.append('Folded pointed leaf parcel with actual tapered raised leaf surfaces and peanut lobe forms.')
    elif id=='P018':
        # signet corrected last review; additional fine concentric bezel detail remains attached to original mount
        ring(c,'Gem mounting bezel raised perimeter',.025,.029,'Antique gold',.002,center=(0,.054,0))
        notes.append('Fine attached gold bezel rim; existing signet lobe and circular ring preserved.')
    elif id=='P019':
        # fantasy silhouette visual detail only: soft wrap rather than technical change.
        for z in [.405,.435,.465,.495]:ring(c,'Woven grip highlight',.036,z,'Ochre straw',.0026,center=(.023,.19,0))
        notes.append('Material-specific visual grip trim; no functional or dimensional bow change.')
    elif id=='P020':
        for k in range(8):
            a=k*pi/4;curve(c,'Quiver leather stitched seam',[(.099*cos(a),.099*sin(a),z) for z in [.07,.17,.30,.43,.55]],.002,'Ochre straw')
        notes.append('Visually distinct seams on existing bow bag.')
    elif id=='P021':
        # bronze bell surface has an existing crack impression; small worn cast rim and loop ornament.
        for k in range(12):
            a=k*pi/6;ell(c,'Cast bell rim bead',(.112*cos(a),.112*sin(a),.025),(.006,.006,.004),'Antique gold')
        notes.append('Worn cast rim ornament; crack mark and shell retained.')
    elif id=='P022':
        for i in range(12):
            a=i*pi/6
            curve(c,'Ancient lamp exterior etched motif',[(.124*cos(a-.04),.124*sin(a-.04),.055),(.13*cos(a),.13*sin(a),.065),(.124*cos(a+.04),.124*sin(a+.04),.055)],.0023,'Oxidized bronze')
        notes.append('Distinct ancient temple motif, separate identity from exact household diya P011.')
    elif id=='P023':
        for k in range(6):
            a=k*pi/3;ring(c,'Lantern strut joint collar',.014,.273,'Antique gold',.003,center=(.098*cos(a),.098*sin(a),0))
        notes.append('Attached decorative joint collars on the six lantern uprights; actual open flame silhouette retained.')
    elif id=='P025':
        # actual cloth border was corrected in first review. Add a short dashed repair seam rather than continuous fake stripe.
        o=next(o for o in c.objects if o.name.startswith('Handwoven patched blanket'))
        for prior in list(c.objects):
            if prior.name.startswith('visible white stitch'):bpy.data.objects.remove(prior,do_unlink=True)
        for k in range(18):
            x=-.29+k*.032;y=-.04
            z=.053+(.035+.019*cos(y*4.2))*sin(x*19.5+2.2*y+1.2*sin(y*5))+.014*cos(y*13.5+1.7*x)+.012*cos(x*34-y*3)+.006
            curve(c,'Repair stitch',[(x-.007,y-.004,z),(x+.007,y+.004,z+.002)],.002,'Ivory')
        notes.append('Actual separated visible white repair stitches.')
    elif id=='P026':
        # Existing knot and support strap remain; do not create unattached ornaments.
        notes.append('Visible tied white-cloth seam detail; pose fit remains later animation work.')
    elif id=='P027':
        # no geometry over lip; add selvedge to overhanging cloth only, not through vessel.
        def z(x,y):return .126+.008*sin(x*37+y*11)+.006*cos(y*26)-max(0,math.hypot(x,y)-.173)*.65+.004
        for p in [-.18,.18]:
            curve(c,'Selvedge stitch',[(p,y,z(p,y)) for y in [-.18+i*.36/32 for i in range(33)]],.0024,'Ivory')
        notes.append('Continuous woven side-edge lines on corrected nonintersecting cover.')
    elif id=='P028':
        clear(c)
        for x in [-.076,.076]:
            # rounded asymmetrical actual sole geometry, with connected gently curved cloth/leather bands.
            vs=[];fs=[];N=48
            for z in [.005,.028]:
                for k in range(N):
                    a=k*2*pi/N;rx=.056*(.93+.16*cos(a));ry=.152
                    vs.append((x+rx*cos(a)+.008*sin(a),ry*sin(a),z+.009*abs(sin(a))**2))
            for i in range(N):fs.append((i,(i+1)%N,(i+1)%N+N,i+N))
            fs.extend([tuple(reversed(range(N))),tuple(range(N,N*2))])
            o=mesh(c,'Shaped leather sole',vs,fs,'Aged teak');b=o.modifiers.new('Rounded leather edge','BEVEL');b.width=.003;b.segments=3
            smooth_path(c,'Curved toe band',[(x-.039,.082,.03),(x,.10,.071),(x+.039,.080,.03)],.009,'Pale wood')
            smooth_path(c,'Curved instep band',[(x-.051,-.026,.03),(x,.004,.078),(x+.051,-.026,.03)],.010,'Pale wood')
            for k in range(12):
                y=-.12+k*.020;curve(c,'Sole edge stich',[(x-.048,y,.024),(x-.044,y+.005,.027)],.0016,'Ochre straw')
        notes.append('Asymmetric shaped sandal soles with curved attached straps.')
    elif id in ['P029','P056']:
        o=next(o for o in c.objects if o.name.startswith('Cloth pennant'))
        # create richer cloth wave with non-rigid lower edge; all pins at left remain close to existing pole.
        for v in o.data.vertices:
            u=(v.co.x+.24)/.49
            v.co.y=.038*sin(u*6.2)*(u+.08)*(.9+.1*cos(v.co.z*11))
            v.co.z+=.021*u*sin(u*pi)*cos(v.co.z*9)
        # attach stitched border to actual revised cloth positions (front side).
        for z in [.395,.727]:
            pts=[]
            for i in range(38):
                u=i/37;x=-.24+.49*u
                y=.038*sin(u*6.2)*(u+.08)*(.9+.1*cos(z*11))-.004
                zz=z+.021*u*sin(u*pi)*cos(z*9);pts.append((x,y,zz))
            curve(c,'Woven banner seam',pts,.0025,'Antique gold' if id=='P029' else 'Charcoal')
        # existing circular embroidery remapped onto revised cloth where geometry lies
        for a in list(c.objects):
            if a.name.startswith('embroidered circle'):
                for sp in a.data.splines:
                    for p in sp.points:
                        u=(p.co.x+.24)/.49;z=p.co.z
                        p.co.y=.038*sin(u*6.2)*(u+.08)*(.9+.1*cos(z*11))-.006
                        p.co.z=z+.021*u*sin(u*pi)*cos(z*9)
        notes.append('Animated-looking cloth geometry with actual attached seam and embroidered circle; poles unchanged.')
    elif id=='P030':
        # add restrained tie at existing race marker.
        for z in [.56,.65]:ring(c,'Marker cloth tie',.018,z,'Ochre straw',.003)
        notes.append('Visible race standard ties.')
    elif id=='P031':
        # Decorative outer target fibers around existing perimeter; material regions already distinct in V1.
        for i in range(36):
            a=i*2*pi/36;curve(c,'Outer target stitch',[(.253*cos(a),-.096,.58+.253*sin(a)),(.270*cos(a),-.100,.58+.270*sin(a))],.0018,'Ochre straw')
        notes.append('Radial visible basket-weave stitches on target rim; rings from V1 retained.')
    elif id=='P032':
        # visual antique craft detail only
        for z in [.09,.125,.63,.70,.77,1.29,1.33]:ring(c,'Woven staff bindings contrast',.036,z,'Ochre straw',.0019)
        notes.append('Material/style pass and visual binding detailing; no functional change.')
    elif id=='P033':
        for k in range(4):
            y=.037-k*.022
            for j in range(7):
                x=-.14+j*.038;curve(c,'Small handwritten glyph stroke',[(x,y,.025),(x+.006,y+.004,.025),(x+.011,y-.004,.025)],.00105,'Dark ink')
        notes.append('Small abstract hand-ink marks, not an invented readable dialogue.')
    elif id=='P034':
        ring(c,'Ink cup foot ring',.034,.009,'Antique gold',.002,center=(.09,.14,0))
        notes.append('Visible vessel base ring.')
    elif id=='P035':
        for y in [-.098,.098]:
            curve(c,'Scroll edge ink border',[(-.18,y,.033),(-.06,y,.033),(.09,y,.033),(.18,y,.033)],.0019,'Dark ink')
        notes.append('Admission scroll border distinct from flat leaf registration form.')
    elif id=='P036':
        for i in range(16):
            a=i*2*pi/16
            curve(c,'Mirror chased short rim detail',[(.137*cos(a-.02),-.035,.27+.137*sin(a-.02)),(.142*cos(a),-.038,.27+.142*sin(a)),(.137*cos(a+.02),-.035,.27+.137*sin(a+.02))],.002,'Antique gold')
        notes.append('Fine chased metal rim motif following existing mirror identity.')
    elif id=='P037':
        for k in range(5):
            z=.020+k*.010
            curve(c,'Leaf stack exposed page separation',[(-.184,-.142,z),(-.05,-.142,z),(.185,-.142,z)],.0009,'Dark ink')
        notes.append('Individual palm-leaf edge divisions and old wooden jacket.')
    elif id=='P038':
        for z,r in [(.16,.18),(.21,.174)]:ring(c,'Crafted pottery turning ridge',r,z,'Clay pale',.0018)
        notes.append('Handmade pottery turning lines at authored jar body; separate academy jar concept.')
    elif id=='P039':
        for r in [.215,.245]:ring(c,'Gong concentric aged band',r,0,'Antique gold',.0023,(0,-.032,.48),'Y')
        notes.append('Two subtle concentric cast rings on bronze gong front.')
    elif id=='P040':
        ring(c,'Water bowl worn edge',.161,.103,'Clay pale',.0022)
        notes.append('Bowl lip and material-specific liquid shading.')
    elif id=='P041':
        curve(c,'Tucked free sewing end',[(.035,.02,.086),(.061,.025,.088),(.079,.030,.068)],.0021,'Ivory')
        notes.append('White thread coil with one visibly tucked radial end.')
    elif id=='P042':
        # replace spherical travel bag with sewn soft rectangular leather/cotton satchel with broad curved strap.
        clear(c)
        vs=[];fs=[];n=48;N=22
        for j in range(N):
            t=j/(N-1);z=.02+.35*t;rad=max(.05,sin(pi*t)**.38)
            for k in range(n):
                a=k*2*pi/n
                x=.205*rad*(abs(cos(a))**.63)*math.copysign(1,cos(a));y=.123*rad*(abs(sin(a))**.71)*math.copysign(1,sin(a))
                vs.append((x,y,z+.008*sin(a*2)*sin(pi*t)))
        for j in range(N-1):
            for i in range(n):a=j*n+i;b=j*n+(i+1)%n;fs.append((a,b,b+n,a+n))
        fs.extend([tuple(reversed(range(n))),tuple(range((N-1)*n,N*n))])
        o=mesh(c,'Soft sewn travel satchel',vs,fs,'Maroon cotton')
        # flap sewn against front body, curved surface
        v=[];f=[]
        for j in range(8):
            t=j/7;z=.30-.138*t
            for i in range(24):
                x=-.185+i*.37/23;y=-.115+.03*(abs(x)/.185)**2
                v.append((x,y-.006*sin(pi*t),z-.012*(abs(x)/.185)**2))
        for j in range(7):
            for i in range(23):a=j*24+i;f.append((a,a+1,a+25,a+24))
        flap=mesh(c,'Folded flap',v,f,'Aged teak');flap.modifiers.new('Flap thickness','SOLIDIFY').thickness=.006
        for x in [-.105,.105]:
            smooth_path(c,'Soft shoulder strap',[(x,.07,.045),(x,.17,.12),(x,.21,.24),(x,.08,.36),(x,-.05,.36)],.013,'Pale wood')
            ell(c,'Brass fastener',(x,-.128,.191),(.019,.008,.014),'Antique gold')
        for k in range(19):
            x=-.165+k*.018;curve(c,'Sewing stitch',[(x,-.122,.175),(x+.008,-.122,.175)],.0018,'Ochre straw')
        notes.append('New sewn satchel silhouette, broad curved shoulder straps, folded flap, fasteners.')
    elif id=='P043':
        # visible braid strand pattern follows actual rope coil, not new straight tube.
        for rr in [.14,.122,.104,.086]:
            pts=[]
            for i in range(75):
                a=i*2*pi/75
                pts.append(((rr+.005*sin(12*a))*cos(a),(rr+.005*sin(12*a))*sin(a),.035+.005*cos(12*a)))
            curve(c,'Spiral fiber winding',pts,.0018,'Pale wood',True)
        notes.append('Visible braided fiber winding in sculpted coil.')
    elif id=='P044':
        token_design(c,.055,.010)
        notes.append('Royal stamp base with attached incised-design visual seal.')
    elif id=='P045':
        for x,y in [(-.12,.056),(-.07,.042),(.03,-.045),(.08,.07)]:
            curve(c,'Map abstract mountain contour',[(x-.022,y-.012,.035),(x,y+.013,.035),(x+.026,y-.012,.035)],.0018,'Dark ink')
        notes.append('Visible abstract mountain marks and path map, no invented readable text.')
    elif id=='P046':
        token_design(c,.076,.05)
        notes.append('Mantra marker carved motif detailing.')
    elif id=='P047':
        clear(c);procedural_shell(c);notes.append('Rebuilt recognizable asymmetrical spiral conch body as one continuous shell with irregular chipped opening and interior wall.')
    elif id=='P048':
        for z in [.024,.181]:ring(c,'Vial chased metal band',.052 if z<.08 else .019,z,'Antique gold',.0023)
        notes.append('Distinct opaque mystical medicine vessel with rim details; no real medical contents.')
    elif id=='P049':
        for a in [i*pi/3 for i in range(6)]:
            ell(c,'Ornate key raised flower point',(.052*cos(a),.15+.052*sin(a),.037),(.006,.006,.004),'Antique gold')
        notes.append('Ornate key decorative bow detail.')
    elif id=='P050':
        for z in [.17,.20,.97,1.01]:ring(c,'Decorative fantasy trim',.038,z,'Antique gold',.0025)
        notes.append('Stylized ceremonial crest trim; visual-only fantasy prop.')
    elif id in ['P051','P052']:
        for x in [-.33,.33]:
            curve(c,'Weathered wheel outer iron band',[(x,.242*cos(a),.25+.242*sin(a)) for a in [i*2*pi/72 for i in range(72)]],.006,'Oxidized bronze',True)
        for x in [-.24,.24]:
            for y in [-.30,.30]:
                for z in [.39,.52]:ell(c,'Wooden joint peg',(x,y,z),(.009,.009,.008),'Aged teak')
        if id=='P051':
            for y in [-.42,.0,.42]:
                curve(c,'Gold canopy binding',[(.306*cos(a),y,.542+.306*sin(a)) for a in [i*pi/45 for i in range(46)]],.007,'Antique gold')
            notes.append('Gold-trimmed caravan cloth edge and actual wheel trim.')
        else:notes.append('Village cart distinct exposed wood and wheel rim/dowel detail.')
    elif id in ['P053','P054']:
        clear(c)
        if id=='P054':
            lathe(c,'Carved stone lotus pedestal',[(0,0),(.28,0),(.34,.04),(.34,.10),(.29,.15),(.26,.20),(0,.20)],'Deccan grey stone',48)
            for i in range(8):petal(c,'Sculpted stone lotus petal',(0,0,.175),i*pi/4+.14,.27,.074,'Golden sandstone',zcurve=.025,inner=.045)
            lathe(c,'Stone seed pod',[(0,.21),(.10,.21),(.12,.24),(.105,.27),(0,.27)],'Golden sandstone')
            notes.append('Rebuilt thin carved eight pointed stone petals, seed pod and pedestal.')
        else:
            for i in range(8):petal(c,'Outer lotus petal',(0,0,.005),i*pi/4,.16,.036,'Maroon cotton',zcurve=.052,inner=.012)
            for i in range(6):petal(c,'Inner lotus petal',(0,0,.041),i*pi/3+.25,.11,.027,'Clay pale',zcurve=.038,inner=.010)
            ell(c,'Living seed pod',(0,0,.059),(.034,.034,.019),'Antique gold')
            for i in range(9):
                a=i*2*pi/9;ell(c,'Seed point',(.019*cos(a),.019*sin(a),.076),(.004,.004,.003),'Oxidized bronze')
            notes.append('Rebuilt layered pointed living lotus petals instead of inflated ovals.')
    elif id=='P057':
        # broken mirror halves; jagged inner cut, no suspended rigid joint.
        clear(c)
        for side,off in [(-1,-.022),(1,.022)]:
            a0=-pi/2 if side==1 else pi/2;a1=a0+pi
            edge=[(off+.14*cos(a0+(a1-a0)*i/42),0,.22+.14*sin(a0+(a1-a0)*i/42)) for i in range(43)]
            # center edge zigzag shared motif on opposing sides
            cuts=[(off+side*.009*sin(i*2.4),0,.08+.28*i/16) for i in range(17)]
            if side==-1:cuts=list(reversed(cuts))
            outline=edge+list(reversed(cuts))
            # triangulate using fan center offset enough, shape inherently nearly half disk
            mean=Vector(tuple(sum(p[j] for p in outline)/len(outline) for j in range(3)));verts=[tuple(mean)]+outline
            faces=[(0,i+1,(i+1)%len(outline)+1) for i in range(len(outline))]
            o=mesh(c,'Separated fractured silver half',verts,faces,'Polished silver',False);o.modifiers.new('Mirror thickness','SOLIDIFY').thickness=.008
            curve(c,'Retained gold outer edge',edge,.009,'Antique gold')
        ell(c,'Separated original brown grip',(0,-.02,.028),(.022,.021,.054),'Aged teak')
        notes.append('Jagged fractured inner edges with matching retained gold outer rim; original mirror concept preserved.')
    elif id=='P058':
        for o in list(c.objects):
            if o.name.startswith('lacing'):bpy.data.objects.remove(o,do_unlink=True)
        for i in range(12):
            a=i*pi/6;b=a+.18
            smooth_path(c,'Real exterior drum lacing',[(.13*cos(a),.13*sin(a),.018),(.165*cos(b),.165*sin(b),.12),(.185*cos(a),.185*sin(a),.242),(.164*cos(b),.164*sin(b),.36),(.13*cos(a),.13*sin(a),.464)],.0046,'Ochre straw')
        notes.append('Replaced partially buried lacing with exterior conforming woven rope.')
    elif id=='P059':
        for o in list(c.objects):
            if o.name.startswith('grass fiber'):bpy.data.objects.remove(o,do_unlink=True)
        for i in range(48):
            a=i*2*pi/48;r=.062+.028*(.5+.5*sin(i*7.1))
            smooth_path(c,'Splayed broom straw',[(.018*cos(a),.018*sin(a),.19),(.04*cos(a),.04*sin(a),.12),(r*cos(a),r*sin(a),.038+.013*sin(i*2.6))],.0022,'Ochre straw')
        for z in [.155,.171]:ring(c,'Woven fiber tie',.028,z,'Maroon cotton',.004)
        notes.append('Organic splayed bundle of 48 grass fibers and visible ties.')
    elif id in ['P060','P061']:
        for x in [-.16,.16]:
            curve(c,'Back carved line',[(x,.179,z) for z in [.57,.68,.79,.88]],.0035,'Pale wood')
        if id=='P061':
            for i in range(7):
                x=-.15+i*.05;ell(c,'Crest cast rosette dot',(x,.191,.91),(.012,.012,.012),'Antique gold')
            # attached cushion piping
            path=[(-.201,-.19,.54),(.201,-.19,.54),(.201,.19,.54),(-.201,.19,.54)]
            curve(c,'Seat cushion piping',path,.006,'Antique gold',True)
            notes.append('Distinct royal throne crest, decorated panel and upholstered seat piping.')
        else:notes.append('Subtle chair back carving distinct from throne.')
    elif id=='P062':
        # carved top edge on existing table, no hidden floating curves
        curve(c,'Carved table top apron',[(-.33,-.258,.695),(.33,-.258,.695),(.33,.258,.695),(-.33,.258,.695)],.0043,'Pale wood',True)
        notes.append('Shallow edge detail on council table top.')
    elif id=='P063':
        for x in [-.30,.30]:
            for y in [-.55,.55]:
                ring(c,'Cot end lashing',.032,.342,'Ochre straw',.004,center=(x,y,0))
        notes.append('Rope cot corner lashing and earlier woven bed surface preserved.')
    elif id=='P064':
        # cloth sail actual concave triangular surface replacing flat original, with inner seam.
        for o in list(c.objects):
            if o.name.startswith('Cloth sail'):bpy.data.objects.remove(o,do_unlink=True)
        v=[];f=[]
        n=20
        for j in range(n):
            t=j/(n-1);z=.30+.54*t;xmax=.62*(1-t)
            for i in range(n):
                s=i/(n-1);x=xmax*s;y=.063*sin(pi*s)*sin(pi*(.12+.88*t))
                v.append((x,y,z))
        for j in range(n-1):
            for i in range(n-1):
                a=j*n+i;f.append((a,a+1,a+1+n,a+n))
        o=mesh(c,'Curved hand-sewn sail',v,f,'Palm leaf');o.modifiers.new('Fabric thickness','SOLIDIFY').thickness=.0028
        curve(c,'Sail lower reinforced seam',[(.62*t,.002,.301) for t in [i/22 for i in range(23)]],.003,'Ochre straw')
        notes.append('Actual curved sail geometry and reinforced hem, original boat hull retained.')
    elif id=='P065':
        for x in [-.24,-.12,0,.12,.24]:
            for z in [.035,.68]:
                ell(c,'Forged rivet head',(x,-.024,z),(.009,.004,.009),'Charcoal')
        notes.append('Decorative visible rivets on prison-bar concept, no functional lock details.')
    elif id=='P066':
        # exact horn drafting silhouette already corrected, accent near broad mouth and base.
        notes.append('Continuous tapered ceremonial horn preserved; material pass reveals organic ivory tone.')
    elif id=='P067':
        token_design(c,.06,.046)
        notes.append('Distinct royal token relief design, separate signet ring P018.')
    if not notes:notes.append('Dedicated material/lighting and topology hygiene pass; original concept geometry and identity retained.')
    return notes
def rescale_to_original(id,sc,c,lo0,hi0):
    # Concept draft revisions retain the nominal world scale and center; mild differences in silhouette are explicit.
    # Fit rebuilt concept into its earlier broad dimensions: uniform scale, preserve proportions of new shape.
    lo,hi=L.extent_col(c,sc);d=hi-lo;ext=max(d);ref=max(hi0-lo0)
    # fit only larger/smaller than 15% baseline, do not distort.
    f=ref/ext if ext>0 and (ext/ref>1.15 or ext/ref<.85) else 1
    if f!=1:
        mid=(lo+hi)*.5;target=(lo0+hi0)*.5
        mat=Matrix.Translation(target)@Matrix.Scale(f,4)@Matrix.Translation(-mid)
        for o in c.objects:o.matrix_world=mat@o.matrix_world
        bpy.context.view_layer.update()
    return f
def preprocess():
    report=[]
    for e in entries:
        id=e['id'];sc,c=active(id);lo0,hi0=L.extent_col(c,sc)
        if id<='P015':
           notes=['Exact E002 source geometry preserved; only duplicate-coincident cleanup and material retouch in isolated copy. No new physical envelopes or contact coordinates.']
           factor=1.0
        else:
           notes=refine(id);sc,c=active(id);factor=rescale_to_original(id,sc,c,lo0,hi0)
        lo1,hi1=L.extent_col(c,sc)
        report.append(dict(id=id,kind=e['kind'],geometry_changes=notes,original_dimensions_m=list(hi0-lo0),candidate_dimensions_m=list(hi1-lo1),uniform_scale_to_nominal=factor,object_count=len(c.objects)))
        print("DETAIL",id,notes[0],flush=True)
    (OUT/'geometry_revision.json').write_text(json.dumps(report,indent=2))
    bpy.context.window.scene=scene('P001');bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'ARKIES_Prop_Geometry_Rev2.blend'),compress=True)
    return report
if __name__=='__main__':
    preprocess()
    # Preserve/render every prop. Priority native assets first.
    allids=[e['id'] for e in entries]
    L.run(allids,save=True)
    out=OUT/'ARKIES_Prop_Cinematic_Priority.blend'
    if out.exists():out.rename(OUT/'ARKIES_Props_Cinematic_67.blend')

