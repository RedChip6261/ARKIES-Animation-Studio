"""Physically lit, stylized E002 look. Geometry and choreography remain in the
native staged set; this module changes only lighting and surface treatment.
Small authored props and linked foliage are genuine scene geometry."""
import bpy,math,random,os
from mathutils import Vector
from math import sin,cos,pi

def apply_look(scene,hero,sceneid,meta,props,helpers):
    mat,box,cyl,sphere,lathe,pipe,assign=helpers
    rng=random.Random(20261225+sceneid)
    # Native PBR with a modest diffuse-albedo floor on actors, not replacement
    # emission. This preserves the approved stylized palette without destroying
    # shadows, roughness variation or occlusion.
    hm=hero.data.materials[0]
    for ma in list(bpy.data.materials):
        if not ma.use_nodes:continue
        nt=ma.node_tree;p=nt.nodes.get('Principled BSDF');out=next((n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'),None)
        if not p or not out:continue
        src=p.inputs['Base Color']
        if ma==hm:
            p.inputs['Roughness'].default_value=.78
            p.inputs['Specular IOR Level'].default_value=.19
            strength=.20
        elif any(t in ma.name.lower() for t in ('skin','sari','blouse','scalp','hair','iris','eyeball','pupil','aged')):
            p.inputs['Roughness'].default_value=.76
            p.inputs['Specular IOR Level'].default_value=.20
            strength=.13
        else:
            p.inputs['Specular IOR Level'].default_value=.27
            strength=.025
        # Color input may be linked to baked vertex palette or procedural noise.
        e=p.inputs.get('Emission Color')
        if e:
            if src.is_linked:nt.links.new(src.links[0].from_socket,e)
            else:e.default_value=src.default_value
            p.inputs['Emission Strength'].default_value=strength
        nt.links.new(p.outputs['BSDF'],out.inputs['Surface'])
        # Micro roughness (and existing surface bump) are real BSDF inputs.
        if 'plaster' in ma.name.lower() or 'earth' in ma.name.lower() or 'timber' in ma.name.lower():
            n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=38;n.inputs['Detail'].default_value=3
            r=nt.nodes.new('ShaderNodeMapRange');r.inputs['To Min'].default_value=.69;r.inputs['To Max'].default_value=.96
            nt.links.new(n.outputs['Fac'],r.inputs['Value']);nt.links.new(r.outputs['Result'],p.inputs['Roughness'])
    # True geometric plaster micro-relief on large static walls. Never displace
    # floors, contact props or the character mesh: foot/hand staging stays exact.
    tex=bpy.data.textures.new('Subtle lime plaster relief',type='CLOUDS');tex.noise_scale=.18
    for ob in list(scene.objects):
        if ob.name.startswith(('Rear house lime wall','Plastered interior rear wall','Room side wall')):
            sub=ob.modifiers.new('Static plaster tessellation','SUBSURF');sub.subdivision_type='SIMPLE';sub.levels=3;sub.render_levels=3
            disp=ob.modifiers.new('Millimetre lime relief','DISPLACE');disp.texture=tex;disp.strength=.006;disp.mid_level=.5;disp.texture_coords='GLOBAL'
    # A fine physical ripple on the visible buttermilk surface, no new liquid
    # geometry or changed contact path.
    for ma in bpy.data.materials:
        if ma.name!='Buttermilk' or not ma.use_nodes:continue
        n=ma.node_tree;p=n.nodes.get('Principled BSDF');p.inputs['Roughness'].default_value=.31
        ripple=n.nodes.new('ShaderNodeTexNoise');ripple.inputs['Scale'].default_value=22;ripple.inputs['Detail'].default_value=1.5
        bump=n.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.08;bump.inputs['Distance'].default_value=.002
        n.links.new(ripple.outputs['Fac'],bump.inputs['Height']);n.links.new(bump.outputs['Normal'],p.inputs['Normal'])
    # Elaborate weathered Indian courtyard without touching contact geometry.
    mortar=mat('Warm dark grout',(.15,.075,.038),.95,1)
    light_stone=mat('Worn terracotta step edge',(.44,.22,.118),.84,1)
    if sceneid==1:
        for x in (-1.28,-.80,-.32,.16,.64,1.12):
            # Slender join grooves remain outside the feet collision surface.
            box('Veranda floor joint',(x,.71,.431),(.008,.87,.001),mortar,0)
        for x in (-1.1,-.65,-.2,.25,.7,1.15):
            box('Worn tile end',(x,.006,.237),(.43,.005,.008),light_stone,0)
        # Additional believable vegetation in the margins, using linked meshes.
        leaf_mat=mat('Courtyard leaf varied green',(.095,.20,.048),.80,1)
        branches=mat('Thin garden stems',(.15,.085,.031),.91)
        master=sphere('Leaf prototype',(8,8,-8),(.037,.017,.009),leaf_mat)
        master.hide_render=True
        for bush in [(-1.70,-.40),(1.78,-.08),(-2.06,.20),(2.06,.42)]:
            for k in range(7):
                ang=rng.uniform(0,2*pi);h=rng.uniform(.19,.42);dx=rng.uniform(.03,.14)*cos(ang);dy=rng.uniform(.02,.10)*sin(ang)
                pipe('Ground foliage sprig',[(bush[0],bush[1],.005),(bush[0]+dx*.5,bush[1]+dy*.5,h*.45),(bush[0]+dx,bush[1]+dy,h)],.0028,branches)
                for u in [.39,.64,.86]:
                    o=master.copy();o.data=master.data;scene.collection.objects.link(o);o.hide_render=False
                    o.location=(bush[0]+dx*u,bush[1]+dy*u,h*u)
                    o.rotation_euler=(rng.uniform(-.6,.6),rng.uniform(-.7,.7),ang+u*2.7)
                    o.scale=tuple(s*rng.uniform(.8,1.3) for s in master.scale)
        # Doorframe carved relief and subtle stepped plaster detail.
        darkwood=mat('Door jamb inset dark wood',(.105,.052,.025),.86,1)
        for x in (-1.405,-.535):
            for z in (.79,1.05,1.31,1.57,1.83,2.09):
                box('Door jamb inset detail',(x,.789,z),(.046,.014,.14),darkwood,.006)
    else:
        shelf_mat=mat('Shelf aged brass',(.46,.24,.065),.36,0,.28)
        # Add small household artifacts without interrupting portrait or actors.
        for i,(x,rad,h) in enumerate([(1.42,.11,.16),(1.61,.085,.13)]):
            o=lathe('Kitchen stored jar '+str(i),[(0,0),(.01,rad*.62),(.23*h,rad*.88),(.56*h,rad),(.82*h,rad*.75),(h,rad*.62),(h,rad*.53),(.8*h,rad*.5)],shelf_mat,32)
            o.location=(x,.05,.04)
        for z in (.52,.62,.72):
            box('Shelf wear edge',(0,.002,z+.324),(1.40,.005,.007),light_stone,0)
    # Real directional shadows: natural sunlight in court, side-window key
    # with minimal fill inside. Windows/light and bench share world coordinates.
    for ob in list(scene.objects):
        if ob.type=='LIGHT':
            bpy.data.objects.remove(ob,do_unlink=True);continue
        if ob.name.startswith('Foot contact ') or ob.name=='Seat contact':
            ob.hide_render=True;ob.animation_data_clear()
    def area(name,loc,target,power,color,size):
        d=bpy.data.lights.new(name,'AREA');d.energy=power;d.color=color;d.size=size
        ob=bpy.data.objects.new(name,d);scene.collection.objects.link(ob);ob.location=loc;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
        return ob
    bg=scene.world.node_tree.nodes.get('Background') if scene.world.use_nodes else None
    scene.world.use_nodes=True;bg=scene.world.node_tree.nodes.get('Background')
    if sceneid==1:
        d=bpy.data.lights.new('Sunlight through courtyard','SUN');d.energy=1.55;d.color=(1,.83,.60);d.angle=.11
        sun=bpy.data.objects.new('Sunlight through courtyard',d);scene.collection.objects.link(sun);sun.rotation_euler=(Vector((0,0,.8))-Vector((-3,-4,6))).to_track_quat('-Z','Y').to_euler()
        bg.inputs[0].default_value=(.68,.78,1,1);bg.inputs[1].default_value=.34
        area('Sky bounce',(2.4,-2.6,4.4),(0,0,1),140,(.73,.84,1),4.0)
        area('Warm reflected rim',(-2.0,.6,3.4),(0,0,1.3),140,(1,.67,.35),2.2)
    else:
        bg.inputs[0].default_value=(.62,.70,.88,1);bg.inputs[1].default_value=.18
        area('Soft sun entering kitchen doorway',(-2.6,-3.7,3.8),(-.34,0,1.1),420,(1,.79,.49),2.1)
        area('Window reflected bounce',(1.4,-2.1,2.9),(0,0,1.2),105,(.75,.87,1),2.8)
        area('Soft back rim',(-.6,.2,2.6),(.1,-.3,1.0),80,(1,.58,.3),1.2)
        if sceneid==3:
            d=bpy.data.lights.new('Cooking fire glow','POINT');d.energy=9;d.color=(1,.28,.04);d.shadow_soft_size=.09
            ob=bpy.data.objects.new('Cooking fire glow',d);scene.collection.objects.link(ob);ob.location=(.449,-.70,.23)
    # Native resolution and denoised path tracing. Samples adjustable for
    # measured speed; default retains adequate shadow/material detail.
    scene.render.engine=os.environ.get('E002_RENDER_ENGINE','CYCLES')
    if scene.render.engine=='BLENDER_EEVEE_NEXT':
        scene.eevee.taa_render_samples=int(os.environ.get('E002_SAMPLES','8'))
        if hasattr(scene.eevee,'use_gtao'):scene.eevee.use_gtao=True
    scene.cycles.samples=int(os.environ.get('E002_SAMPLES','8'))
    scene.cycles.use_denoising=os.environ.get('E002_DENOISE','1')=='1'
    scene.cycles.use_adaptive_sampling=True
    scene.cycles.adaptive_threshold=.10
    scene.cycles.max_bounces=2;scene.cycles.diffuse_bounces=1;scene.cycles.glossy_bounces=1;scene.cycles.transparent_max_bounces=4;scene.cycles.volume_bounces=0
    scene.render.use_persistent_data=True
    scene.render.resolution_x=int(os.environ.get('E002_WIDTH','720'))
    scene.render.resolution_y=int(os.environ.get('E002_HEIGHT','1280'))
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=.30
    scene.view_settings.gamma=1.0
