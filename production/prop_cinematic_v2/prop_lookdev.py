
import bpy,math,bmesh,json,hashlib,random,os,sys,time
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi
P=Path('/workspace/scratch/06e52428a14f/prop_review')
OUT=P/'cinematic_v2'/'npr_probe';OUT.mkdir(exist_ok=True);(OUT/'renders').mkdir(exist_ok=True)
ORIGINAL=P/'ARKIES_Props_Independent_Scenes.blend'
bpy.ops.wm.open_mainfile(filepath=str(ORIGINAL))
entries=json.loads((P/'inventory.json').read_text()); byid={e['id']:e for e in entries}
def clamp(v,minv=0,maxv=1):return max(minv,min(maxv,v))
def colorscale(c,f,b=(1,1,1)):return tuple(clamp(c[i]*f*b[i],0,1) for i in range(3))+(1,)
def ramp(tree,inp,points,mode='EASE',loc=(0,0)):
    n=tree.nodes.new('ShaderNodeValToRGB');n.location=loc;n.color_ramp.interpolation=mode
    els=n.color_ramp.elements
    while len(els)>2:els.remove(els[-1])
    els[0].position=points[0][0];els[0].color=points[0][1]
    els[1].position=points[-1][0];els[1].color=points[-1][1]
    for k,c in points[1:-1]:els.new(k).color=c
    if inp:tree.links.new(inp,n.inputs['Fac'])
    return n.outputs['Color']
def tex_noise(tree,coord,scale=9,detail=2,rough=.62,loc=(0,0)):
    n=tree.nodes.new('ShaderNodeTexNoise');n.location=loc;n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=rough;tree.links.new(coord,n.inputs['Vector']);return n.outputs['Fac']
def mix(tree,a,b,fac=1,mode='MULTIPLY',loc=(0,0)):
    n=tree.nodes.new('ShaderNodeMixRGB');n.blend_type=mode;n.location=loc
    def setv(key,v):
        if isinstance(v,bpy.types.NodeSocket):tree.links.new(v,n.inputs[key])
        else:n.inputs[key].default_value=v
    setv(0,fac);setv(1,a);setv(2,b)
    return n.outputs['Color']
def wave(tree,coord,scale,axis='Z',distortion=.0,loc=(0,0)):
    n=tree.nodes.new('ShaderNodeTexWave');n.location=loc;n.wave_type='BANDS';n.bands_direction=axis;n.wave_profile='SIN'
    n.inputs['Scale'].default_value=scale;n.inputs['Distortion'].default_value=distortion;n.inputs['Detail'].default_value=2.5;n.inputs['Detail Scale'].default_value=1.9;n.inputs['Detail Roughness'].default_value=.52
    tree.links.new(coord,n.inputs['Vector']);return n.outputs['Fac']
def vscale(tree,coord,xyz,loc):
    n=tree.nodes.new('ShaderNodeVectorMath');n.operation='MULTIPLY';n.location=loc;n.inputs[1].default_value=xyz;tree.links.new(coord,n.inputs[0]);return n.outputs['Vector']
def family(name):
    n=name.lower()
    if 'portrait painting' in n or 'exact father' in n:return 'painting'
    if 'vertex palette' in n:return 'thread'
    if 'flame' in n or 'ember' in n:return 'flame'
    if 'milk' in n:return 'milk'
    if 'water blue' in n:return 'water'
    if any(s in n for s in ['gold','silver','brass','bronze','copper','lamp aged rim']):return 'metal'
    if any(s in n for s in ['wood','teak','timber','ladle']):return 'wood'
    if any(s in n for s in ['woven','straw','reed']):return 'fiber'
    if any(s in n for s in ['cotton','indigo','maroon']):return 'cloth'
    if any(s in n for s in ['stone','sandstone','mortar','soot']):return 'stone'
    if any(s in n for s in ['terracotta','clay','stove']):return 'clay'
    if any(s in n for s in ['palm leaf','ivory']):return 'paper'
    if 'wild leaf' in n:return 'leaf'
    return 'matte'
rough={'clay':.76,'wood':.65,'fiber':.84,'cloth':.88,'stone':.82,'metal':.35,'thread':.59,'paper':.7,'leaf':.65,'milk':.42,'water':.19,'matte':.7,'painting':.82,'flame':.3}
MATMAP={}
def make_mat(old):
    nm=old.name
    if nm in MATMAP:return MATMAP[nm]
    kind=family(nm)
    new=old.copy();new.name='ARKIES Stylized V2 | '+nm
    new['source_material']=nm;new['lookdev_family']=kind
    base=tuple(old.diffuse_color[:3])
    if kind=='painting':
        # Keep exact packed art pixels, assign actual existing image texture to a quiet diffuse/emissive surface.
        nt=new.node_tree;tex=next((n for n in nt.nodes if n.type=='TEX_IMAGE' and n.image),None)
        if tex:
            im=tex.image;nt.nodes.clear()
            tex=nt.nodes.new('ShaderNodeTexImage');tex.image=im;tex.location=(-480,120)
            diffuse=nt.nodes.new('ShaderNodeBsdfDiffuse');diffuse.location=(-210,170);nt.links.new(tex.outputs['Color'],diffuse.inputs['Color'])
            em=nt.nodes.new('ShaderNodeEmission');em.location=(-210,-70);nt.links.new(tex.outputs['Color'],em.inputs['Color']);em.inputs['Strength'].default_value=.70
            mx=nt.nodes.new('ShaderNodeMixShader');mx.inputs[0].default_value=.66;nt.links.new(diffuse.outputs[0],mx.inputs[1]);nt.links.new(em.outputs[0],mx.inputs[2])
            out=nt.nodes.new('ShaderNodeOutputMaterial');out.location=(240,0);nt.links.new(mx.outputs[0],out.inputs['Surface'])
        MATMAP[nm]=new;return new
    new.use_nodes=True;nt=new.node_tree;nt.nodes.clear();lk=nt.links;ns=nt.nodes
    tc=ns.new('ShaderNodeTexCoord');tc.location=(-1300,200);coords=tc.outputs['Generated']
    rgb=ns.new('ShaderNodeRGB');rgb.outputs[0].default_value=(*base,1);rgb.location=(-1100,525)
    pigment=rgb.outputs[0]
    # low-frequency crafted pigment, directional turning lines/wood, no busy photoreal noise
    if kind=='thread':
        a=ns.new('ShaderNodeVertexColor');a.layer_name='Cloth and skin';a.location=(-1050,500)
        # Preserve inherited black-red vertex colors. Floor on pigment only to show thread shape.
        pigment=mix(nt,a.outputs['Color'],(.028,.012,.019,1),.24,'MIX',(-750,500))
        pat=wave(nt,coords,23,'DIAGONAL',.30,(-1050,150))
        relief=ramp(nt,pat,[(0,(.72,.73,.78,1)),(.50,(.93,.94,.96,1)),(1,(1,1,1,1))],loc=(-790,160))
        pigment=mix(nt,pigment,relief,.31,'MULTIPLY',(-510,520))
    elif kind in ['clay','wood','fiber','cloth','stone','paper','metal','leaf']:
        corr=coords
        sc={'clay':(1,1,1.65),'wood':(4.4,4.4,.48),'fiber':(5,5,2),'cloth':(3,3,2.5),'stone':(1,1,1),'paper':(1,2.4,1),'metal':(1.0,1.0,1.15),'leaf':(.9,2.0,1)}[kind]
        corr=vscale(nt,coords,sc,(-1200,-30))
        noise=tex_noise(nt,corr,{'wood':6.5,'stone':6,'clay':7.2,'cloth':10,'fiber':8,'paper':5,'metal':3.7,'leaf':5}[kind],1.8,.62,(-1000,-40))
        # use modest pigment variation; original palette remains near mid value
        if kind=='metal':
            points=[(0,colorscale(base,.84,(1,.97,.91))),(.36,colorscale(base,.96)),(.62,colorscale(base,1.06,(1,1,.96))),(1,colorscale(base,1.12,(1,1,.94)))]
        elif kind=='clay':
            points=[(0,colorscale(base,.82,(1,.94,.91))),(.36,colorscale(base,.94)),(.62,colorscale(base,1.03,(1,.99,.96))),(1,colorscale(base,1.10,(1,.97,.90)))]
        else:
            points=[(0,colorscale(base,.68,(1,.91,.90))),(.36,colorscale(base,.89)),(.62,colorscale(base,1.04,(1,.98,.94))),(1,colorscale(base,1.16,(1,.96,.89)))]
        variation=ramp(nt,noise,points,loc=(-790,-10))
        pigment=variation
        if kind=='clay':
            pat=wave(nt,coords,8,'Z',1.9,(-1010,-270))
            line=ramp(nt,pat,[(0,(.77,.72,.70,1)),(.22,(.94,.90,.86,1)),(.59,(1,1,1,1)),(1,(1,1,1,1))],loc=(-780,-240))
            pigment=mix(nt,pigment,line,.18 if kind=='clay' else .45,'MULTIPLY',(-500,150))
        if kind=='wood':
            gr=wave(nt,corr,5.5,'X',4.5,(-1010,-270))
            line=ramp(nt,gr,[(0,(.70,.58,.48,1)),(.25,(.93,.88,.80,1)),(.67,(1.0,.98,.93,1)),(1,(1,1,1,1))],loc=(-780,-240))
            pigment=mix(nt,pigment,line,.18 if kind=='clay' else .45,'MULTIPLY',(-500,150))
        if kind=='fiber':
            wx=wave(nt,coords,13,'X',.7,(-1030,-290));wz=wave(nt,coords,11,'Z',.18,(-1030,-520))
            weave=mix(nt,wx,wz,.60,'MULTIPLY',(-770,-330))
            bands=ramp(nt,weave,[(0,(.55,.48,.33,1)),(.42,(.80,.75,.55,1)),(.68,(1,.94,.77,1)),(1,(1,.98,.86,1))],loc=(-525,-260))
            pigment=mix(nt,pigment,bands,.43,'MULTIPLY',(-270,150))
        if kind=='cloth':
            n1=wave(nt,coords,33,'X',.24,(-1030,-290));n2=wave(nt,coords,34,'Y',.19,(-1030,-520))
            weave=mix(nt,n1,n2,.45,'MULTIPLY',(-770,-330))
            bands=ramp(nt,weave,[(0,(.79,.80,.84,1)),(.58,(1,.99,.97,1)),(1,(1,1,1,1))],loc=(-525,-260))
            pigment=mix(nt,pigment,bands,.3,'MULTIPLY',(-270,150))
    if kind=='flame':
        sep=ns.new('ShaderNodeSeparateXYZ');sep.location=(-1000,160);lk.new(coords,sep.inputs[0])
        color=ramp(nt,sep.outputs['Z'],[(0,(.48,.10,.02,1)),(.18,(1,.44,.03,1)),(.48,(1,.84,.23,1)),(.83,(1,.57,.06,1)),(1,(.76,.21,.024,1))],loc=(-760,160))
        e=ns.new('ShaderNodeEmission');e.location=(-100,160);lk.new(color,e.inputs['Color']);e.inputs['Strength'].default_value=1.15
        out=ns.new('ShaderNodeOutputMaterial');out.location=(220,160);lk.new(e.outputs[0],out.inputs['Surface'])
        MATMAP[nm]=new;return new
    # Camera-visible NPR normal ramp, deterministic across CPU samples. Exposed world-key vector
    # mirrors actual stage key direction; neutral diffuse fallback prevents emissive light leaks.
    # Actual Cycles ground occlusion is computed separately on geometry. No image filters.
    geo=ns.new('ShaderNodeNewGeometry');geo.location=(-680,-610)
    dot=ns.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';dot.label='Art-directed world key direction';dot.location=(-465,-610)
    lk.new(geo.outputs['Normal'],dot.inputs[0]);dot.inputs[1].default_value=tuple(Vector((-2.6,-4.0,5.0)).normalized())
    mr=ns.new('ShaderNodeMapRange');mr.location=(-240,-610);mr.inputs['From Min'].default_value=-1;mr.inputs['From Max'].default_value=1;mr.inputs['To Min'].default_value=0;mr.inputs['To Max'].default_value=1;lk.new(dot.outputs['Value'],mr.inputs['Value'])
    if kind=='metal':shades=[(0,(.27,.23,.38,1)),(.43,(.39,.33,.43,1)),(.48,(.58,.46,.52,1)),(.61,(.76,.65,.57,1)),(.65,(.91,.82,.68,1)),(.84,(1,.99,.85,1))]
    elif kind=='thread':shades=[(0,(.45,.43,.66,1)),(.39,(.50,.47,.65,1)),(.5,(.70,.61,.84,1)),(.66,(.94,.86,.95,1)),(.85,(1,1,.97,1))]
    else:shades=[(0,(.37,.30,.43,1)),(.42,(.45,.36,.48,1)),(.48,(.62,.51,.58,1)),(.59,(.76,.64,.65,1)),(.65,(.91,.84,.76,1)),(.84,(1,.98,.90,1))]
    shade=ramp(nt,mr.outputs['Result'],shades,loc=(0,-600))
    color=mix(nt,pigment,shade,1,'MULTIPLY',(205,150))
    # grazing rim and limited reflection lobe, art-direct silhouette highlight. 
    if kind in ['metal','clay','milk','water','leaf','thread']:
        inc=ns.new('ShaderNodeVectorMath');inc.operation='NORMALIZE';inc.location=(-680,-870);lk.new(geo.outputs['Incoming'],inc.inputs[0])
        add=ns.new('ShaderNodeVectorMath');add.operation='ADD';add.location=(-460,-870);lk.new(inc.outputs['Vector'],add.inputs[0]);add.inputs[1].default_value=tuple(Vector((-2.6,-4.0,5.0)).normalized())
        norm=ns.new('ShaderNodeVectorMath');norm.operation='NORMALIZE';norm.location=(-235,-870);lk.new(add.outputs['Vector'],norm.inputs[0])
        halfdot=ns.new('ShaderNodeVectorMath');halfdot.operation='DOT_PRODUCT';halfdot.location=(-20,-870);lk.new(norm.outputs['Vector'],halfdot.inputs[0]);lk.new(geo.outputs['Normal'],halfdot.inputs[1])
        h={'metal':.43,'clay':.09,'milk':.13,'water':.23,'leaf':.10,'thread':.035}[kind]
        hcol=ramp(nt,halfdot.outputs['Value'],[(0,(0,0,0,1)),(.80,(0,0,0,1)),(.91,(h*.33,h*.25,h*.16,1)),(.97,(h,h*.83,h*.58,1)),(1,(h,h*.94,h*.73,1))],loc=(210,-900))
        color=mix(nt,color,hcol,1,'ADD',(420,130))
    em=ns.new('ShaderNodeEmission');em.location=(620,170);lk.new(color,em.inputs['Color']);em.inputs['Strength'].default_value=1
    fallback=ns.new('ShaderNodeBsdfDiffuse');fallback.location=(620,-55);lk.new(pigment,fallback.inputs['Color'])
    lp=ns.new('ShaderNodeLightPath');lp.location=(600,-370)
    mx=ns.new('ShaderNodeMixShader');mx.location=(850,150);lk.new(lp.outputs['Is Camera Ray'],mx.inputs[0]);lk.new(fallback.outputs[0],mx.inputs[1]);lk.new(em.outputs[0],mx.inputs[2])
    out=ns.new('ShaderNodeOutputMaterial');out.location=(1050,170);lk.new(mx.outputs[0],out.inputs['Surface'])
    new.diffuse_color=(*base,1);new["roughness_family"]=rough[kind]
    MATMAP[nm]=new;return new
def extent_col(co,scene):
    bpy.context.window.scene=scene;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();pts=[]
    for o in co.objects:
        if o.type not in ['MESH','CURVE']:continue
        ev=o.evaluated_get(dg);m=ev.to_mesh()
        if m and len(m.vertices):pts.extend(ev.matrix_world@v.co for v in m.vertices)
        ev.to_mesh_clear()
    lo=Vector(tuple(min(v[i] for v in pts) for i in range(3)));hi=Vector(tuple(max(v[i] for v in pts) for i in range(3)))
    return lo,hi
def zero_tri_count(m):
    m.calc_loop_triangles();return sum(t.area<=1e-13 for t in m.loop_triangles)
def repair_degenerate(o):
    if o.type!='MESH':return (0,0,0,0)
    m=o.data;before=zero_tri_count(m);old_n=len(m.vertices)
    if before:
        # Only merge coincident vertices (within 1e-7 m). Source coordinates untouched.
        if o.data.users>1:o.data=o.data.copy();m=o.data
        bm=bmesh.new();bm.from_mesh(m);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-7)
        if len(bm.edges):bmesh.ops.dissolve_degenerate(bm,dist=1e-8,edges=list(bm.edges))
        bad=[f for f in bm.faces if f.calc_area()<=1e-13]
        if bad:bmesh.ops.delete(bm,geom=bad,context='FACES_ONLY')
        bm.to_mesh(m);bm.free();m.update()
    after=zero_tri_count(m)
    return before,after,old_n,len(m.vertices)
def enable_materials(co):
    for o in co.objects:
        if o.type not in ['MESH','CURVE']:continue
        for i,m in enumerate(o.data.materials):
            if m:o.data.materials[i]=make_mat(m)
def light(sc,name,pos,aim,energy,size,color):
    la=bpy.data.lights.new(name,'AREA');la.energy=energy;la.shape='DISK';la.size=size;la.color=color
    ob=bpy.data.objects.new(name,la);sc.collection.objects.link(ob);ob.location=pos;ob.rotation_euler=(aim-pos).to_track_quat('-Z','Y').to_euler()
    return ob
def add_floor(sc,co,lo,hi):
    d=hi-lo;extent=max(d);center=(lo+hi)*.5
    mesh=bpy.data.meshes.new(sc.name+'_floor_mesh')
    z=lo.z-extent*.004
    vs=[(center.x+x*extent*15,center.y+y*extent*15,z) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    mesh.from_pydata(vs,[],[(0,1,2,3)]);ob=bpy.data.objects.new('LOOKDEV ground (not prop geometry)',mesh);sc.collection.objects.link(ob)
    ma=bpy.data.materials.new('Lookdev stage AO | '+sc.name);ma.diffuse_color=(.36,.29,.23,1);ma.use_nodes=True
    nt=ma.node_tree;nt.nodes.clear();ns=nt.nodes;lk=nt.links
    ao=ns.new('ShaderNodeAmbientOcclusion');ao.inputs['Color'].default_value=(1,1,1,1);ao.inputs['Distance'].default_value=extent*.26;ao.samples=16
    shade=ramp(nt,ao.outputs['AO'],[(0,(.075,.045,.040,1)),(.20,(.15,.10,.09,1)),(.60,(.28,.23,.20,1)),(1,(.37,.31,.26,1))],loc=(0,0))
    em=ns.new('ShaderNodeEmission');lk.new(shade,em.inputs['Color']);out=ns.new('ShaderNodeOutputMaterial');lk.new(em.outputs[0],out.inputs['Surface'])
    ob.data.materials.append(ma);return ob
def setup(sc,co,lo,hi,asset_id):
    center=(lo+hi)*.5;d=hi-lo;extent=max(d)
    sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=8;sc.cycles.use_denoising=False;sc.cycles.max_bounces=1;sc.cycles.diffuse_bounces=0;sc.cycles.glossy_bounces=0;sc.render.resolution_x=sc.render.resolution_y=400;sc.render.resolution_percentage=100
    sc.render.threads_mode='FIXED';sc.render.threads=2
    sc.render.image_settings.file_format='PNG';sc.render.film_transparent=False
    sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=0;sc.view_settings.gamma=1
    world=bpy.data.worlds.new('Cinematic lookdev neutral | '+asset_id);world.use_nodes=True
    bg=world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.17,.13,.10,1);bg.inputs['Strength'].default_value=.26;sc.world=world
    if asset_id=='P015':
        bg.inputs['Color'].default_value=(.39,.32,.27,1);bg.inputs['Strength'].default_value=.95
    # Relative staging across tiny and large models. Actual authored dimensions unchanged.
    keypos=center+Vector((-2.6,-4.0,5.0))*extent
    fillpos=center+Vector((4.0,-2.0,2.0))*extent
    rimpos=center+Vector((1.0,3.2,4.2))*extent
    light(sc,'LOOKDEV warm key',keypos,center,extent**2*780,extent*3.0,(1,.86,.70))
    light(sc,'LOOKDEV cool fill',fillpos,center,extent**2*260,extent*2.8,(.72,.83,1))
    light(sc,'LOOKDEV amber rim',rimpos,center,extent**2*650,extent*2.0,(1,.79,.55))
    add_floor(sc,co,lo,hi)
    cam=sc.camera;cam.data.type='ORTHO';cam.data.clip_start=max(.00001,extent*.002);cam.data.clip_end=max(100,extent*100)
    # thin contour line only on prop collection, not stage
    sc.render.use_freestyle=True
    fs=sc.view_layers[0].freestyle_settings
    line=fs.linesets[0] if fs.linesets else fs.linesets.new('Prop silhouette')
    line.select_by_collection=True;line.collection=co;line.collection_negation='INCLUSIVE'
    line.select_by_edge_types=True
    for attr,val in [('select_silhouette',True),('select_border',True),('select_crease',False),('select_edge_mark',False),('select_external_contour',True),('select_material_boundary',False),('select_contour',False),('select_ridge_valley',False),('select_suggestive_contour',False)]:
        if hasattr(line,attr):setattr(line,attr,val)
    line.linestyle.color=(.055,.035,.045);line.linestyle.thickness=1.05;line.linestyle.alpha=.88
    return center,d,extent
def cam_view(sc,co,asset_id,center,d,extent,reverse=False):
    if asset_id=='P010':
        obj=next(o for o in co.objects if o.name.startswith('Exact inherited'))
        normal=obj.data.polygons[0].normal
        direction=(-normal+Vector((.12,-.19,.27))) if reverse else normal+Vector((-.08,.22,.18))
    elif asset_id=='P015':direction=Vector((-2,1,-2)) if reverse else Vector((1,-2,3))
    else:direction=Vector((-3.3,4,2.4)) if reverse else Vector((2.4,-4,2.5))
    cam=sc.camera;cam.location=center+direction.normalized()*extent*4;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=extent*1.38+min(d)*.52
    if asset_id=='P015':
       # actual thread lies aligned to wrist axis in snapshot; don't cast floor into underside view.
       for ob in sc.objects:
           if ob.name.startswith('LOOKDEV ground'):ob.hide_render=True
    # frame target within camera, no cropping.
def setup_prop(id):
    sc=next(s for s in bpy.data.scenes if s.name.startswith(id+' ·'))
    bpy.context.window.scene=sc;co=bpy.data.collections['PROP_'+id]
    lo0,hi0=extent_col(co,sc)
    geom=[]
    for o in co.objects:
        if o.type=='MESH':geom.append((o.name,*repair_degenerate(o)))
    enable_materials(co)
    lo,hi=extent_col(co,sc);delta=max(abs(x) for x in list(lo-lo0)+list(hi-hi0))
    c,d,e=setup(sc,co,lo,hi,id)
    return sc,co,c,d,e,dict(id=id,source_kind=byid[id]['kind'],native=(id<='P015'),before_bounds_m=[list(lo0),list(hi0)],after_bounds_m=[list(lo),list(hi)],max_bbox_coordinate_delta_m=delta,mesh_cleanup=geom,degenerate_triangles_before=sum(a[1] for a in geom),degenerate_triangles_after=sum(a[2] for a in geom))
def run(ids,save):
    metrics=[]
    for ix,id in enumerate(ids):
        sc,co,c,d,e,row=setup_prop(id)
        for suffix,rev in [('warm_front3q',False),('warm_reverse3q',True)]:
            cam_view(sc,co,id,c,d,e,rev)
            p=OUT/'renders'/(id+'_'+suffix+'.png');sc.render.filepath=str(p)
            bpy.ops.render.render(write_still=True)
        cam_view(sc,co,id,c,d,e,False)
        metrics.append(row)
        (OUT/'native_progress.json').write_text(json.dumps(metrics,indent=2))
        if ix+1 in (15,30,45,60):
            bpy.context.window.scene=next(s for s in bpy.data.scenes if s.name.startswith('P001 ·'))
            bpy.ops.wm.save_as_mainfile(filepath=str(OUT/('ARKIES_Prop_Cinematic_Checkpoint_%03d.blend'%(ix+1))),compress=True)
        print('STYLED',id,'dims',row['max_bbox_coordinate_delta_m'],'triangles',row['degenerate_triangles_before'],row['degenerate_triangles_after'],flush=True)
    if save:
        bpy.context.window.scene=next(s for s in bpy.data.scenes if s.name.startswith('P001 ·'));bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'ARKIES_Prop_Cinematic_Priority.blend'),compress=True)
    (OUT/'native_metrics.json').write_text(json.dumps(metrics,indent=2))
if __name__=='__main__':
    arguments=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    ids=arguments if arguments else [f'P{i:03d}' for i in range(1,16)]
    run(ids,save=True)

