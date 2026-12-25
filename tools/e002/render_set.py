"""Native 3D staged review from actual ARKIES actor point caches.
Each set shares the same coordinates used by the contact choreography.
All pictures are rendered, no cutout motion or frame duplication."""
import bpy, math, sys, json, pathlib, random, os
from mathutils import Vector,Quaternion
from math import sin, cos, pi
P=pathlib.Path(sys.argv[sys.argv.index('--')+1]).resolve()
O=pathlib.Path(sys.argv[sys.argv.index('--')+2]).resolve()
still='--still' in sys.argv[sys.argv.index('--')+3:]
props=json.loads((P/'props.json').read_text());meta=json.loads((P/'description.json').read_text())
scene=bpy.context.scene; random.seed(21)
O.mkdir(parents=True,exist_ok=True)
def mat(name,c,rough=.82,noise=0,metal=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;nt=m.node_tree;b=nt.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
 if noise:
  n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=15;n.inputs['Detail'].default_value=3.5
  cr=nt.nodes.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.12;cr.color_ramp.elements[0].color=(*(v*.66 for v in c),1);cr.color_ramp.elements[1].position=.89;cr.color_ramp.elements[1].color=(*(min(1,v*1.27) for v in c),1)
  nt.links.new(n.outputs['Fac'],cr.inputs[0]);nt.links.new(cr.outputs[0],b.inputs['Base Color'])
  bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.16;bump.inputs['Distance'].default_value=.024;nt.links.new(n.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],b.inputs['Normal'])
 return m
clay=mat('Terracotta pottery',(.47,.18,.083),noise=1);rim=mat('Pot rim dark',(.27,.092,.037),noise=1)
milk=mat('Buttermilk',(.93,.87,.67),.45);ochre=mat('Weathered lime plaster',(.67,.46,.26),noise=1)
stone=mat('Red sandstone threshold',(.39,.17,.085),noise=1);wallbase=mat('Lime wash base',(.83,.68,.47),noise=1)
earth=mat('Packed courtyard earth',(.36,.23,.115),noise=1);wood=mat('Aged timber',(.22,.10,.045),noise=1);tile=mat('Baked roof tile',(.41,.14,.07),noise=1)
dark=mat('Interior shadow',(.064,.037,.026));brass=mat('Burnished brass',(.64,.38,.09),.38,0,.48)
leaf=mat('Tulsi leaves',(.12,.28,.07),noise=1);warm=mat('Warm flame',(.9,.36,.04))
def assign(o,m):o.data.materials.append(m);return o
def box(name,loc,dim,m,bev=.015):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);assign(o,m)
 if bev:
  mod=o.modifiers.new('Worn corners','BEVEL');mod.width=bev;mod.segments=2;mod=o.modifiers.new('Weighted face normals','WEIGHTED_NORMAL')
 return o
def cyl(name,loc,r,dep,m,n=32):
 bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=dep,location=loc);o=bpy.context.object;o.name=name;assign(o,m);return o
def sphere(name,loc,scale,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,location=loc);o=bpy.context.object;o.name=name;o.scale=scale;assign(o,m);[setattr(p,'use_smooth',True) for p in o.data.polygons];return o
def lathe(name,profile,m,N=40):
 verts=[(r*cos(2*pi*i/N),r*sin(2*pi*i/N),z)for z,r in profile for i in range(N)];faces=[]
 for j in range(len(profile)-1):
  for i in range(N):faces.append((j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i))
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update();o=bpy.data.objects.new(name,mesh);scene.collection.objects.link(o);assign(o,m)
 for p in mesh.polygons:p.use_smooth=True
 return o
def pipe(name,pts,r,m):
 cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3
 sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
 for v,p in zip(sp.points,pts):v.co=(*p,1)
 ob=bpy.data.objects.new(name,cu);scene.collection.objects.link(ob);assign(ob,m);return ob
def world(p):return (p[0]*.003,-p[2]*.003,p[1]*.003)
def claypot(name,loc,r=.15,h=.25):
 p=lathe(name,[(0,0),(.01,r*.56),(.12*h,r*.83),(.46*h,r),(h*.76,r*.89),(h*.88,r*.63),(h,r*.68),(h,r*.58),(h*.85,r*.54),(h*.7,r*.2)],clay);p.location=loc;return p
def frame_portrait(x,y,z):
 box('Father portrait dark teak frame',(x,y,z),(.46,.035,.56),wood)
 box('Ochre painted portrait field',(x,y-.022,z),(.398,.012,.50),mat('Canvas ochre',(.48,.32,.15),noise=1))
 # The artwork is an original hand-authored static prop, not a character cutout.
 painting=bpy.data.materials.new('Heirloom father portrait artwork');painting.use_nodes=True
 n=painting.node_tree;n.nodes.clear()
 tex=n.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(pathlib.Path(__file__).parent/'assets/father_portrait.png'))
 em=n.nodes.new('ShaderNodeEmission');n.links.new(tex.outputs['Color'],em.inputs[0]);out=n.nodes.new('ShaderNodeOutputMaterial');n.links.new(em.outputs[0],out.inputs[0])
 bpy.ops.mesh.primitive_plane_add(size=2,location=(x,y-.032,z),rotation=(math.pi/2,0,0))
 panel=bpy.context.object;panel.name='Original illustrated father portrait';panel.scale=(.193,.244,1);assign(panel,painting)
def lamp(loc):
 p=lathe('Diya',[(0,0),(.01,.045),(.024,.053),(.043,.035),(.044,.026),(.019,.019)],brass);p.location=loc
 sphere('Lamp flame',(loc[0],loc[1],loc[2]+.063),(.008,.008,.03),warm)
def plant(loc):
 claypot('Tulsi pot',loc,.13,.19)
 for j in range(10):
  a=j*2.4;h=.18+random.random()*.25;end=(loc[0]+.13*cos(a),loc[1]+.13*sin(a),loc[2]+.18+h)
  pipe('Tulsi stems',[(loc[0],loc[1],loc[2]+.15),end],.0035,wood)
  for u in [.4,.64,.85]:
   x=loc[0]+.13*cos(a)*u;y=loc[1]+.13*sin(a)*u;z=loc[2]+.18+h*u
   o=sphere('Tulsi leaf',(x,y,z),(.03,.013,.006),leaf);o.rotation_euler[2]=a+.5
def home():
 # Courtyard threshold is a functional place. Seat rises 0.44 m;
 # Krishna's supporting feet remain on the lower courtyard.
 box('Courtyard soil',(0,0,-.095),(10,9,.19),earth,.015)
 box('Rear house lime wall',(0,1.08,1.42),(5.9,.26,2.84),ochre)
 box('Limewash plinth',(0,.929,.23),(5.92,.08,.45),stone)
 box('Raised veranda stage',(0,.62,.215),(3.26,1.20,.43),stone)
 box('Seat platform',(-.25,.22,.22),(1.50,.59,.44),stone)
 box('Seat front rim',(-.25,-.071,.417),(1.50,.06,.052),stone,.006)
 box('Below veranda lower step',(1.0,.11,.10),(.90,.36,.20),stone)
 # Doorway, inset panel and frame
 box('Dark doorway',(-.97,.927,1.24),(.79,.041,1.97),dark)
 for x in [-1.39,-.55]:box('Carved door jamb',(x,.872,1.24),(.12,.15,2.05),wood)
 box('Door lintel',(-.97,.86,2.28),(1.0,.14,.16),wood)
 for x in [-1.45,1.51]:
  box('Timber post',(x,.27,1.45),(.11,.11,2.26),wood)
  box('Post carved footing',(x,.27,.51),(.22,.24,.19),stone)
  box('Beam bracket',(x,.27,2.52),(.28,.30,.13),wood)
 box('House roof beam',(0,.25,2.64),(3.50,.23,.23),wood)
 for j in range(22):
  x=(j-10.5)*.168
  o=box('Individual terracotta eave',(x,.09,2.78),(.158,1.4,.11),tile,.023);o.rotation_euler.x=.18
 for x in [-1.90,.65,1.85]:
  box('Recess shutter',(x,.93,1.65),(.54,.045,.63),dark)
  for i in range(5):box('Wooden window lattice',(x+(i-2)*.103,.88,1.65),(.024,.075,.58),wood,.003)
 plant((-1.35,-.52,0));claypot('Water storage pot',(1.24,-.03,.43),.20,.39)
 # Low buttermilk table positioned by the cup contact trajectory.
 box('Buttermilk work stool',(.173,-.43,.61),(.43,.35,.085),wood)
 for x in [.018,.328]:
  for y in [-.55,-.31]:box('Stool leg',(x,y,.29),(.045,.045,.57),wood,.006)
def interior(sceneid):
 box('Packed interior floor',(0,0,-.08),(8,7,.16),earth)
 box('Plastered interior rear wall',(0,.58,1.43),(4.7,.20,2.86),ochre)
 box('Room side wall',(1.92,0,1.43),(.20,3.5,2.86),ochre)
 box('Wall base',(0,.46,.16),(4.65,.06,.32),stone)
 box('Window recess',(-1.04,.469,1.93),(.74,.038,.82),dark)
 for j in range(6):box('Window lattice',(-1.34+j*.12,.425,1.93),(.024,.046,.79),wood,.003)
 box('Side shelf',(0,.25,.92),(1.75,.47,.085),wood)
 frame_portrait(-.315,.357,1.41)
 lamp((-.58,.00,.97))
 claypot('Stored earthen vessel',(1.18,.05,0),.19,.4)
 if sceneid==3:
  box('Old clay stove hearth',(.449,-.425,.36),(.68,.58,.67),stone,.045)
  box('Hearth mouth',(.449,-.727,.22),(.28,.055,.23),dark)
  p=lathe('Cooking vessel',[(0,.15),(.02,.194),(.14,.23),(.23,.205),(.25,.174),(.27,.178),(.27,.154),(.25,.147),(.12,.04)],clay)
  p.location=(.449,-.429,.69)
  cap=lathe('Lid',[(0,.18),(.02,.18),(.045,.15),(.063,.034),(.09,.035),(.095,.02)],rim)
  cap.location=(.449,-.429,.958)
  for f,prop in enumerate(props,1):
   cap.rotation_euler.x=.025*prop['pot']*sin(f*.7);cap.keyframe_insert('rotation_euler',frame=f)
  smat=mat('Steam',(.72,.70,.63));smat.diffuse_color=(.72,.70,.63,.5)
  # Thin steam geometry, animated separately from the pot.
  for j in range(2):
   b=pipe('Steam wisp',[(.45+j*.06+.025*sin(i*.55+j),-.429+.018*cos(i*.4),1.04+i*.025)for i in range(16)],.0035,smat)
   for f in [1,len(props)//2+1,len(props)]:b.location.x=.02*sin(f*.11+j);b.keyframe_insert('location',frame=f)
sceneid=props[0]['scene'];home() if sceneid==1 else interior(sceneid)
def soft_shadow(name,x,y,z,rx,ry):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree;n.nodes.clear()
    tex=n.nodes.new('ShaderNodeTexCoord');scale=n.nodes.new('ShaderNodeVectorMath');scale.operation='SUBTRACT';scale.inputs[1].default_value=(.5,.5,0)
    n.links.new(tex.outputs['UV'],scale.inputs[0]);dist=n.nodes.new('ShaderNodeVectorMath');dist.operation='LENGTH';n.links.new(scale.outputs[0],dist.inputs[0])
    ramp=n.nodes.new('ShaderNodeMapRange');ramp.inputs['From Min'].default_value=.1;ramp.inputs['From Max'].default_value=.5;ramp.inputs['To Min'].default_value=.48;ramp.inputs['To Max'].default_value=0;n.links.new(dist.outputs['Value'],ramp.inputs[0])
    tr=n.nodes.new('ShaderNodeBsdfTransparent');em=n.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(.058,.033,.018,1)
    mix=n.nodes.new('ShaderNodeMixShader');n.links.new(ramp.outputs[0],mix.inputs[0]);n.links.new(tr.outputs[0],mix.inputs[1]);n.links.new(em.outputs[0],mix.inputs[2]);o=n.nodes.new('ShaderNodeOutputMaterial');n.links.new(mix.outputs[0],o.inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=2,location=(x,y,z));o=bpy.context.object;o.name=name;o.scale=(rx,ry,1);assign(o,m);return o
jointdata=__import__('numpy').fromfile(P/'joints.f32',dtype='<f4').reshape(meta['count'],len(meta['bones']),3)
for j,n in enumerate(meta['bones']):
 if not n.endswith('Foot'):continue
 ob=soft_shadow('Foot contact '+n,0,0,.002,.10,.16)
 for f in range(1,len(props)+1):
  x,y,z=jointdata[f-1,j];ob.location=(x,y-.025,.003);ob.hide_render=z>.14;ob.keyframe_insert('location',frame=f);ob.keyframe_insert('hide_render',frame=f)
if sceneid==1:soft_shadow('Seat contact',-.23,.016,.443,.24,.16)

cup=lathe('Buttermilk cup',[(0,.028),(.009,.031),(.018,.037),(.069,.049),(.092,.052),(.096,.051),(.096,.046),(.088,.045),(.018,.027),(.009,0)],clay)
liquid=cyl('Buttermilk inside cup',(0,0,.073),.045,.003,milk,48);liquid.parent=cup
pitcher=lathe('Pouring pitcher',[(0,.053),(.015,.061),(.069,.082),(.122,.077),(.153,.044),(.19,.051),(.192,.045),(.15,.039),(.08,.028)],clay)
handle=pipe('Pitcher handle',[(.06,0,.055),(.105,0,.066),(.12,0,.108),(.105,0,.148),(.052,0,.158)],.014,clay);handle.parent=pitcher
spout=pipe('Pitcher lip',[(-.036,0,.154),(-.066,0,.169),(-.092,0,.181)],.018,clay);spout.parent=pitcher
stream=cyl('Pouring buttermilk stream',(0,0,0),.007,1,milk,16)
for f,p in enumerate(props,1):
 cup.location=Vector(world(p['cup']))-Vector((0,0,.048));cup.keyframe_insert('location',frame=f);cup.rotation_euler.x=math.radians(p.get('cupTilt',0));cup.keyframe_insert('rotation_euler',frame=f)
 pitcher.location=Vector(world(p['pitcher']))-Vector((0,0,.137));pitcher.rotation_euler.y=math.radians(p['pitch']);pitcher.keyframe_insert('location',frame=f);pitcher.keyframe_insert('rotation_euler',frame=f)
 pitcher.hide_render=sceneid!=1;pitcher.keyframe_insert('hide_render',frame=f)
 # Keep a continuous pour tethered to the upper lip and cup interior.
 start=Vector((-.092,0,.181));start.rotate(pitcher.rotation_euler);start+=pitcher.location
 end=Vector(world(p['cup']))+Vector((0,0,.024));delta=end-start
 stream.location=(start+end)/2;stream.rotation_euler=delta.to_track_quat('Z','Y').to_euler();stream.scale=(1,1,delta.length)
 stream.hide_render=p['pour']<.09 or sceneid!=1
 for attr in ('location','rotation_euler','scale','hide_render'):stream.keyframe_insert(attr,frame=f)
# Relight actual actor palette. Preserve fine eyes, mouth and full geometry.
hero=next(o for o in scene.objects if o.name.endswith('animated geometry'))
if os.environ.get('ARKIES_LAKSHMI_BLEND'):
    sys.path.insert(0,str(pathlib.Path(__file__).parent))
    from independent_lakshmi import replace_lakshmi
    replace_lakshmi(hero,meta,props,P,os.environ['ARKIES_LAKSHMI_BLEND'])
# The father's portrait is a prop insert: foreground actors must not
# stand inside the eye-to-prop line. Keep the physical set and artwork.
if meta['cut']==32:
    for ob in bpy.data.objects:
        if ob.name.startswith('Steam wisp'):ob.hide_render=True
if meta['cut']==13:
    hero.hide_render=True
    for co in bpy.data.collections:
        if co.name.startswith('Independent Lakshmi'):co.hide_render=True
if meta['cut']==35:
    glowmat=bpy.data.materials.new('Warm seal pulse');glowmat.use_nodes=True
    n=glowmat.node_tree;n.nodes.clear()
    e=n.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(1,.46,.075,1);e.inputs[1].default_value=2.5
    output=n.nodes.new('ShaderNodeOutputMaterial');n.links.new(e.outputs[0],output.inputs[0])
    orb=sphere('Tiny hidden golden pulse',(0,0,0),(.012,.012,.012),glowmat)
    camera_frames=json.loads((P/'camera.json').read_text())
    for f,p in enumerate(props,1):
        loc=Vector(world(p['knot']));cam=Vector(camera_frames[f-1][1:4]);q=camera_frames[f-1][4:8];Q=Quaternion((q[3],q[0],q[1],q[2]))
        orb.location=loc+(cam-loc).normalized()*.023+Q@Vector((.018,.021,0))
        sec=(meta['frame48'][0]+round((f-1)*48/meta['fps']))/48
        amp=.02+.95*math.exp(-((sec-148.65)/.48)**2)
        orb.scale=(.0045*amp,)*3
        orb.keyframe_insert('location',frame=f);orb.keyframe_insert('scale',frame=f)
    scene.use_nodes=True;cn=scene.node_tree;cn.nodes.clear()
    layers=cn.nodes.new('CompositorNodeRLayers');glare=cn.nodes.new('CompositorNodeGlare');glare.glare_type='FOG_GLOW';glare.quality='MEDIUM';glare.threshold=1.5
    out=cn.nodes.new('CompositorNodeComposite');cn.links.new(layers.outputs['Image'],glare.inputs['Image']);cn.links.new(glare.outputs['Image'],out.inputs['Image'])
m=hero.data.materials[0];nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
paint=next(n for n in nt.nodes if n.bl_idname=='ShaderNodeVertexColor')
geo=nt.nodes.new('ShaderNodeNewGeometry');dot=nt.nodes.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';dot.inputs[1].default_value=(-.43,-.68,.58)
nt.links.new(geo.outputs['Normal'],dot.inputs[0])
ramp=nt.nodes.new('ShaderNodeMapRange');ramp.inputs['From Min'].default_value=-.8;ramp.inputs['From Max'].default_value=.8;ramp.inputs['To Min'].default_value=.51;ramp.inputs['To Max'].default_value=1.12;ramp.clamp=True;nt.links.new(dot.outputs['Value'],ramp.inputs[0])
mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;nt.links.new(paint.outputs['Color'],mix.inputs[1]);nt.links.new(ramp.outputs[0],mix.inputs[2])
em=nt.nodes.new('ShaderNodeEmission');nt.links.new(mix.outputs[0],em.inputs[0]);nt.links.new(em.outputs[0],nt.nodes.get('Material Output').inputs[0])
# Use flat illustrative shading for static architecture too, preserving
# continuous textured albedo, and actual geometry from all camera angles.
for ma in bpy.data.materials:
 if ma==m or not ma.use_nodes:continue
 n=ma.node_tree;bs=n.nodes.get('Principled BSDF')
 if not bs:continue
 g=n.nodes.new('ShaderNodeNewGeometry');d=n.nodes.new('ShaderNodeVectorMath');d.operation='DOT_PRODUCT';d.inputs[1].default_value=(-.38,-.68,.62);n.links.new(g.outputs['Normal'],d.inputs[0])
 rr=n.nodes.new('ShaderNodeMapRange');rr.inputs['From Min'].default_value=-1;rr.inputs['From Max'].default_value=1;rr.inputs['To Min'].default_value=.43;rr.inputs['To Max'].default_value=.88;n.links.new(d.outputs['Value'],rr.inputs[0])
 mult=n.nodes.new('ShaderNodeMixRGB');mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1
 src=bs.inputs['Base Color']
 if src.is_linked:n.links.new(src.links[0].from_socket,mult.inputs[1])
 else:mult.inputs[1].default_value=src.default_value
 n.links.new(rr.outputs[0],mult.inputs[2]);ee=n.nodes.new('ShaderNodeEmission');n.links.new(mult.outputs[0],ee.inputs[0]);n.links.new(ee.outputs[0],n.nodes.get('Material Output').inputs[0])
# Warm directional light and stable ambient fill. No fake cutout shadows.
for o in list(scene.objects):
 if o.type=='LIGHT':bpy.data.objects.remove(o,do_unlink=True)
for loc,watts,color,size in [((-3,-4,5),1150,(1,.86,.65),3.0),((2,-2,3.2),450,(.75,.86,1),2.8),((-.7,1,3.8),350,(1,.62,.3),1.8)]:
 d=bpy.data.lights.new('Scene soft light','AREA');d.energy=watts;d.color=color;d.size=size
 o=bpy.data.objects.new('Scene soft light',d);scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
scene.world.use_nodes=True;scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.45,.43,.37,1);scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.55
scene.render.engine='CYCLES';scene.cycles.samples=2;scene.cycles.use_denoising=False;scene.cycles.max_bounces=1
scene.render.resolution_x=480;scene.render.resolution_y=854;scene.render.resolution_percentage=100
scene.render.fps=meta['fps'];scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB';scene.view_settings.view_transform='Standard'
scene.render.filepath=str(O/'frame_');scene.frame_start=1;scene.frame_end=meta['count']
# Save a fully editable review scene separately.
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(O/'staged.blend'),compress=True)
if still:scene.render.filepath=str(O/'proof.png');bpy.ops.render.render(write_still=True)
else:bpy.ops.render.render(animation=True)
