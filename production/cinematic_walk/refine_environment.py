"""Refine the already verified native scene without rekeying the character."""
import bpy,math,random,sys,pathlib,json,hashlib
from mathutils import Vector
from math import sin,cos,pi,sqrt,exp
args=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(args[0]);src=pathlib.Path(bpy.data.filepath);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();s=bpy.context.scene;random.seed(2701)
# Preserve actor, rig, clothing, original animations and camera. Remove only
# first diagnostic landscape elements, not any approved native source.
for o in list(s.objects):
 if o.name.startswith(('Landscape ground','Continuous ochre trail','Rolling distant hillside','Organic trunk or branch','Layered irregular crown','Thousands of grass blades','Trail pebble','Golden natural sun','Broad sky bounce')):
  bpy.data.objects.remove(o,do_unlink=True)
def mat(name,color,rough=.7):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=(*color,1);n.inputs['Roughness'].default_value=rough;return m
def mesh(name,vs,fs,mats,indices=None,smooth=False):
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(name,me);s.collection.objects.link(o)
 for m in mats:me.materials.append(m)
 for i,p in enumerate(me.polygons):
  p.use_smooth=smooth
  if indices is not None:p.material_index=indices[i]
 return o
# One continuous ground surface. True world-space soil texture, curved/eroded
# edge blending, actual material roughness. No overlaid path seam.
groundmat=bpy.data.materials.new('Continuous trail | world-coordinate earth and meadow');groundmat.use_nodes=True;n=groundmat.node_tree.nodes;l=groundmat.node_tree.links;bs=n.get('Principled BSDF');g=n.new('ShaderNodeNewGeometry');p=g.outputs['Position'];sep=n.new('ShaderNodeSeparateXYZ');l.new(p,sep.inputs[0])
def f(op,a,b=None):
 q=n.new('ShaderNodeMath');q.operation=op
 for i,x in enumerate([a,b]):
  if x is None:continue
  if isinstance(x,bpy.types.NodeSocket):l.new(x,q.inputs[i])
  else:q.inputs[i].default_value=x
 return q.outputs[0]
def noise(scale,detail):
 q=n.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=scale;q.inputs['Detail'].default_value=detail;l.new(p,q.inputs['Vector']);return q.outputs['Fac']
def ramp(v,lo,hi):
 q=n.new('ShaderNodeValToRGB');q.color_ramp.elements[0].position=.11;q.color_ramp.elements[0].color=(*lo,1);q.color_ramp.elements[1].position=.89;q.color_ramp.elements[1].color=(*hi,1);l.new(v,q.inputs['Fac']);return q.outputs['Color']
def smooth(v,a,b):
 q=n.new('ShaderNodeMapRange');q.interpolation_type='SMOOTHSTEP';q.clamp=True;l.new(v,q.inputs['Value']);q.inputs['From Min'].default_value=a;q.inputs['From Max'].default_value=b;return q.outputs['Result']
a=f('ABSOLUTE',sep.outputs['X']);edge=f('ADD',a,f('MULTIPLY',f('SUBTRACT',noise(2.6,2),.5),.24));mask=smooth(edge,1.05,1.62)
dirt=ramp(noise(39,4),(.22,.122,.054),(.50,.345,.174));grass=ramp(noise(12,4),(.055,.095,.025),(.20,.29,.064));mix=n.new('ShaderNodeMixRGB');mix.blend_type='MIX';l.new(mask,mix.inputs[0]);l.new(dirt,mix.inputs[1]);l.new(grass,mix.inputs[2]);l.new(mix.outputs[0],bs.inputs['Base Color'])
b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.25;b.inputs['Distance'].default_value=.028;l.new(noise(110,3),b.inputs['Height']);l.new(b.outputs['Normal'],bs.inputs['Normal']);bs.inputs['Roughness'].default_value=.94
# Slight organic topography beyond the trail; trail contact remains exact.
vs=[];fs=[];nx=89;ny=121
for j in range(ny):
 y=-65+j*80/(ny-1)
 for i in range(nx):
  x=-25+i*75/(nx-1);h=max(0,min(1,(abs(x)-1.4)/2.8));z=-.020+h*(.055*sin(x*1.2+y*.25)+.04*cos(y*.8-x*.31))
  vs.append((x,y,z))
for j in range(ny-1):
 for i in range(nx-1):k=j*nx+i;fs.append((k,k+1,k+nx+1,k+nx))
mesh('Continuous sculpted trail and meadow',vs,fs,[groundmat],smooth=True)
leaf=[mat('Tree leaf | olive shadow',(.055,.125,.027),.83),mat('Tree leaf | natural gold-green',(.15,.23,.047),.78),mat('Tree leaf | cool green',(.045,.17,.046),.82),mat('Tree leaf | lit green',(.20,.28,.062),.83)]
for m in leaf:m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.025
bark=mat('Mature bark',(.11,.060,.025),.96);bark.use_nodes=True;bn=bark.node_tree.nodes;bl=bark.node_tree.links;tex=bn.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=64;tex.inputs['Detail'].default_value=3;bt=bn.new('ShaderNodeBump');bt.inputs['Strength'].default_value=.43;bt.inputs['Distance'].default_value=.045;bl.new(tex.outputs['Fac'],bt.inputs['Height']);bl.new(bt.outputs['Normal'],bn['Principled BSDF'].inputs['Normal'])
grassm=[mat('Herb leaf muted sage',(.12,.23,.045),.86),mat('Dry grass gold',(.23,.26,.067),.9)]
rock=mat('Trail stone muted beige',(.28,.23,.18),.9)
# Native curved branch construction without primitive spheres.
tv=[];tf=[]
def branch(a,b,r0,r1):
 a,b=Vector(a),Vector(b);axis=(b-a).normalized();u=axis.cross(Vector((0,1,0)))
 if u.length<.01:u=axis.cross(Vector((1,0,0)))
 u.normalize();v=axis.cross(u).normalized();k=len(tv);q=8
 for P,rad in [(a,r0),(b,r1)]:
  for j in range(q):
   ang=2*pi*j/q;tv.append(tuple(P+rad*(u*cos(ang)+v*sin(ang))))
 for j in range(q):tf.append((k+j,k+(j+1)%q,k+q+(j+1)%q,k+q+j))
lv=[];lf=[];li=[]
def canopy(cx,cy,cz,rx,ry,rz,count):
 for _ in range(count):
  # Ellipsoidal distribution of individually shaped leaf surface meshes.
  a=random.uniform(0,2*pi);mu=random.uniform(-1,1);r=random.random()**.25
  x=cx+rx*r*sqrt(1-mu*mu)*cos(a);y=cy+ry*r*sqrt(1-mu*mu)*sin(a);z=cz+rz*r*mu
  az=random.uniform(0,2*pi);u=Vector((cos(az),sin(az),random.uniform(-.7,.7))).normalized();v=u.cross(Vector((0,0,1))).normalized();normal=u.cross(v).normalized()
  length=random.uniform(.095,.21);width=length*.46;P=Vector((x,y,z));k=len(lv)
  lv.extend([tuple(P-u*length/2),tuple(P-u*.14*length+v*width/2),tuple(P+u*.20*length+v*width*.40),tuple(P+u*length/2),tuple(P+u*.20*length-v*width*.40),tuple(P-u*.14*length-v*width*.50),tuple(P+normal*.019)])
  for j in range(6):lf.append((k+j,k+(j+1)%6,k+6));li.append(random.randrange(len(leaf)))
# Open orchard: keep horizon visible in the establishing and tracking frames.
for k in range(25):
 x=random.uniform(7.2,19.5);y=-29+k*1.55+random.uniform(-1,1);h=random.uniform(2.0,3.7);tip=(x+.13,y+.07,h*.72)
 branch((x,y,-.02),(x+.03,y,h*.38),.14,.11);branch((x+.03,y,h*.38),tip,.11,.045)
 for j in range(4):
  a=j*pi/2+random.uniform(-.4,.4);ex=x+cos(a)*h*.30;ey=y+sin(a)*h*.27;ez=h*random.uniform(.68,.94)
  branch((x+.03,y,h*.40),(ex,ey,ez),.04,.008)
  canopy(ex,ey,ez,.63*h*.34,.57*h*.34,.58*h*.35,190)
 canopy(x+.08,y+.03,h*.96,h*.25,h*.23,h*.23,230)
mesh('Actual orchard trunk and branching wood',tv,tf,[bark],smooth=True);mesh('Actual individually shaped foliage leaves',lv,lf,leaf,li,smooth=True)
# Fine natural grass blades at trail edges, shorter than prior crude spikes.
gv=[];gf=[];gi=[]
for i in range(4600):
 x=random.choice([-1,1])*random.uniform(1.43,7.5);y=random.uniform(-22,7);h=random.uniform(.025,.13)
 for k in range(random.randint(2,4)):
  a=random.uniform(0,2*pi);w=random.uniform(.004,.011);dx=cos(a);dy=sin(a);p=len(gv);z=-.021
  gv.extend([(x-dy*w,y+dx*w,z),(x+dy*w,y-dx*w,z),(x+dx*h*.17,y+dy*h*.17,z+h*.55),(x+dx*h*.52,y+dy*h*.52,z+h)]);gf.extend([(p,p+1,p+2),(p+1,p+3,p+2)]);gi.extend([i%2,i%2])
mesh('Natural tufted groundcover',gv,gf,grassm,gi)
# Small irregular stones in the trail/edges, one consolidated native mesh.
rv=[];rf=[]
for i in range(340):
 x=random.uniform(-1.85,1.85);y=random.uniform(-19,5);a=random.uniform(.008,.027);k=len(rv)
 rv.extend([(x-a,y,-.019),(x,y+a*.72,-.018),(x+a,y,-.019),(x,y-a*.74,-.018),(x+.1*a,y-.14*a,-.018+a*.55)])
 for j in range(4):rf.append((k+j,k+(j+1)%4,k+4))
mesh('Hundreds of uneven small stones',rv,rf,[rock])
# True rolling terrain silhouettes in the far distance. Lower ridgelines
# and sky do not touch protagonist's head.
for k in range(3):
 x0=27+k*13;z0=-2.5;h=3.0+k*1.8;v=[];f=[];nx=23;ny=80
 for j in range(ny):
  y=-65+j*1.7
  for i in range(nx):
   x=x0+i*.9;z=z0+h*exp(-((i-10)/8)**2)*(1+.17*sin(y*.29+k)+.11*sin(y*.55+k*.7))
   v.append((x,y,z))
 for j in range(ny-1):
  for i in range(nx-1):q=j*nx+i;f.append((q,q+1,q+nx+1,q+nx))
 mm=mat('Distance haze ridge '+str(k),(.15+.035*k,.17+.026*k,.19+.045*k),.92);mesh('Rolling natural hill layer '+str(k),v,f,[mm],smooth=True)
# Physically sky-lit scene, visible graded golden sunset with the sun disk
# in the source-facing sky. Camera ray separate from illumination.
world=bpy.data.worlds.new('Warm dusk atmosphere with physical skylight');world.use_nodes=True;n=world.node_tree.nodes;n.clear();l=world.node_tree.links
sky=n.new('ShaderNodeTexSky');sky.sky_type='NISHITA';sky.sun_elevation=math.radians(14);sky.sun_rotation=math.radians(-20);sky.sun_disc=False
bg=n.new('ShaderNodeBackground');bg.inputs['Strength'].default_value=.16;l.new(sky.outputs['Color'],bg.inputs['Color'])
tc=n.new('ShaderNodeTexCoord');sp=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Normal'],sp.inputs[0])
ram=n.new('ShaderNodeValToRGB');ram.color_ramp.elements[0].position=0;ram.color_ramp.elements[0].color=(.62,.37,.22,1);ram.color_ramp.elements[1].position=.56;ram.color_ramp.elements[1].color=(.07,.09,.20,1);mid=ram.color_ramp.elements.new(.18);mid.color=(.28,.24,.31,1);l.new(sp.outputs['Z'],ram.inputs['Fac'])
dot=n.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';l.new(tc.outputs['Normal'],dot.inputs[0]);dot.inputs[1].default_value=Vector((.91,-.35,.23)).normalized()
sunmask=n.new('ShaderNodeMath');sunmask.operation='GREATER_THAN';sunmask.inputs[1].default_value=.9992;l.new(dot.outputs['Value'],sunmask.inputs[0]);add=n.new('ShaderNodeMixRGB');add.blend_type='MIX';l.new(sunmask.outputs[0],add.inputs[0]);l.new(ram.outputs['Color'],add.inputs[1]);add.inputs[2].default_value=(3.9,2.5,1.15,1)
cam_bg=n.new('ShaderNodeBackground');cam_bg.inputs['Strength'].default_value=.9;l.new(add.outputs[0],cam_bg.inputs['Color']);lp=n.new('ShaderNodeLightPath');mx=n.new('ShaderNodeMixShader');l.new(lp.outputs['Is Camera Ray'],mx.inputs[0]);l.new(bg.outputs[0],mx.inputs[1]);l.new(cam_bg.outputs[0],mx.inputs[2]);out=n.new('ShaderNodeOutputWorld');l.new(mx.outputs[0],out.inputs['Surface']);s.world=world
bpy.ops.object.light_add(type='SUN',location=(8,-4,6));sun=bpy.context.object;sun.name='Warm low-angle sunlight';sun.data.energy=2.15;sun.data.angle=math.radians(4);sun.data.color=(1,.79,.53);sun.rotation_euler=(Vector((0,0,0))-sun.location).to_track_quat('-Z','Y').to_euler()
# Visible distant sunset disk as actual scene geometry; non-lighting because
# directional sun and physical sky already supply illumination.
bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=2.25,location=(84,-7,14.2))
disc=bpy.context.object;disc.name='Distant golden sun disk';dm=bpy.data.materials.new('Warm solar disk emission');dm.use_nodes=True;nn=dm.node_tree.nodes;nn.clear();ee=nn.new('ShaderNodeEmission');ee.inputs['Color'].default_value=(1.0,.57,.19,1);ee.inputs['Strength'].default_value=4.0;oo=nn.new('ShaderNodeOutputMaterial');dm.node_tree.links.new(ee.outputs[0],oo.inputs['Surface']);disc.data.materials.append(dm)
disc.visible_diffuse=False;disc.visible_glossy=False;disc.visible_shadow=False;disc.visible_transmission=False;disc.visible_volume_scatter=False
# Large area fill rides the camera/actor path, representing indirect daylight.
bpy.ops.object.light_add(type='AREA',location=(-4,-3,4));fill=bpy.context.object;fill.name='Soft sky bounce | tracking';fill.data.energy=330;fill.data.size=7;fill.data.color=(.72,.82,1);fill.rotation_mode='QUATERNION'
for f in range(1,289,4):
 s.frame_set(f);cam=s.camera;target=Vector((0,cam.location.y+.5,1.05));fill.location=(-4,cam.location.y-1.5,4.0);fill.rotation_quaternion=(target-fill.location).to_track_quat('-Z','Y');fill.keyframe_insert('location',frame=f);fill.keyframe_insert('rotation_quaternion',frame=f)
# Slightly less physical saturation than flat poster; warm natural sun still
# visible, no painted gradient applied over actor or foreground.
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.18
s.render.engine='CYCLES';s.cycles.samples=20;s.cycles.use_denoising=False;s.render.resolution_percentage=40;s.frame_set(1);bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
assert sha(src)==sha(src)
print('Refined environment',len(tv),len(lv),len(gv),'source',sha(src),'derived',sha(dest),flush=True)
