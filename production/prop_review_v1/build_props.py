
import bpy,math,json,os,re,glob,hashlib,random,sys
from mathutils import Vector,Matrix
from math import sin,cos,pi
from pathlib import Path
ROOT=Path("/workspace/scratch/06e52428a14f")
OUT=ROOT/"prop_review"
SOURCES=ROOT/"places_recovery"/"canonical_repo"/"story"/"original"
OUT.mkdir(exist_ok=True)
(OUT/"renders").mkdir(exist_ok=True);(OUT/"native").mkdir(exist_ok=True)
entries=[]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def collect_match(names,filters):
    return [n for n in names if any(n==f or (f.endswith("*") and n.startswith(f[:-1])) for f in filters)]
# Each group records exact source object names, world-space evaluated geometry and original materials.
def native_groups(src,specs,frame=1):
    bpy.ops.wm.open_mainfile(filepath=str(src))
    scene=bpy.context.scene
    scene.frame_set(frame)
    dg=bpy.context.evaluated_depsgraph_get()
    names=[o.name for o in scene.objects if o.type in ("CURVE","MESH")]
    print("SOURCE",src,flush=True)
    for id,label,pats,keys in specs:
        selected=collect_match(names,pats)
        if not selected:
            print("MISSING",id,flush=True);continue
        col=bpy.data.collections.new("PROP_"+id)
        pts=[];copy=[]
        for name in selected:
            o=bpy.data.objects[name]; ev=o.evaluated_get(dg)
            m=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=dg)
            if not m.vertices:continue
            mw=ev.matrix_world.copy()
            m.transform(mw)
            obj=bpy.data.objects.new(name,m);col.objects.link(obj);copy.append(obj)
            pts.extend(v.co.copy() for v in m.vertices)
        if not pts:continue
        lo=Vector(tuple(min(v[i] for v in pts) for i in range(3)))
        hi=Vector(tuple(max(v[i] for v in pts) for i in range(3)))
        center=(lo+hi)*.5;center.z=lo.z
        for o in copy:o.data.transform(Matrix.Translation(-center))
        outpath=OUT/"native"/(id+".blend")
        bpy.data.libraries.write(str(outpath),{col},fake_user=True,compress=True)
        entries.append(dict(id=id,label=label,kind="NATIVE SOURCE SNAPSHOT (NOT APPROVAL)",source=str(src.relative_to(ROOT)) if src.is_relative_to(ROOT) else src.name,source_sha256=sha(src),source_frame=frame,source_objects=selected,dimensions_m=[round(v,5) for v in (hi-lo)],match=keys,mesh_vertices=sum(len(o.data.vertices) for o in copy),mesh_faces=sum(len(o.data.polygons) for o in copy)))
        print(id,len(copy),[round(v,4) for v in hi-lo],flush=True)
S1=ROOT/"E002_D01_Coupled_Pallu_Blouse_NativeFold_Candidate.blend"
S2=ROOT/"places_recovery/E002_Scene2_Portrait_Visual_CANDIDATE.blend"
S3=ROOT/"places_recovery/E002_S3_Opening_Stove_V5_ReviewReady_Candidate.blend"
native_groups(S1,[
 ("P001","Clay cup + buttermilk",["Buttermilk cup","Buttermilk inside cup"],["cup","buttermilk"]),
 ("P002","Pouring pitcher",["Pouring pitcher","Pitcher handle","Pitcher lip"],["pitcher","pour"]),
 ("P003","Churning pot & spindle",["Traditional buttermilk churn","Churn grip crossbar","Churn milk surface","Churn wooden spindle"],["churn","buttermilk"]),
 ("P004","Work stool",["Buttermilk work stool","Stool leg*"],["stool","seat"]),
 ("P005","Woven harvest basket",["Harvest reed basket*"],["basket"]),
 ("P006","Bronze vessel",["Small bronze vessel"],["vessel"]),
 ("P007","Water storage pot",["Water storage pot"],["water pot","earthen pot","filled pot","water jar"]),
 ("P008","Entrance water jar",["Water pot beside entrance"],["water pot","water jar"]),
 ("P009","Reed mat",["Reed mat individual warp*","Reed mat transverse weft*"],["mat"]),
],1)
native_groups(S2,[
 ("P010","Father's framed portrait",["Exact inherited father portrait painting","Original-style sleeve edge over painted wrist","Portrait finger brush line*","Portrait wooden rear stay","Scene2 father portrait backing","Scene2 teak frame*"],["portrait"]),
 ("P011","Household oil diya",["Scene2 small clay diya","Scene2 small wick flame","Scene2 diya oil dark reservoir"],["lamp","diya"]),
 ("P012","Portrait shrine stand",["Scene2 heirloom portrait stand top","Scene2 shrine crossbrace*","Scene2 shrine wooden leg*"],["stand","shrine"]),
],1)
native_groups(S3,[
 ("P013","Brass milk pot + lid",["S3 brass milk vessel","S3 fitted trembling brass lid","S3 lid turned lifting knob","S3 milk surface inside vessel"],["pot","lid","milk"]),
 ("P014","Clay stove and hearth",["S3 clay stove*","S3 plastered support plinth","S3 soot recess","S3 ember*"],["stove","hearth"]),
],1)
threadpath=Path("/workspace/shared/prop_review/E002_Thread_Prop_Continuity_Candidate.blend")
if threadpath.exists():
    bpy.ops.wm.open_mainfile(filepath=str(threadpath))
    names=[o.name for o in bpy.context.scene.objects if o.type in ("MESH","CURVE") and any(x in o.name.lower() for x in ("thread","knot","cord"))]
    print("THREAD candidates",names,flush=True)
    if names:
        native_groups(threadpath,[("P015","Right wrist black thread",names,["black thread","wrist thread","black knot","seal's thread","knot"])],1)
# Begin catalog independently of source scenes.
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine="BLENDER_WORKBENCH"
scene.render.threads_mode='FIXED';scene.render.threads=1
scene.display.shading.light='STUDIO';scene.display.shading.studiolight_rotate_z=.5
scene.display.shading.color_type='MATERIAL'
scene.display.shading.show_shadows=True;scene.display.shading.show_cavity=True
scene.display.shading.cavity_type='BOTH';scene.display.shading.curvature_ridge_factor=1.1;scene.display.shading.curvature_valley_factor=1.05
scene.display.shading.show_specular_highlight=True
scene.display.shading.background_type='WORLD';scene.world=bpy.data.worlds.new('Review neutral');scene.world.color=(.12,.145,.18)
scene.view_settings.view_transform="Standard"
scene.render.resolution_x=360;scene.render.resolution_y=360;scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG";scene.render.film_transparent=False
camera_data=bpy.data.cameras.new('Prop catalog camera')
camera=bpy.data.objects.new('Prop catalog camera',camera_data);scene.collection.objects.link(camera);scene.camera=camera
camera_data.type='ORTHO'
# Smooth lathe meshes, beveled solid and curve details; all proposed assets remain unapproved designs.
def material(name,color,metal=0,rough=.64):
    m=bpy.data.materials.get(name)
    if m:return m
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF");p.inputs['Base Color'].default_value=(*color,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
    return m
ochre=material('Terracotta',(.43,.18,.075));clay=material('Clay warm',(.56,.28,.13));clay2=material('Clay pale',(.69,.40,.23))
gold=material('Antique gold',(.76,.46,.14),.67,.31);bronze=material('Oxidized bronze',(.40,.26,.115),.57,.42)
silver=material('Polished silver',(.61,.67,.71),.84,.24);dark=material('Charcoal',(.035,.042,.05));stone=material('Deccan grey stone',(.28,.265,.24));stone2=material('Golden sandstone',(.63,.47,.27));white=material('Ivory',(.87,.79,.61))
wood=material('Aged teak',(.29,.145,.062));wood2=material('Pale wood',(.55,.32,.14));paper=material('Palm leaf',(.71,.59,.34));ink=material('Dark ink',(.1,.067,.04));red=material('Maroon cotton',(.49,.075,.055));blue=material('Indigo cotton',(.074,.158,.32));green=material('Wild leaf',(.11,.35,.12));grass=material('Ochre straw',(.61,.46,.18));yellow=material('Gold flame',(.99,.60,.06));amber=material('Amber flame',(.82,.23,.045));water=material('Water blue',(.16,.38,.53),.12,.27)
col=None
def link(o):
    for c in list(o.users_collection):c.objects.unlink(o)
    col.objects.link(o)
    return o
def setmat(o,m):o.data.materials.append(m);return o
def bevel(o,width=.01,seg=2):
    mod=o.modifiers.new('Soft crafted edges','BEVEL');mod.width=width;mod.segments=seg
    return o
def cube(n,pos,dim,m,be=.005,rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=pos);o=link(bpy.context.object);o.name=n;o.dimensions=dim
    if rot:o.rotation_euler=rot
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    setmat(o,m)
    if be:bevel(o,be)
    return o
def ell(n,pos,scale,m,rot=None,seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=12,location=pos);o=link(bpy.context.object);o.name=n;o.scale=scale
    if rot:o.rotation_euler=rot
    setmat(o,m)
    for p in o.data.polygons:p.use_smooth=True
    return o
def cyl(n,pos,r,d,m,rot=None,nv=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=nv,radius=r,depth=d,location=pos);o=link(bpy.context.object);o.name=n
    if rot:o.rotation_euler=rot
    setmat(o,m);bevel(o,min(.007,r*.12,d*.15))
    for p in o.data.polygons:p.use_smooth=True
    return o
def path(n,pts,r,m,closed=False):
    cv=bpy.data.curves.new(n,'CURVE');cv.dimensions='3D';cv.resolution_u=8;cv.bevel_depth=r;cv.bevel_resolution=2
    sp=cv.splines.new('POLY');sp.points.add(len(pts)-1)
    for i,p in enumerate(pts):sp.points[i].co=(*p,1)
    sp.use_cyclic_u=closed;o=bpy.data.objects.new(n,cv);col.objects.link(o);setmat(o,m);return o
def lathe(n,profile,m,segments=48,center=(0,0,0)):
    vs=[];fs=[]
    for r,z in profile:
        for i in range(segments):
            a=2*pi*i/segments;vs.append((center[0]+r*cos(a),center[1]+r*sin(a),center[2]+z))
    for k in range(len(profile)-1):
        for i in range(segments):fs.append((k*segments+i,k*segments+(i+1)%segments,(k+1)*segments+(i+1)%segments,(k+1)*segments+i))
    mesh=bpy.data.meshes.new(n);mesh.from_pydata(vs,[],fs);mesh.update();o=bpy.data.objects.new(n,mesh);col.objects.link(o);setmat(o,m)
    for p in mesh.polygons:p.use_smooth=True
    return o
def ring(n,r,z,m,w=.007,center=(0,0,0),axis='Z'):
    p=[(r*cos(i*2*pi/64),r*sin(i*2*pi/64),z) for i in range(64)]
    if axis=='Y':p=[(x,z,y) for x,y,z in p]
    return path(n,[(x+center[0],y+center[1],z+center[2]) for x,y,z in p],w,m,True)
def vessel(n,r,h,m=ochre,base=.7,lip=.8):
    prof=[(.001,0),(r*base,0),(r*base,0.025*h),(r*.96,h*.23),(r,h*.45),(r*.93,h*.67),(r*.71,h*.85),(r*lip,h*.97),(r*lip,h),(r*(lip-.07),h),(r*(lip-.10),h*.93),(r*.61,h*.82),(r*.83,h*.65),(r*.90,h*.45),(r*.86,h*.25),(r*.57,h*.07),(.001,h*.07)]
    lathe(n,prof,m)
    for z,rr in [(h*.22,r*.95),(h*.67,r*.934),(h*.978,r*lip)]:ring(n+" turning ridge",rr,z,m,.0025)
def flatpanel(n,w,h,th,m,z=0.0):
    cube(n,(0,0,z+h/2),(w,th,h),m,.012)
def cloth(n,w=.65,h=.55,m=blue):
    vs=[];fs=[];nx=30;ny=24
    for i in range(nx):
        for j in range(ny):
            x=(i/(nx-1)-.5)*w;y=(j/(ny-1)-.5)*h;z=.06+.04*sin(x*33+y*10)+.018*cos(y*38)
            vs.append((x,y,z))
    for i in range(nx-1):
        for j in range(ny-1):
            a=i*ny+j;fs.append((a,a+1,a+1+ny,a+ny))
    me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(n,me);col.objects.link(o);setmat(o,m)
    mo=o.modifiers.new('Woven thickness','SOLIDIFY');mo.thickness=.003
    for p in me.polygons:p.use_smooth=True
    for x in [-w/2,w/2]:path('woven selvedge',[(x,(j/(ny-1)-.5)*h,.06+.04*sin(x*33+((j/(ny-1)-.5)*h)*10)+.018*cos(((j/(ny-1)-.5)*h)*38)) for j in range(ny)],.005,white)
def book(n,bound=True):
    cube(n+' leaf stack',(0,0,.035),(.39,.28,.07),paper,.008)
    for z in [.005,.072]:
        cube(n+' cover',(0,0,z),(.41,.30,.012),wood if bound else paper,.007)
    for k in range(8):cube('ink ruled leaf',(0,.082-k*.018,.079),(.27-(k%3)*.027,.004,.002),ink,.001)
    if bound:
        for x in [-.15,.15]:path('binding cord',[(x,-.16,.025),(x,-.18,.06),(x,-.15,.087),(x,-.12,.067)],.007,grass)
def scroll(n):
    cube(n+' leaf',(0,0,.026),(.43,.23,.007),paper,.002)
    for x in [-.22,.22]:cyl('rolled ends',(x,0,.035),.022,.25,wood2,(pi/2,0,0))
    for k in range(7):
        path('ink mark',[(x,.075-.022*k,.032) for x in [-.17,-.04+.007*k,.02,.15-.016*(k%3)]],.0022,ink)
def ring_jewel(n='Royal signet ring'):
    ring(n,.055,.012,gold,.011);ell('seal stone',(0,.055,.025),(.025,.019,.010),red)
    for i in range(8):
        a=i*pi/4;ell('engraved bead',(.025*cos(a),.055+.018*sin(a),.034),(.004,.004,.003),gold)
def bell():
    lathe('Bell shell',[(.018,.18),(.035,.17),(.052,.145),(.075,.075),(.115,.025),(.124,0),(.108,0),(.098,.023),(.065,.071),(.04,.145),(.017,.167)],bronze)
    for z,r in [(.015,.12),(.055,.089),(.135,.054)]:ring('cast band',r,z,gold,.004)
    ring('suspension loop',.025,.0,bronze,.008,(0,0,.19),'Y')
    ell('clapper',(0,0,.045),(.018,.018,.035),dark)
    path('visible split seam',[(.121,0,.008),(.106,.006,.038),(.098,-.009,.054),(.079,.005,.078),(.070,-.004,.092)],.003,dark)
def bowl(n='Clay bowl'):
    lathe(n,[(.001,0),(.08,0),(.09,.012),(.13,.045),(.17,.092),(.167,.104),(.154,.104),(.145,.091),(.12,.045),(.07,.015),(.001,.015)],clay)
    ring('lip rim',.162,.103,clay2,.004)
def bag():
    ell('stuffed cloth bag',(0,0,.19),(.22,.14,.19),red)
    cube('sewn flap',(0,-.115,.26),(.38,.055,.14),wood,.012)
    for x in [-.13,.13]:path('strap',[(x,-.14,.05),(x,-.17,.25),(x,-.09,.38),(x,.10,.42),(x,.17,.26),(x,.15,.06)],.014,wood2)
    for x in [-.12,.12]:ell('bronze clasp',(x,-.16,.22),(.025,.012,.026),gold)
    for z in [.08,.14,.28]:path('saddle stitch',[(-.16+i*.025,-.142,z) for i in range(14)],.002,grass)
def plinth(n,r=.45,h=.17,m=stone):
    lathe(n,[(.001,0),(r*.96,0),(r,h*.10),(r,h*.4),(r*.87,h*.50),(r*.87,h*.85),(r*.93,h*.95),(r*.92,h),(.001,h)],m,14)
def simple_stone(n,r=.40,h=.72):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=1,location=(0,0,h*.52));o=link(bpy.context.object);o.name=n;o.scale=(r,r*.74,h*.52);setmat(o,stone2)
    for p in o.data.polygons:p.use_smooth=False
def teststone():
    plinth('Carved plinth',.51,.16)
    simple_stone('Smooth sacred test stone',.39,.62)
    for z,r in [(.16,.47),(.13,.49),(.385,.34)]:ring('subtle gold seal',r,z,gold,.007)
    # shallow stylized brass seal crossing the stone surface
    path('central inlay',[(-.17,-.278,.47),(0,-.306,.58),(.17,-.278,.47),(0,-.306,.36)],.009,bronze,True)
def wrappedlamp():
    lathe('Ancient temple diya',[(.001,0),(.055,0),(.088,.012),(.12,.037),(.14,.06),(.138,.075),(.12,.076),(.114,.065),(.096,.038),(.04,.023),(.001,.023)],ochre)
    ell('spout',(0,-.115,.065),(.044,.046,.014),clay)
    ring('lotus-like beaded lip',.134,.069,bronze,.004)
    for i in range(12):
        a=i*2*pi/12;ell('rim bead',(.127*cos(a),.127*sin(a),.074),(.013,.013,.004),clay2)
    path('dark wick',[(0,-.08,.075),(0,-.10,.083),(0,-.132,.086)],.006,dark)
def lantern():
    cyl('base',(0,0,.03),.12,.05,bronze);cyl('top',(0,0,.29),.12,.055,bronze)
    for i in range(6):
        a=i*pi/3;cyl('metal stanchion',(.098*cos(a),.098*sin(a),.15),.011,.24,bronze)
    ell('gold fire',(0,0,.11),(.025,.025,.07),yellow);ring('carrying loop',.07,.0,bronze,.013,(0,0,.345),'Y')
def peanut():
    for k in range(4):
        a=k*pi*.5
        for d in [-.012,.012]:ell('peanut lobe',(.035*cos(a)+d,.035*sin(a),.018),(.018,.012,.013),clay2,(0,0,a))
    # open folded green leaf packet with ribs
    for i in range(4):
        a=i*pi/2;o=ell('folded leaf',(.055*cos(a),.055*sin(a),.009),(.085,.045,.008),green,(0,.13,a))
        path('leaf midrib',[(0,0,.019),(.085*cos(a),.085*sin(a),.023)],.0015,grass)
def arrowbow():
    path('Curved fantasy bow',[(.025*sin(i*pi/64),.20*sin(i*pi/64),.92*i/64) for i in range(65)],.025,wood)
    path('Bow string',[(-.004,0,0),(-.004,0,.92)],.003,white)
    for z in [.39,.43,.47,.51]:ring('grip wrap',.035,z,red,.008,center=(.022,.19,0))
def quiver():
    lathe('Leather bow bag',[(.001,0),(.085,0),(.11,.06),(.095,.50),(.105,.59),(.095,.64),(.082,.64),(.072,.56),(.075,.08),(.001,.04)],wood)
    ring('edge',.102,.59,gold,.008);ring('lower binding',.105,.06,red,.012)
    for i in range(5):
        a=i*2*pi/5;cyl('decorative arrow shafts',(.045*cos(a),.045*sin(a),.43),.005,.73,wood2);ell('fletch',(.045*cos(a),.045*sin(a),.77),(.013,.006,.042),blue)
    path('carry strap',[(.10,0,.10),(.19,0,.32),(.10,0,.59)],.014,wood2)
def target():
    for x in [-.20,.20]:cube('Target stand leg',(x,.0,.35),(.064,.065,.7),wood,.009,(0,-.14 if x<0 else .14,0))
    cyl('woven target',(0,-.06,.58),.28,.065,grass,(pi/2,0,0))
    for r,m in [(.23,red),(.175,paper),(.12,red),(.055,dark)]:cyl('painted circular ring',(0,-.099-r*.001,.58),r,.008,m,(pi/2,0,0))
def staff():
    cyl('Wooden training staff',(0,0,.70),.034,1.4,wood2)
    for z in [.08,.12,1.28,1.32,.63,.67,.73,.77]:ring('cloth bindings',.037,z,red,.005)
def conch():
    # stylized spiral shell, visibly broken aperture instead of physical replica
    pts=[(.013*i*cos(i*.23),.013*i*sin(i*.23),.012*i) for i in range(40)]
    for i,p in enumerate(pts):
        if i%2==0:ell('shell whorl',p,(.113-i*.0018,.085-i*.0015,.07-i*.0012),white,(0,.25*i*.04,i*.23))
    path('broken dark line',[(-.13,.02,.08),(-.07,.075,.12),(-.02,.10,.17),(.06,.1,.18)],.012,dark)
def vial():
    lathe('Small mythical vial',[(.001,0),(.053,0),(.055,.016),(.052,.115),(.038,.15),(.018,.16),(.018,.20),(.016,.202),(.012,.20),(.012,.163),(.028,.157),(.04,.11),(.04,.025),(.001,.02)],water)
    cyl('Cork stopper',(0,0,.205),.017,.025,wood2);ring('gold neck band',.018,.185,gold,.004)
def mirror():
    cyl('mirror bronze back',(0,0,.27),.144,.035,bronze,(pi/2,0,0))
    cyl('silver face',(0,-.022,.27),.13,.009,silver,(pi/2,0,0))
    ring('gold beaded rim',.142,0,gold,.010,(0,-.027,.27),'Y')
    for i in range(16):
        a=i*2*pi/16;ell('rim bead',(.143*cos(a),-.032,.27+.143*sin(a)),(.007,.004,.007),gold)
    cyl('grip',(0,0,.075),.021,.18,wood2);ell('grip pommel',(0,0,-.01),(.035,.026,.025),bronze)
def gong():
    for x in [-.42,.42]:cube('wooden stand',(x,0,.46),(.07,.07,.92),wood,.009)
    cube('crossbeam',(0,0,.88),(.92,.09,.075),wood,.012)
    cyl('bronze resonator',(0,0,.48),.30,.055,bronze,(pi/2,0,0))
    cyl('gong boss',(0,-.039,.48),.10,.035,gold,(pi/2,0,0));ring('turned lip',.285,0,gold,.013,(0,-.04,.48),'Y')
    for x in [-.18,.18]:path('hanging rope',[(x,0,.72),(x,0,.84)],.01,grass)
def drum():
    lathe('Festival mridangam',[(.01,0),(.12,0),(.16,.06),(.18,.22),(.17,.40),(.125,.48),(.01,.48)],wood2)
    for z in [0,.48]:cyl('drum head',(0,0,z),.13,.022,paper);ring('rim',.13,z,red,.009)
    for i in range(12):
        a=i*pi/6;b=a+.24
        path('lacing',[(.13*cos(a),.13*sin(a),.015),(.18*cos(b),.18*sin(b),.24),(.13*cos(a),.13*sin(a),.47)],.007,grass)
def rope():
    for i in range(4):ring('coiled hemp',.14-.018*i,.025+.019*(i%2),grass,.014)
    path('free rope end',[(.14,0,.03),(.23,.04,.035),(.26,.13,.02),(.23,.20,.02)],.014,grass)
def key():
    ring('ornate key grip',.057,.03,bronze,.012,center=(0,.15,0));cyl('key shank',(0,0,.03),.012,.20,bronze,(pi/2,0,0))
    cube('ward',(0,-.10,.03),(.065,.035,.024),bronze,.003)
    for x in [-.025,.02]:cube('tooth',(x,-.13,.03),(.012,.04,.024),bronze,.003)
def sandals():
    for x in [-.075,.075]:
        o=ell('Leather sole',(x,0,.018),(.063,.16,.018),wood)
        path('toe strap',[(x-.04,.09,.025),(x,.105,.068),(x+.04,.09,.025)],.011,wood2)
        path('instep strap',[(x-.052,-.015,.025),(x,.015,.075),(x+.052,-.015,.025)],.012,wood2)
def banner():
    cyl('banner pole',(-.26,0,.42),.018,.84,wood)
    vs=[];fs=[]
    for i in range(15):
      for j in range(12):
        x=-.24+.49*i/14;z=.39+.34*j/11;vs.append((x,.026*sin(i*.39)*sin(j*.28),z))
    for i in range(14):
      for j in range(11):
        a=i*12+j;fs.append((a,a+1,a+13,a+12))
    me=bpy.data.meshes.new('Cloth pennant');me.from_pydata(vs,[],fs);o=bpy.data.objects.new('Cloth pennant',me);col.objects.link(o);setmat(o,red);o.modifiers.new('Cotton thickness','SOLIDIFY').thickness=.003
    ring('embroidered circle',.106,0,gold,.005,(0,-.035,.56),'Y')
def cart():
    cube('wood cart chassis',(0,0,.33),(.53,.93,.09),wood,.013)
    for x in [-.24,.24]:
      for y in [-.26,.26]:cube('corner stake',(x,y,.51),(.05,.05,.34),wood2,.008)
    for x in [-.25,.25]:
      for z in [.40,.53]:cube('cart side plank',(x,0,z),(.035,.85,.09),wood2,.007)
    for x in [-.33,.33]:
      path('wheel rim',[(x,.24*cos(a*pi/24),.25+.24*sin(a*pi/24)) for a in range(48)],.026,wood,True)
      for i in range(10):
        a=i*pi/5;path('wheel spoke',[(x,0,.25),(x,.22*cos(a),.25+.22*sin(a))],.014,wood2)
      ell('hub',(x,0,.25),(.046,.045,.045),bronze)
    path('yoke',[(-.12,-.2,.32),(-.12,-.9,.23),(.12,-.9,.23),(.12,-.2,.32)],.027,wood)
def caravan():
    cart()
    for y in [-.40,0,.40]:
      path('canopy rib',[(.30*cos(a*pi/24),y,.53+.30*sin(a*pi/24)) for a in range(25)],.015,wood2)
    vs=[];fs=[]
    for i in range(25):
      a=i*pi/24
      for j in range(8):vs.append((.306*cos(a),-.43+j*.86/7,.54+.306*sin(a)+.008*sin(j*2.2)))
    for i in range(24):
      for j in range(7):
        k=i*8+j;fs.append((k,k+1,k+9,k+8))
    me=bpy.data.meshes.new('Canopy');me.from_pydata(vs,[],fs);o=bpy.data.objects.new('Gold trimmed cloth canopy',me);col.objects.link(o);setmat(o,red);o.modifiers.new('Cloth thickness','SOLIDIFY').thickness=.004
def map_prop():
    scroll('Travel map')
    path('mountain path',[(-.13,-.07,.035),(-.09,-.01,.035),(.0,-.04,.035),(.055,.03,.035),(.14,.06,.035)],.004,red)
    for x,y in [(-.09,-.01),(.055,.03),(.14,.06)]:ring('city mark',.018,.036,ink,.002,(x,y,0))
def seal():
    cyl('Seal handle',(0,0,.095),.045,.15,wood2);ell('Seal pommel',(0,0,.19),(.065,.065,.04),wood)
    cyl('Brass seal',(0,0,.026),.068,.05,bronze);ring('Royal roundel',.056,.001,gold,.005)
def chair(throne=False):
    for x in [-.2,.2]:
      for y in [-.2,.2]:cube('leg',(x,y,.22),(.06,.06,.44),wood,.006)
    cube('seat',(0,0,.46),(.48,.46,.085),wood2,.012)
    cube('back',(0,.22,.72),(.47,.065,.48),wood,.018)
    for i in range(6):cube('back spindles',(-.19+i*.075,.17,.72),(.03,.035,.43),wood2,.005)
    if throne:
      cube('red seat cushion',(0,0,.52),(.43,.41,.08),red,.018)
      for x in [-.24,.24]:cube('carved arm rest',(x,.0,.68),(.08,.42,.06),gold,.018)
      ell('royal crest',(0,.21,1.03),(.13,.05,.10),gold)
def standtable():
    for x in [-.28,.28]:
      for y in [-.20,.20]:cube('leg',(x,y,.34),(.065,.065,.68),wood,.006)
    cube('table top',(0,0,.72),(.69,.51,.09),wood2,.01)
    for x in [-.28,.28]:cube('lower support',(x,0,.22),(.04,.43,.04),wood,.005)
def altar():
    plinth('Stone lotus pedestal',.34,.24,stone)
    for i in range(8):
      a=i*pi/4;ell('carved lotus petal',(.20*cos(a),.20*sin(a),.25),(.15,.08,.065),stone2,(0,0,a))
    ring('Lotus central rim',.12,.28,gold,.008);cyl('Central stone disk',(0,0,.28),.11,.03,stone)
def stone_shard():
    simple_stone('Rough shard',.22,.28)
def flower():
    for i in range(8):
      a=i*pi/4;ell('lotus petal',(.09*cos(a),.09*sin(a),.06),(.095,.032,.028),red,(0,-.13,a))
    ell('lotus center',(0,0,.055),(.045,.045,.035),gold)
def pen():
    path('palm-leaf stylus',[(0,-.17,.012),(0,.18,.012)],.006,wood2);ell('ink pot',(0,.24,.025),(.055,.055,.03),dark)
def broom():
    cyl('broom handle',(0,0,.46),.015,.85,wood2)
    for i in range(20):
      a=i*2*pi/20;path('grass fiber',[(.02*cos(a),.02*sin(a),.19),(.075*cos(a),.075*sin(a),.055)],.003,grass)
    ring('binding cord',.028,.17,red,.008)
def bed():
    for x in [-.28,.28]:
      for y in [-.52,.52]:cube('cot leg',(x,y,.18),(.055,.055,.36),wood,.009)
    for x in [-.30,.30]:cube('side rail',(x,0,.35),(.06,1.15,.07),wood2,.006)
    for y in [-.55,.55]:cube('end rail',(0,y,.35),(.6,.06,.07),wood2,.006)
    for j in range(25):path('rope weave',[(-.28,-.52+j*.043,.365),(.28,-.52+j*.043,.365)],.006,grass)
    for i in range(13):path('rope weave',[(i*.046-.28,-.52,.374),(i*.046-.28,.52,.374)],.006,grass)
def sew_spool():
    cyl("Spool core",(0,0,.05),.035,.085,wood2)
    cyl("Spool top",(0,0,.098),.055,.016,wood)
    cyl("Spool foot",(0,0,.008),.055,.016,wood)
    for i in range(12): ring("White thread winds",.046,.018+i*.006,white,.0035)
    path("Loose white sewing end",[(.047,0,.05),(.075,.015,.015),(.12,.02,.012),(.14,.05,.013)],.003,white)
def travel_token():
    cyl("Bronze challenge token",(0,0,.028),.072,.03,bronze)
    for i in range(8):
        a=i*pi/4;ell("Raised radial decoration",(.054*cos(a),.054*sin(a),.05),(.014,.007,.004),gold,(0,0,a))
    ring("Royal emblem rim",.063,.047,gold,.004)
def ceremonial_prop():
    cyl("Stylized decorative staff silhouette",(0,0,.66),.035,1.32,wood)
    for z in [.15,.21,.96,1.02]:ring("Brass bands",.038,z,gold,.008)
    ell("Decorative fantasy crest",(0,0,1.37),(.09,.035,.11),bronze)
    ell("Crystal crest",(0,-.033,1.37),(.035,.012,.048),red)
def bow_token():
    ring_jewel('Royal challenge token')
def boat():
    # stylized wooden hull
    vs=[];fs=[];n=30
    for i in range(n):
      t=i/(n-1);x=(t-.5)*1.4;ww=.14+.19*sin(t*pi)
      for j in range(13):
        a=-pi/2+j*pi/12;vs.append((x,ww*sin(a),.24-.18*cos(a)+.08*(abs(t-.5)*2)**3))
    for i in range(n-1):
      for j in range(12):
        k=i*13+j;fs.append((k,k+1,k+14,k+13))
    me=bpy.data.meshes.new('Curved wooden hull');me.from_pydata(vs,[],fs);o=bpy.data.objects.new('Wooden hull',me);col.objects.link(o);setmat(o,wood);o.modifiers.new('Hull wall','SOLIDIFY').thickness=.025
    for x in [-.30,0,.30]:cube('seat',(x,0,.24),(.11,.56,.045),wood2,.007)
    cyl('mast',(0,0,.55),.018,.70,wood2)
    vs=[(0,.0,.84),(0,.0,.29),(.62,.0,.30)];me=bpy.data.meshes.new('Sail');me.from_pydata(vs,[],[(0,1,2)]);o=bpy.data.objects.new('Cloth sail',me);col.objects.link(o);setmat(o,paper);o.modifiers.new('Woven thickness','SOLIDIFY').thickness=.004
def brokenmirror():
    mirror()
    # alternate state concept, no exact design change to base; seam is explicit visual fracture indication
    path('fracture seam',[(-.11,-.036,.34),(-.025,-.037,.285),(.02,-.038,.30),(.12,-.037,.21)],.004,dark)
def shield():
    simple_stone('Mountain heart fantasy stone shield',.42,.65)
    for i in range(3):path('Golden fantasy inlay',[(-.23,-.27,.22+i*.10),(0,-.32,.23+i*.10),(.22,-.27,.20+i*.10)],.006,gold)
def prisonbars():
    for x in [-.24,-.12,0,.12,.24]:
      cyl('Cell bar',(x,0,.36),.015,.72,dark)
    for z in [.035,.68]:cube('Cell rail',(0,0,z),(.57,.04,.06),dark,.008)
def flag_marker():
    cyl('Race standard',(0,0,.35),.014,.70,wood)
    vs=[(0,0,.68),(.24,0,.60),(0,0,.52)];me=bpy.data.meshes.new('Marker flag');me.from_pydata(vs,[],[(0,1,2)]);o=bpy.data.objects.new('Marker flag',me);col.objects.link(o);setmat(o,red);o.modifiers.new('cotton','SOLIDIFY').thickness=.005
    cyl('marker base',(0,0,.035),.10,.07,stone)
def training_horn():
    pts=[(.16*cos(a),0,.16*sin(a)+.18) for a in [i*pi/20-.5 for i in range(23)]]
    for i,p in enumerate(pts):
       if i%2==0:ell('horn shell',p,(.018+i*.002,.024+i*.002,.022+i*.001),white)
    ring('bronze bell end',.042,.12,bronze,.008)
def medallion():
    cyl('symbol disk',(0,0,.034),.09,.024,stone2);ring('hollow circle',.064,.049,dark,.008)
def blanket():
    cloth('Handwoven patched blanket',.72,.62,blue)
    path('visible white stitch',[(x,-.04,.064+.04*sin(x*33-.4)+.018*cos(-.04*38)+.007) for x in [-.34+i*.025 for i in range(28)]],.003,white)
def sling():
    cloth('Cloth arm sling',.62,.28,white)
    path('Tied support strap',[(-.30,0,.10),(-.27,.05,.20),(0,.08,.31),(.25,.02,.15),(.30,0,.08)],.012,white)
def cooking():
    bowl('Buttermilk serving bowl');ell('Cover cloth folded',(0,0,.11),(.15,.14,.012),blue)
def horn_token():
    ring_jewel('Signet ring')
def seal_relic():
    altar()
def flag_shunya():
    banner()
    # replace red flag surface with indigo black; retain painted circular emblem
    for o in col.objects:
        if o.name.startswith('Cloth pennant'):o.data.materials.clear();o.data.materials.append(dark)
def watercup():
    bowl('Water bowl');cyl('Water surface',(0,0,.073),.13,.002,water)
def add(id,label,func,keys,notes='Proposed craft design; not locked to native continuity.'):
    global col
    col=bpy.data.collections.new('PROP_'+id);scene.collection.children.link(col)
    func();bpy.context.view_layer.update()
    entries.append(dict(id=id,label=label,kind='CONCEPT RECONSTRUCTION - UNAPPROVED',match=keys,notes=notes))
    print("BUILT",id,label,flush=True)
concepts=[
("P016","Sacred testing stone",teststone,["testing stone","test stone","glowing stone","formal trial stone"]),
("P017","Leaf peanut packet",peanut,["peanut","leaf packet","leaf pouch"]),
("P018","Royal signet ring",ring_jewel,["signet ring","ring rolls","royal ring","Karthik's ring"]),
("P019","Wooden practice bow",arrowbow,["wooden bow","bow","archers"]),
("P020","Bow bag and arrows",quiver,["bow bag","arrow","quiver"]),
("P021","Cracked bronze bell",bell,["cracked bell","split bronze bell","tata's bell","bell"]),
("P022","Ancient temple diya (unlit)",wrappedlamp,["unlit diya","ancient diya","wrapped diya","diya","wick"]),
("P023","Hand lantern",lantern,["lantern","small lamp"]),
("P024","Stone shard",stone_shard,["stone shard","shard of rough stone","slab"]),
("P025","White-stitched blanket",blanket,["blanket","white seam","white stitch"]),
("P026","Cloth arm sling",sling,["arm sling","sling","bandage","wrap"]),
("P027","Serving bowl with cloth",cooking,["bowl of buttermilk","covered bowl","covered cup","serving bowl","bowls"]),
("P028","Sandals",sandals,["sandal","sandals"]),
("P029","Festival banner",banner,["banner","red and saffron banners","flag"]),
("P030","Race marker",flag_marker,["race marker","flag falls","race","boundary"]),
("P031","Archery target",target,["target","suspended target","archery"]),
("P032","Training staff",staff,["training staff","wooden staff","staff"]),
("P033","Palm leaf registration form",lambda:scroll('Palm leaf form'),["palm-leaf form","registration","form","signature"]),
("P034","Stylus and ink",pen,["pen","stylus","clerk writes","teacher records"]),
("P035","Invitation/admission scroll",lambda:scroll('Invitation scroll'),["scroll","palm-leaf letters","letter","envelope"]),
("P036","Silver handheld mirror",mirror,["silver mirror","mirror"]),
("P037","Water ledger",lambda:book('Water ledger'),["ledger","records","ranking","page"]),
("P038","Water jar",lambda:vessel('Earthen water storage jar',.18,.34,clay,lip=.58),["earthen pots","water pots","water jar","water pot"]),
("P039","Bronze trial gong",gong,["gong"]),
("P040","Water drinking bowl",watercup,["full cup","cup of water","water bowl","bowl"]),
("P041","Sewing thread coil",sew_spool,["sewing basket","white thread","cloth thread","thread from","rope"]),
("P042","Allied travel bag",bag,["travel bag","bag","packs"]),
("P043","Hemp return rope",rope,["return rope","rope","rope knot"]),
("P044","Small royal seal",seal,["royal seal","seal falls","seal token"]),
("P045","Travel map",map_prop,["map"]),
("P046","Carved mantra marker",medallion,["mantra marker","carved lock","symbol","circle mark"]),
("P047","Broken mystical conch",conch,["silent conch","conch fragment","conch"]),
("P048","Spiritual medicine vial",vial,["medicine vial","vial","mystical medicine"]),
("P049","Prison key",key,["prison key","key","cell lock"]),
("P050","Decorative fantasy weapon silhouette",ceremonial_prop,["practice weapon","weapon","spear point","spear"]),
("P051","Gold-trimmed caravan",caravan,["gold-trimmed caravan","caravan"]),
("P052","Village wooden cart",cart,["cart","broken cart canopy"]),
("P053","Memorial lotus",flower,["lotus","wildflowers","flower"]),
("P054","Stone lotus marker",altar,["stone lotus","lotus marker","carved lotus"]),
("P055","Mountain Heart stone shield",shield,["stone shield","mountain heart"]),
("P056","Shunya circle banner",flag_shunya,["shunya banner","fallen banner","empty circle"]),
("P057","Broken mirror state",brokenmirror,["mirror breaks","broken mirror","silver surface breaks"]),
("P058","Woven festival drum",drum,["festival drum","drum"]),
("P059","Portable broom",broom,["sweep","broom","sweeps"]),
("P060","Wooden seat",lambda:chair(False),["chair","bench","seat"]),
("P061","Five kingdom throne",lambda:chair(True),["throne","ornate seat","royal seat"]),
("P062","Council or registration table",standtable,["table","registration table"]),
("P063","Rope cot",bed,["cot","bed"]),
("P064","Boat with sail",boat,["boat","sail","boatman"]),
("P065","Prison barrier",prisonbars,["prison","bars","barrier"]),
("P066","Festival horn",training_horn,["horn signals","horn"]),
("P067","Royal challenge token",travel_token,["royal challenge token","challenge token","sigil","empty circle"]),
]
# Avoid using new concept for exact thread; absence is explicit.
for id,label,func,keys in concepts:
    if id=="P027": notes="Draft serving cover separate from exact E002 clay cup; not interchangeable."
    elif id in ("P022","P023"):notes="Separate story prop; household E002 lamp is P011, not an automatic alias."
    else:notes="New concept; user approval and functional fit pending."
    add(id,label,func,keys,notes)
# append native source snapshots, no source file modified
for e in entries:
    if not e['kind'].startswith('NATIVE'):continue
    with bpy.data.libraries.load(str(OUT/'native'/(e['id']+'.blend')),link=False) as (src,dst):
        dst.collections=[c for c in src.collections if c=='PROP_'+e['id']]
    col=dst.collections[0];scene.collection.children.link(col)
# build script mention linkage: evidence only, no claim all props enumerated.
scripts=[]
for p in sorted(SOURCES.glob('episode_*.json')):
    j=json.loads(p.read_text())['episode']
    for s in j['scenes']:
        for b in s['shots']:
            scripts.append((b['id'],b['action']))
for e in entries:
    occ=[]
    for bid,act in scripts:
        a=act.lower()
        if any(re.search(r'(?<![a-z])'+re.escape(k.lower())+r'(?![a-z])',a) for k in e['match']):
            occ.append(dict(beat_id=bid,action=act))
    e['occurrence_count']=len(occ);e['occurrences']=occ
# stage one object group at a time; hide the rest, frame orthographically from two angles.
def bounds(col):
    pts=[]
    for o in col.objects:
        if o.type not in ("MESH","CURVE"):continue
        pts.extend(o.matrix_world@Vector(p) for p in o.bound_box)
    return Vector(tuple(min(v[i] for v in pts) for i in range(3))),Vector(tuple(max(v[i] for v in pts) for i in range(3)))
allcols={e['id']:bpy.data.collections.get('PROP_'+e['id']) for e in entries}
for c in allcols.values():c.hide_render=True;c.hide_viewport=False
# Save a source file independent of render isolate: collections hide flags are unset.
for c in allcols.values():c.hide_render=False
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'ARKIES_Props_Review.blend'),compress=True)
for c in allcols.values():c.hide_render=True
for ix,e in enumerate(entries):
    col=allcols[e['id']]
    if not col or not col.objects:raise RuntimeError(e['id'])
    col.hide_render=False
    bpy.context.view_layer.update()
    lo,hi=bounds(col);target=(lo+hi)*.5;d=hi-lo;extent=max(d)
    if extent<=0:raise RuntimeError("empty "+e['id'])
    if 'dimensions_m' not in e:e['dimensions_m']=[round(v,5) for v in d]
    e['objects']=len(col.objects)
    e['preview_files']=[]
    for suffix,direction in [('front3q',Vector((2.4,-4,2.5))),('reverse3q',Vector((-3.3,4,2.4)))]:
        camera.location=target+direction.normalized()*extent*4
        camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
        camera_data.ortho_scale=extent*1.26+min(d)*.48
        dest=OUT/'renders'/(e['id']+'_'+suffix+'.png')
        scene.render.filepath=str(dest)
        bpy.ops.render.render(write_still=True)
        e['preview_files'].append(dest.name)
    # normalized mesh for three.js browser preview, retaining original per-prop coordinates in blend
    dg=bpy.context.evaluated_depsgraph_get()
    meshrows=[]
    for o in col.objects:
        if o.type not in ("MESH","CURVE"):continue
        ev=o.evaluated_get(dg);me=ev.to_mesh()
        if me is None:continue
        me.calc_loop_triangles()
        xyz=[list((ev.matrix_world@v.co-target)/extent) for v in me.vertices]
        idx=[list(t.vertices) for t in me.loop_triangles]
        default=[.5,.47,.42]
        mats=[list(m.diffuse_color[:3]) if m else default for m in me.materials]
        if idx and xyz:
            meshrows.append(dict(vertices=xyz,indices=idx,colors=mats or [default],face_material=[int(t.material_index) for t in me.loop_triangles]))
        ev.to_mesh_clear()
    (OUT/'renders'/(e['id']+'.mesh.json')).write_text(json.dumps(meshrows,separators=(',',':')))
    col.hide_render=True
    (OUT/'inventory_progress.json').write_text(json.dumps(entries,indent=2))
    print('RENDERED',ix+1,'/',len(entries),e['id'],flush=True)
(OUT/'inventory.json').write_text(json.dumps(entries,indent=2))
print("COMPLETE",len(entries),flush=True)

