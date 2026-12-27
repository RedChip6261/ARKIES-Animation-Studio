
from pathlib import Path
import bpy,json,math,sys,shutil
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from math import sin,cos,pi
P=Path('/workspace/scratch/06e52428a14f/prop_review/cinematic_v2')
sys.path.insert(0,str(P));import prop_lookdev as L
from shadow_studio import attach_shadow
L.OUT=P/'all';OUT=L.OUT
CK=OUT/'ARKIES_Prop_Cinematic_Checkpoint_015.blend'
bpy.ops.wm.open_mainfile(filepath=str(CK))
raw_metrics=json.loads((OUT/'native_progress.json').read_text());metrics=[r for r in raw_metrics if r['id']<='P015']
assert len(metrics)==15
def get_sc(id):return next(s for s in bpy.data.scenes if s.name.startswith(id+' ·'))
def C(id):return bpy.data.collections['PROP_'+id]
def active(id):s=get_sc(id);bpy.context.window.scene=s;bpy.context.view_layer.update();return s,C(id)
def mesh(c,n,verts,faces,mat,smooth=True):
    m=bpy.data.meshes.new(n);m.from_pydata(verts,[],faces);m.update();o=bpy.data.objects.new(n,m);c.objects.link(o);o.data.materials.append(bpy.data.materials[mat])
    for p in m.polygons:p.use_smooth=smooth
    return o
def curve(c,n,pts,r,mat):
    cv=bpy.data.curves.new(n,'CURVE');cv.dimensions='3D';cv.bevel_depth=r;cv.bevel_resolution=2;sp=cv.splines.new('POLY');sp.points.add(len(pts)-1)
    for p,v in zip(sp.points,pts):p.co=(*v,1)
    o=bpy.data.objects.new(n,cv);c.objects.link(o);cv.materials.append(bpy.data.materials[mat]);return o
def ellipse(c,n,xy,z,a,b,mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=(xy[0],xy[1],z));o=bpy.context.object;o.name=n;o.scale=(a,b,a*.45)
    for co in list(o.users_collection):co.objects.unlink(o)
    c.objects.link(o);o.data.materials.append(bpy.data.materials[mat]);return o
# Two specific native visual checks discovered in the actual first-pass renders.
# Keep original portrait painting pixels, preserve geometry; avoid noisy physical diffuse mix on the flat artwork.
sc,c=active('P010')
paint=next(o for o in c.objects if o.name.startswith('Exact inherited father portrait painting'))
for ma in paint.data.materials:
    if not ma or not ma.use_nodes:continue
    nt=ma.node_tree;tex0=next((n for n in nt.nodes if n.type=='TEX_IMAGE' and n.image),None)
    if not tex0:continue
    image=tex0.image;nt.nodes.clear();ns=nt.nodes;lk=nt.links
    tex=ns.new('ShaderNodeTexImage');tex.image=image;tex.location=(-550,160)
    em=ns.new('ShaderNodeEmission');em.location=(-220,160);lk.new(tex.outputs['Color'],em.inputs['Color']);em.inputs['Strength'].default_value=.99
    df=ns.new('ShaderNodeBsdfDiffuse');df.location=(-220,-80);lk.new(tex.outputs['Color'],df.inputs['Color'])
    lp=ns.new('ShaderNodeLightPath');lp.location=(-550,-230);mx=ns.new('ShaderNodeMixShader');mx.location=(80,130);lk.new(lp.outputs['Is Camera Ray'],mx.inputs[0]);lk.new(df.outputs[0],mx.inputs[1]);lk.new(em.outputs[0],mx.inputs[2])
    out=ns.new('ShaderNodeOutputMaterial');out.location=(300,130);lk.new(mx.outputs[0],out.inputs['Surface'])
for r in metrics:
    if r['id']=='P010':r['native_style_repair']='Exact packed father portrait image sampled by clean camera-ray shader; preserved pixels and geometry.'
# Attach the actually visible missing tiny cotton wick from oil surface to flame base.
# This lies strictly inside prior native bounding envelope; all original mesh objects remain unchanged.
sc,c=active('P011')
flame=next(o for o in c.objects if o.name.startswith('Scene2 small wick flame'))
oil=next(o for o in c.objects if o.name.startswith('Scene2 diya oil dark reservoir'))
def obj_pts(ob):return [ob.matrix_world@v.co for v in ob.data.vertices]
fv=obj_pts(flame);ov=obj_pts(oil);zmin=min(v.z for v in fv);ztop=max(v.z for v in ov)
near=[v for v in fv if v.z<=zmin+.004]
xy=(sum(v.x for v in near)/len(near),sum(v.y for v in near)/len(near))
wick=curve(c,'Connected actual cotton wick candidate',[(xy[0]-.003,xy[1],ztop-.001),(xy[0]-.001,xy[1],(ztop+zmin)*.5),(xy[0],xy[1],zmin+.003)],.0018,'Charcoal')
wick.data.materials[0]=L.make_mat(wick.data.materials[0])
for r in metrics:
    if r['id']=='P011':r['native_style_repair']='Supplemental cotton wick joins existing oil surface to existing flame base; added within prior original physical envelope, original meshes unchanged.'
# Stove actual render review: glowing rectangular bars looked unrealistically neon.
# Keep exact coal/wood chunks and change only native surface material, plus soot on actual inward wall faces.
sc,c=active('P014')
stove=[o for o in c.objects if 'clay stove' in o.name]
for o in c.objects:
    if o.name.startswith('S3 ember'):
        for ma in o.data.materials:
            if not ma or not ma.use_nodes:continue
            nt=ma.node_tree;nt.nodes.clear();ns=nt.nodes;lk=nt.links
            tc=ns.new('ShaderNodeTexCoord');tc.location=(-750,100)
            vo=ns.new('ShaderNodeTexVoronoi');vo.feature='DISTANCE_TO_EDGE';vo.inputs['Scale'].default_value=7.2;vo.location=(-530,120);lk.new(tc.outputs['Generated'],vo.inputs['Vector'])
            ramp=ns.new('ShaderNodeValToRGB');ramp.location=(-280,120)
            ramp.color_ramp.elements[0].position=0;ramp.color_ramp.elements[0].color=(.68,.16,.025,1);ramp.color_ramp.elements[1].position=.09;ramp.color_ramp.elements[1].color=(.035,.015,.012,1);ramp.color_ramp.elements.new(.035).color=(.24,.053,.018,1);lk.new(vo.outputs['Distance'],ramp.inputs['Fac'])
            em=ns.new('ShaderNodeEmission');em.location=(0,120);em.inputs['Strength'].default_value=1;lk.new(ramp.outputs['Color'],em.inputs['Color']);out=ns.new('ShaderNodeOutputMaterial');out.location=(220,120);lk.new(em.outputs[0],out.inputs['Surface'])
# Reuse exact original soot pigment, applied to inward surfaces facing actual hearth opening.
soot=bpy.data.materials.get('ARKIES Stylized V2 | S3 stove soot') or L.make_mat(bpy.data.materials['S3 stove soot'])
if len(stove)>=3:
    centers=[sum((o.matrix_world@v.co for v in o.data.vertices),Vector((0,0,0)))/len(o.data.vertices) for o in stove]
    hearth=sum(centers,Vector((0,0,0)))/len(centers)
    for o,ctr in zip(stove,centers):
        dir=Vector((hearth.x-ctr.x,hearth.y-ctr.y,0)).normalized()
        if soot.name not in [m.name for m in o.data.materials if m]:o.data.materials.append(soot)
        ix=list(o.data.materials).index(soot)
        for face in o.data.polygons:
            normal=(o.matrix_world.to_3x3()@face.normal).normalized()
            if normal.dot(dir)>.70:face.material_index=ix
for r in metrics:
    if r['id']=='P014':r['native_style_repair']='Exact source stove/chunks unchanged; actual inward wall soot pigmentation and restrained charcoal ember fissure shader.'
# Neutral shape review repair: wider base and taper on ceremonial test stone; no detached inlay.
sc,c=active('P016');body=next(o for o in c.objects if o.name.startswith('Carved organic rock body'))
zs=[v.co.z for v in body.data.vertices];z0,z1=min(zs),max(zs)
target=[.52,.70,.83,.94,1,.94,.80,.54,.19]
for i,v in enumerate(body.data.vertices):
    t=round((v.co.z-z0)/(z1-z0)*8)
    t=max(0,min(t,8));orig=max(.12,sin(pi*t/8)**.67);f=target[t]/orig
    centerx=.025*sin(pi*t/8);v.co.x=centerx+(v.co.x-centerx)*f;v.co.y*=f
bpy.context.view_layer.update();ev=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
for o in c.objects:
    if o.name.startswith('Conforming symbolic inlay'):
        for sp in o.data.splines:
            for p in sp.points:
                hit,loc,normal,ix=ev.ray_cast(Vector((p.co.x,-1,p.co.z)),Vector((0,1,0)))
                if hit:p.co.y=loc.y-.002
# Neutral shape review repair: natural layered lotus, rounded cupped petals, no inflated oval blobs.
sc,c=active('P053')
for o in list(c.objects):bpy.data.objects.remove(o,do_unlink=True)
def lotus_petal(c,a,length,width,zbase,rad,steep,mat):
    vs=[];fs=[];nu=18;nv=12
    for i in range(nu):
        u=i/(nu-1)
        w=width*(.04+.96*sin(pi*u)**.58)
        z=zbase+steep*(u**1.3)
        for j in range(nv):
            v=(j/(nv-1)-.5)*2
            x=rad+length*u;y=w*v
            zz=z+.017*(v*v)*sin(pi*u)**.9+.012*sin(pi*u)
            vs.append((x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),zz))
    for i in range(nu-1):
        for j in range(nv-1):
            k=i*nv+j;fs.append((k,k+1,k+nv+1,k+nv))
    o=mesh(c,'Organic layered cupped lotus petal',vs,fs,mat);o.modifiers.new('Fine petal thickness','SOLIDIFY').thickness=.0018
for i in range(8):lotus_petal(c,i*pi/4,.145,.044,.008,.027,.044,'Maroon cotton')
for i in range(7):lotus_petal(c,i*2*pi/7+.25,.095,.031,.035,.018,.057,'Clay pale')
ellipse(c,'Natural lotus seed pod',(0,0),.065,.035,.035,'Antique gold')
for i in range(10):
    a=i*2*pi/10;ellipse(c,'Seed opening',(.020*cos(a),.020*sin(a)),.079,.004,.004,'Oxidized bronze')
# Neutral review repair: correctly triangulated irregular cut outline from tessellation; no triangle fan through concave cut.
sc,c=active('P057')
for o in list(c.objects):bpy.data.objects.remove(o,do_unlink=True)
for side,off in [(-1,-.022),(1,.022)]:
    a0=-pi/2 if side==1 else pi/2;a1=a0+pi
    edge=[(off+.14*cos(a0+(a1-a0)*i/48),0,.22+.14*sin(a0+(a1-a0)*i/48)) for i in range(49)]
    zig=[(off+side*.007*sin(i*2.2),0,.08+.28*i/20) for i in range(21)]
    zig[0]=(off,0,.08);zig[-1]=(off,0,.36)
    if side==1:cuts=list(reversed(zig[1:-1]))
    else:cuts=zig[1:-1]
    outline=edge+cuts
    vec=[Vector((p[0],p[2],0)) for p in outline]
    tri=tessellate_polygon([vec])
    idx={tuple(round(x,8) for x in v):i for i,v in enumerate(vec)}
    faces=[tuple(int(v) if isinstance(v,int) else idx[tuple(round(x,8) for x in v)] for v in t) for t in tri]
    o=mesh(c,'Actual separated irregular silver mirror shard',outline,faces,'Polished silver',False);o.modifiers.new('Glass thickness','SOLIDIFY').thickness=.007
    curve(c,'Retained curved gold half rim',edge,.009,'Antique gold')
ellipse(c,'Separated original handle',(0,-.02),.028,.022,.021,'Aged teak').scale.z=.052
# Material revision: reduce woven stripes frequency and contrast to keep anime surface clean.
for ma in bpy.data.materials:
    if ma.name.startswith('ARKIES Stylized V2 | Woven reeds patina') and ma.use_nodes:
        for n in ma.node_tree.nodes:
            if n.type=='TEX_WAVE':
                n.inputs['Scale'].default_value=13 if n.bands_direction=='X' else 11
            if n.type=='MIX_RGB' and n.blend_type=='MULTIPLY' and abs(n.inputs[0].default_value-.62)<.05:
                n.inputs[0].default_value=.43
# Update neutral proof for three shapes from source candidate before new cinematic shading.
grev=json.loads((OUT/'geometry_revision.json').read_text())
for id in ['P016','P053','P057']:
    sc,c=active(id);lo,hi=L.extent_col(c,sc);center=(lo+hi)*.5;d=hi-lo;extent=max(d)
    # temporary neutral renderer does not modify prop geometry
    sc.render.engine='BLENDER_WORKBENCH';sc.render.use_freestyle=False;sc.render.resolution_x=sc.render.resolution_y=320;sc.render.resolution_percentage=100
    sd=sc.display.shading;sd.light='STUDIO';sd.color_type='SINGLE';sd.single_color=(.63,.61,.58);sd.show_shadows=True;sd.show_cavity=True;sd.cavity_type='WORLD';sd.background_type='WORLD'
    if not sc.world:sc.world=bpy.data.worlds.new('Neutral')
    sc.world.color=(.12,.145,.18)
    L.cam_view(sc,c,id,center,d,extent,False)
    sc.render.filepath=str(OUT/'neutral'/(id+'_neutral_front.png'));bpy.ops.render.render(write_still=True)
    for r in grev:
        if r['id']==id:
            r['geometry_changes'].append({'P016':'Neutral review corrected narrow unstable-looking test stone base into standing monolith and refit actual inlay to surface.','P053':'Neutral review rounded and layered cupped lotus petals.','P057':'Neutral review replaced triangle fan with actual concave cut tessellation, preventing cut-edge hole artifacts.'}[id])
            r['candidate_dimensions_m']=list(d);r['object_count']=len(c.objects)
for r in grev:
    if r['id']=='P011':
        r['geometry_changes'].append('Actual native missing flame-to-oil connection repaired by tiny cotton wick within source envelope; supplemental object; original mesh vertices preserved.')
    if r['id']=='P010':r['geometry_changes'].append('Exact painting pixels retained; clean native camera shader removes diffuse sampling grain on flat art.')
    if r['id']=='P014':r['geometry_changes'].append('Native stove inward soot pigment and charcoal fissure material on exact original embers; geometry unchanged.')
(OUT/'geometry_revision.json').write_text(json.dumps(grev,indent=2))
# Preserve first-pass actual render evidence and use new native shadow stage; keep P015 isolation.
(OUT/'before_cast_shadow').mkdir(exist_ok=True)
for id in [f'P{i:03d}' for i in range(1,16)]:
    for suffix in ['warm_front3q','warm_reverse3q']:
        f=OUT/'renders'/(id+'_'+suffix+'.png')
        if f.exists():shutil.copy2(f,OUT/'before_cast_shadow'/f.name)
bpy.context.window.scene=get_sc('P001');bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'ARKIES_Props_Cinematic_Shadow_Base.blend'),compress=True)
entries=L.entries
for j,e in enumerate(entries):
    id=e['id']
    if id<='P015':
        sc,c=active(id);row=next(r for r in metrics if r['id']==id)
        lo,hi=L.extent_col(c,sc);center=(lo+hi)*.5;d=hi-lo;extent=max(d)
        if id=='P015':
            # This exact black-thread inspection is isolated, no ground to cast a shadow onto.
            row['cast_shadow_stage']='Isolated thread macro; no ground plane rendered'
            continue
    else:
        sc,c,center,d,extent,row=L.setup_prop(id);lo=Vector(row['after_bounds_m'][0]);metrics.append(row)
    attach_shadow(sc,c,id,OUT,center,extent,lo);row['cast_shadow_stage']='Actual C++ 21-sample projection into packed Blender ground texture plus native AO'
    for suffix,rev in [('warm_front3q',False),('warm_reverse3q',True)]:
        L.cam_view(sc,c,id,center,d,extent,rev);sc.render.filepath=str(OUT/'renders'/(id+'_'+suffix+'.png'));bpy.ops.render.render(write_still=True)
    L.cam_view(sc,c,id,center,d,extent,False)
    (OUT/'shadow_metrics_progress.json').write_text(json.dumps(metrics,indent=2))
    print('CINEMATIC_FINAL_CANDIDATE',id,flush=True)
    if j+1 in [15,30,45,60]:
        bpy.context.window.scene=get_sc('P001');bpy.ops.wm.save_as_mainfile(filepath=str(OUT/('ARKIES_Prop_Cinematic_Shadow_Checkpoint_%03d.blend'%(j+1))),compress=True)
bpy.context.window.scene=get_sc('P001')
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'ARKIES_Props_Cinematic_67.blend'),compress=True)
(OUT/'native_metrics.json').write_text(json.dumps(metrics,indent=2))
print('FINAL_67_NATIVE_STUDIO_SAVED',len(metrics),flush=True)

