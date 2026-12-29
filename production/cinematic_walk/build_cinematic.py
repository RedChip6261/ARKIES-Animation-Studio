"""12-second original 3-D remake from a supplied flat motion reference.
Independent native CC0-body rig from ARKIES supporting cast; no approved lead edits.
The limited reference specifies side silhouette, palette, motion timing; unknown
face details are newly authored, not recovered identity.
"""
import bpy,math,random,json,sys,pathlib,hashlib
from mathutils import Vector,Matrix,Euler
from math import sin,cos,pi,sqrt,exp
args=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(args[0]);src=pathlib.Path(bpy.data.filepath);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();input_sha=sha(src)
random.seed(2219);scene=bpy.context.scene
arm=next(o for o in scene.objects if o.type=='ARMATURE');arm.name='Walk reference actor | articulated 49-bone rig';scene.frame_set(1)
if arm.animation_data:arm.animation_data_clear()
R={b.name:b.matrix.copy()for b in arm.pose.bones};basis={b.name:b.matrix_basis.copy()for b in arm.pose.bones}
def mat(name,color,rough=.5,metal=0,noise=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;ns=m.node_tree.nodes;bs=ns.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
 if noise:
  t=ns.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=300 if 'fabric' in name.lower() else 48;t.inputs['Detail'].default_value=2.;b=ns.new('ShaderNodeBump');b.inputs['Strength'].default_value=noise;b.inputs['Distance'].default_value=.015;m.node_tree.links.new(t.outputs['Fac'],b.inputs['Height']);m.node_tree.links.new(b.outputs['Normal'],bs.inputs['Normal'])
 return m
def pigment(name,attr,rough,sub=.0,hair=False):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;bs=n.get('Principled BSDF');v=n.new('ShaderNodeVertexColor');v.layer_name=attr;m.node_tree.links.new(v.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=rough;bs.inputs['Subsurface Weight'].default_value=sub
 if sub:bs.inputs['Subsurface Radius'].default_value=(.50,.24,.13);bs.inputs['Subsurface Scale'].default_value=.06
 if hair and bs.inputs.get('Anisotropic'):bs.inputs['Anisotropic'].default_value=.3
 return m
red=mat('Coral-red woven jersey fabric',(.65,.073,.032),.77,0,.17);redtrim=mat('Dark coral stitched collar and cuff',(.47,.038,.018),.79,0,.1)
navy=mat('Deep midnight navy cotton twill fabric',(.025,.046,.092),.76,0,.19)
white=mat('Off-white canvas sneakers',(.78,.78,.72),.67,0,.13);sole=mat('Warm white rubber sole',(.83,.80,.72),.8,0,.10)
laces=mat('Cotton white laces',(.90,.88,.78),.85,0,.1);seam=mat('Navy seam',(.015,.027,.055),.85)
def setmat(o,m):o.data.materials.clear();o.data.materials.append(m);[setattr(p,'material_index',0)for p in o.data.polygons]
pig={}
body=None;shirt=None;pants=None
for o in list(scene.objects):
 if o.type!='MESH':continue
 n=o.name.lower()
 keep=any(k in n for k in ['integrated cc0','face •','source fitted','surface fitted brow','scalp','hair •','physically separated leg fabric','smoothly tailored collar and sleeves','actual-boundary woven collar'])
 if not keep or o.hide_render:o.hide_render=True;o.hide_viewport=True;continue
 if 'physically separated leg fabric' in n:pants=o;setmat(o,navy)
 elif 'smoothly tailored collar and sleeves' in n:shirt=o;setmat(o,red)
 elif 'actual-boundary woven collar' in n:setmat(o,redtrim)
 else:
  if 'integrated cc0' in n:body=o
  attr=next((k for k in ['ARKIES_tint','ARKIESTint','ARKIES_sRGB','Pigment']if o.data.color_attributes.get(k)),None)
  if attr:
   kind='hair' if any(k in n for k in ['hair','scalp','brow','lash']) else 'eye' if 'eye paint' in n else 'skin'
   key=(attr,kind)
   if key not in pig:pig[key]=pigment('Native '+kind+' pigment '+attr,attr,.38 if kind=='hair' else .45 if kind=='eye' else .57,.055 if kind=='skin'else 0,kind=='hair')
   setmat(o,pig[key])
  for p0 in o.data.polygons:p0.use_smooth=True
assert body and shirt and pants
# Preserve all original meshes/rig in the derived scene, hide old traditional
# armor/tunic and model the reference's modern footwear. Not an original lead.
def mesh_obj(name,vertices,faces,material):
 me=bpy.data.meshes.new(name);me.from_pydata(vertices,[],faces);me.update();ob=bpy.data.objects.new(name,me);scene.collection.objects.link(ob);ob.data.materials.append(material)
 for p in me.polygons:p.use_smooth=True
 return ob
def bind(ob,bone):
 g=ob.vertex_groups.new(name=bone);g.add(list(range(len(ob.data.vertices))),1.,'REPLACE');m=ob.modifiers.new('Actual native foot rig','ARMATURE');m.object=arm
def loft(name,stations,cx,material,bone,quality=24):
 vs=[];fs=[]
 for y,w,z0,z1 in stations:
  center=(z0+z1)/2;hh=(z1-z0)/2
  for j in range(quality):
   a=2*pi*j/quality;vs.append((cx+w*cos(a),y,center+hh*sin(a)))
 for i in range(len(stations)-1):
  for j in range(quality):fs.append((i*quality+j,i*quality+(j+1)%quality,(i+1)*quality+(j+1)%quality,(i+1)*quality+j))
 fs.extend([tuple(reversed(range(quality))),tuple((len(stations)-1)*quality+j for j in range(quality))]);ob=mesh_obj(name,vs,fs,material);bind(ob,bone)
 return ob,vs
shoes={};ground=-.020
for s in ['L','R']:
 cx=R[s+'Foot'].translation.x;bone=s+'Foot'
 # Closed smooth sneaker volume. Underlying foot remains inside the upper.
 stations=[(.075,.018,.018,.072),(.063,.044,.014,.105),(.032,.059,.010,.133),(-.025,.066,.009,.139),(-.085,.068,.009,.111),(-.155,.069,.008,.082),(-.211,.061,.008,.055),(-.247,.044,.009,.040),(-.258,.011,.011,.026)]
 upper,vs=loft(s+' shoe • canvas upper',stations,cx,white,bone,32)
 st=[(y,w*1.04,-.020,.019)for y,w,_,_ in stations];outsole,sv=loft(s+' shoe • rubber sole',st,cx,sole,bone,32)
 shoes[s]=[Vector(v)-R[bone].translation for v in sv+vs]
 # Narrow lace loops, each bound to actual foot bone.
 for i in range(5):
  yy=-.025-.018*i;z=.130-.008*i
  # smoothly swept cylinder via mesh loft, actual lace volume
  v=[];f=[]
  for k in range(13):
   u=k/12;x=cx-.032+.064*u;h=z+.007*sin(pi*u)
   for j in range(8):
    a=2*pi*j/8;v.append((x,yy+.0016*cos(a),h+.0016*sin(a)))
  for k in range(12):
   for j in range(8):f.append((k*8+j,k*8+(j+1)%8,(k+1)*8+(j+1)%8,(k+1)*8+j))
  ob=mesh_obj(s+f' lace {i+1}',v,f,laces);bind(ob,bone)
# User reference direction: character faces -Y and moves forward. Original
# 12-second action order. Continuous speed curve and explicit foot contacts.
FPS=24;N=288;scene.render.fps=FPS;scene.frame_start=1;scene.frame_end=N
def sm(u):u=max(0,min(1,u));return u*u*(3-2*u)
def speed(t):
 if t<1.08:return 0
 if t<1.75:return 1.03*sm((t-1.08)/.67)
 if t<4.62:return 1.03
 if t<5.55:return 1.03+1.20*sm((t-4.62)/.93)
 if t<8.98:return 2.23
 if t<10.83:return 2.23*(1-sm((t-8.98)/1.85))
 return 0
# Numerical distance path sampled densely for consistent source duration.
DT=1/240;NSTEP=12*240+1;dist=[0.]
for i in range(1,NSTEP):dist.append(dist[-1]+.5*(speed((i-1)*DT)+speed(i*DT))*DT)
def path(t):
 t=max(0,min(12,t));i=min(NSTEP-2,int(t/DT));return dist[i]+(dist[i+1]-dist[i])*(t/DT-i)
events=[1.48,2.08,2.68,3.29,3.89,4.45,4.91,5.29,5.65,6.02,6.38,6.74,7.11,7.48,7.84,8.21,8.58,8.97,9.42,9.94,10.45,10.93]
# Actual final pose is upright, both planted; no foot sliding or moving ground.
contacts={}
for s,offset in [('L',0),('R',1)]:
 ev=[events[k]for k in range(offset,len(events),2)];data=[]
 for j,t in enumerate(ev):
  nxt=ev[j+1] if j+1<len(ev)else 12.8
  cyc=nxt-t;ratio=.61-.18*sm((speed(t)-1)/1.23);stance=cyc*ratio if j<len(ev)-1 else 20
  # Place foot ahead by half the actual travel in the stance interval.
  y=-path(t+min(stance*.48,.40)) if j<len(ev)-1 else -path(11.0)
  data.append({'t':t,'release':t+stance,'y':y,'id':j,'speed':speed(t)})
 contacts[s]=data
# Standing feet are centered on a naturally narrow track. Contact anchor
# positions are stable until release; ball/heel roll uses a fixed sole point.
track={'L':.105,'R':-.105}
def foot_pose(s,t):
 a=contacts[s];initial={'t':-1.,'release':a[0]['t']-.38,'y':0,'id':-1,'speed':0}
 prev=initial
 for cur in a:
  if t<cur['t']:
   if t<=prev['release']:return prev['y'],0.,0.,True,prev['id']
   f=(t-prev['release'])/max(.01,cur['t']-prev['release']);u=sm(f);v=speed(t)
   y=prev['y']+(cur['y']-prev['y'])*u
   h=(.065+.125*sm((v-1)/1.23))*sin(pi*max(0,min(1,f)))**2
   pitch=(-.36*sin(pi*f)+.18*sin(2*pi*f))*sm((v+.2)/1.2)
   return y,h,pitch,False,prev['id']
  prev=cur
 # Stance pitch is zero to keep actual sole coordinates fixed in world.
 return prev['y'],0.,0.,True,prev['id']
def orient(mat,h,t):
 q=mat.to_quaternion();axis=q@Vector((0,1,0));tar=(t-h).normalized();m=(axis.rotation_difference(tar)@q).to_matrix().to_4x4();m.translation=h;return m
def ik(H,A,L1,L2,side):
 d=A-H;raw=d.length;axis=d.normalized();dist0=max(abs(L1-L2)+1e-5,min(L1+L2-1e-5,raw));A=H+axis*dist0
 pole=Vector((side*.025,-1,.025));pole-=axis*pole.dot(axis);pole.normalize()
 mid=(L1*L1-L2*L2+dist0*dist0)/(2*dist0);return A,H+axis*mid+pole*sqrt(max(0,L1*L1-mid*mid)),abs(raw-dist0)
for b in arm.pose.bones:b.rotation_mode='QUATERNION'
metrics=[];prev={};cached={}
# While authoring bone keys, disable deform evaluation temporarily; reenable
# every original modifier before saving or evaluating actual rendered poses.
deform_mods=[m for o in scene.objects if o.type=='MESH' for m in o.modifiers if m.type=='ARMATURE' and m.show_viewport]
for m in deform_mods:m.show_viewport=False
bpy.context.view_layer.update()

def timing(t):
 v=speed(t);phase=sm((v-.02)/.9);run=sm((v-1.02)/1.21)
 j=max([i for i,e in enumerate(events)if e<=t],default=-1)
 t0=events[j]if j>=0 else 1.08;t1=events[j+1]if j+1<len(events)else 11.55
 phi=pi*(j+1+max(0,min(1,(t-t0)/max(.01,t1-t0))))
 return phase,run,phi
height_ceiling=[];desired=[]
for frame in range(1,N+1):
 t=(frame-1)/FPS;phase,run,phi=timing(t)
 rx=.016*sin(phi)*phase;ry=-path(t)
 dz0=-.037*phase-.038*run+.019*phase*cos(2*phi)
 limit=dz0
 for s in ['L','R']:
  y,lift,pitch,plant,k=foot_pose(s,t)
  F=Matrix.Rotation(pitch,4,'X')@R[s+'Foot'].to_3x3().to_4x4()
  rd=F.to_3x3()@R[s+'Foot'].to_3x3().inverted();az=ground+lift-min((rd@a).z for a in shoes[s])
  H=R[s+'Thigh'].translation;L=arm.pose.bones[s+'Thigh'].length+arm.pose.bones[s+'Shin'].length-.012
  horizontal=(track[s]-H.x-rx)**2+(y-H.y-ry)**2
  h=sqrt(max(.04,L*L-horizontal))
  limit=min(limit,az+h-H.z)
 height_ceiling.append(limit);desired.append(dz0)
# Anticipate future reach constraints through a smooth temporal envelope.
# Root may lower earlier, never exceed the actual planted reach ceiling.
root_heights=[]
for i in range(N):
 z=height_ceiling[i]
 for k in range(max(0,i-5),min(N,i+6)):
  z=min(z,height_ceiling[k]+.0045*abs(k-i))
 root_heights.append(z)
for frame in range(1,N+1):
 scene.frame_set(frame);t=(frame-1)/FPS;v=speed(t);phase=sm((v-.02)/.9);run=sm((v-1.02)/1.21)
 # Contact phase follows the actual event interval, not a constant frequency.
 j=max([i for i,e in enumerate(events)if e<=t],default=-1)
 t0=events[j]if j>=0 else 1.08;t1=events[j+1]if j+1<len(events)else 11.55
 phi=pi*(j+1+max(0,min(1,(t-t0)/max(.01,t1-t0))))
 for b in arm.pose.bones:b.matrix_basis=basis[b.name]
 root=arm.pose.bones['Pelvis'];m=R['Pelvis'].copy();m.translation+=Vector((.016*sin(phi)*phase,-path(t),root_heights[frame-1]))
 root.matrix=m
 # Use armature-world X, not bone-local Euler X (which leaned backward).
 # Forward -Y locomotion requires positive X tilt of the upright Z axis.
 for name,angle,twist in [('Spine',2.0*phase+5.0*run,1.2*sin(phi)*phase),('Chest',1.0*phase+4.0*run,2.4*sin(phi+.2)*phase),('Head',-2.5*phase-5.0*run,-.7*sin(phi)*phase)]:
  b=arm.pose.bones[name];bpy.context.view_layer.update()
  m=b.matrix.copy();q=Matrix.Rotation(math.radians(angle),4,'X')@Matrix.Rotation(math.radians(twist),4,'Z')@m;q.translation=m.translation;b.matrix=q
 bpy.context.view_layer.update()
 rec={'frame':frame,'t':t,'speed':v,'feet':{}}
 for s,sgn in [('L',1),('R',-1)]:
  foot=arm.pose.bones[s+'Foot'];th=arm.pose.bones[s+'Thigh'];sh=arm.pose.bones[s+'Shin'];H=th.head.copy();L1=th.length;L2=sh.length
  y,lift,pitch,plant,k=foot_pose(s,t)
  F=Matrix.Rotation(pitch,4,'X')@R[s+'Foot'].to_3x3().to_4x4()
  # Place sneaker's transformed lowest sole point at actual ground+lift.
  rotDelta=F.to_3x3()@R[s+'Foot'].to_3x3().inverted()
  dz=min((rotDelta@a).z for a in shoes[s]);az=ground+lift-dz
  A=Vector((track[s],y,az));A1,K,guard=ik(H,A,L1,L2,sgn)
  th.matrix=orient(R[s+'Thigh'],H,K);bpy.context.view_layer.update()
  sh.matrix=orient(R[s+'Shin'],K,A1);bpy.context.view_layer.update();F.translation=A1;foot.matrix=F;bpy.context.view_layer.update()
  actual=foot.head.copy();delta=(actual-A).length;drift=(actual-prev[s][0]).length if s in prev and plant and prev[s][1] and k==prev[s][2] else 0.;prev[s]=(actual,plant,k)
  rec['feet'][s]={'plant':plant,'anchor':k,'target_error_mm':delta*1000,'planted_ankle_drift_mm':drift*1000,'reach_guard_mm':guard*1000,'shoe_lowest_mm':(actual.z+dz-ground)*1000,'thigh_error_mm':abs((sh.head-th.head).length-L1)*1000,'shin_error_mm':abs((foot.head-sh.head).length-L2)*1000}
  # Upper arm and elbow swing independently; forearm flex increases with speed.
  b=arm.pose.bones[s+'UpperArm'];fore=arm.pose.bones[s+'Forearm'];hand=arm.pose.bones[s+'Hand']
  h=b.head.copy();swing=sgn*cos(phi)*phase
  # Opposing swing advances the front elbow and retracts the back elbow;
  # elbow flex is applied relative to the humerus, not a fixed world-forward wrist.
  shoulder_angle=math.radians((24+27*run)*swing)
  u=Vector((sgn*(.24+.30*run),-math.sin(shoulder_angle),-math.cos(shoulder_angle))).normalized();el=h+u*b.length
  b.matrix=orient(R[s+'UpperArm'],h,el);bpy.context.view_layer.update()
  flex=math.radians(8*phase+78*run+7*phase*cos(phi+.28)*sgn)
  lower=Matrix.Rotation(-flex,3,'X')@u
  lower.x=sgn*(.16+.18*run);lower.normalize();wr=el+lower*fore.length
  fore.matrix=orient(R[s+'Forearm'],el,wr);bpy.context.view_layer.update()
  hh=fore.matrix.to_quaternion()@R[s+'Forearm'].to_quaternion().inverted()@R[s+'Hand'].to_quaternion()
  M=hh.to_matrix().to_4x4();M.translation=wr;hand.matrix=M
  # keep hand digits naturally closed during run, relaxed while standing.
  for digit in range(2,6):
   for n in range(1,4):
    f1=arm.pose.bones.get(f'{s}Finger{digit}_{n}')
    if f1:f1.matrix_basis=basis[f1.name]@Euler((0,0,math.radians(sgn*(5+22*run)*phase)),'XYZ').to_matrix().to_4x4()
 bpy.context.view_layer.update()
 for b in arm.pose.bones:
  b.keyframe_insert('location',frame=frame);b.keyframe_insert('rotation_quaternion',frame=frame);b.keyframe_insert('scale',frame=frame)
 metrics.append(rec)
 if frame%48==0:print('authored frame',frame,flush=True)
for m in deform_mods:m.show_viewport=True
bpy.context.view_layer.update()
# Clean actual environment; shared source rig and hidden assets remain editable.
for o in list(scene.objects):
 if o.type in {'CAMERA','LIGHT'}:bpy.data.objects.remove(o,do_unlink=True)
# Texture-rich path, native geometry, no image background. Direction is sunset.
soil=mat('Warm compacted earth',(.30,.19,.105),.96,0,.28)
grass=mat('Dry grass leaf',(.16,.26,.075),.91)
leaf=mat('Dense broadleaf foliage',(.045,.15,.048),.87)
leaf2=mat('Sunlit olive leaves',(.11,.24,.052),.85)
bark=mat('Tree bark',(.12,.068,.031),.99,0,.55)
stone=mat('Weathered warm rock',(.24,.21,.155),.95,0,.28)
def terrain_material(name,c1,c2,scale):
 m=mat(name,c1,.94);n=m.node_tree.nodes;l=m.node_tree.links;bs=n.get('Principled BSDF');tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=scale;tex.inputs['Detail'].default_value=4.;r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.18;r.color_ramp.elements[0].color=(*c1,1);r.color_ramp.elements[1].position=.82;r.color_ramp.elements[1].color=(*c2,1);l.new(tex.outputs['Fac'],r.inputs['Fac']);l.new(r.outputs['Color'],bs.inputs['Base Color']);b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.34;b.inputs['Distance'].default_value=.08;l.new(tex.outputs['Fac'],b.inputs['Height']);l.new(b.outputs['Normal'],bs.inputs['Normal']);return m
soil=terrain_material('Layered soil path material',(.15,.085,.038),(.47,.32,.16),38)
gmat=terrain_material('Dry meadow moss and earth',(.075,.105,.034),(.25,.31,.086),8)
def plane(name,center,size,material):
 bpy.ops.mesh.primitive_plane_add(size=2,location=center);ob=bpy.context.object;ob.name=name;ob.scale=(size[0],size[1],1);ob.data.materials.append(material);return ob
plane('Landscape ground',(0,-10,ground-.012),(100,100),gmat);plane('Continuous ochre trail',(0,-10,ground),(1.34,45),soil)
ico_cache={}
def ellipsoid(name,location,scale,material,sub=2):
 key=(sub,material.name)
 if key not in ico_cache:
  bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1);proto=bpy.context.object;me=proto.data;me.materials.append(material)
  for p in me.polygons:p.use_smooth=True
  ico_cache[key]=me;bpy.data.objects.remove(proto,do_unlink=True)
 o=bpy.data.objects.new(name,ico_cache[key]);scene.collection.objects.link(o);o.location=location;o.scale=scale;return o
# Far ridge silhouettes reproduce the source's layered lavender hills, but use real terrain volume.
for k in range(11):
 x=18+random.uniform(0,42);y=-34+k*5+random.uniform(-4,4);z=-2.5
 hmat=mat('Atmospheric ridge '+str(k),(.15+.012*(k%3),.19+.015*(k%3),.17+.02*(k%3)),.92)
 ellipsoid('Rolling distant hillside '+str(k),(x,y,z),(10+random.uniform(2,8),12+random.uniform(2,9),5+random.uniform(1,5)),hmat,3)
# Actual trunk/branches and layered leaf crowns using simple linked native geometry.
def branch(a,b,r0,r1):
 d=Vector(b)-Vector(a);q=12;vs=[];fs=[]
 for layer,rad in [(0,r0),(1,r1)]:
  for j in range(q):ang=2*pi*j/q;vs.append((rad*cos(ang),rad*sin(ang),(layer-.5)*d.length))
 for j in range(q):fs.append((j,(j+1)%q,q+(j+1)%q,q+j))
 fs.extend([tuple(reversed(range(q))),tuple(q+j for j in range(q))]);o=mesh_obj('Organic trunk or branch',vs,fs,bark);o.location=(Vector(a)+Vector(b))*.5;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();return o
for k in range(23):
 x=random.uniform(3.2,14);y=random.uniform(-27,8);sz=random.uniform(1.25,2.6)
 branch((x,y,ground),(x+.08,y+.04,sz),.10*sz,.045*sz)
 for j in range(4):
  a=j*2*pi/4+random.random()*.8;e=(x+cos(a)*.72*sz,y+sin(a)*.72*sz,sz*random.uniform(.85,1.2));branch((x,y,sz*.59),e,.055*sz,.012*sz)
  for l in range(3):
   p=(e[0]+random.uniform(-.3,.3)*sz,e[1]+random.uniform(-.3,.3)*sz,e[2]+random.uniform(-.15,.3)*sz)
   ellipsoid('Layered irregular crown',p,(sz*random.uniform(.33,.53),sz*random.uniform(.30,.52),sz*random.uniform(.37,.54)),leaf if l%2==0 else leaf2,2)
# Small foliage is actual merged mesh, random seeded deterministic.
gv=[];gf=[]
for i in range(2600):
 x=random.choice([-1,1])*random.uniform(1.38,8);y=random.uniform(-24,5);h=random.uniform(.07,.27)
 for k in range(3):
  a=random.uniform(0,2*pi);w=random.uniform(.011,.027);dx=cos(a);dy=sin(a);p=len(gv);gv.extend([(x-dy*w,y+dx*w,ground),(x+dy*w,y-dx*w,ground),(x+dx*h*.28,y+dy*h*.28,ground+h)]);gf.append((p,p+1,p+2))
mesh_obj('Thousands of grass blades',gv,gf,grass)
for i in range(65):
 x=random.choice([-1,1])*random.uniform(.9,4);y=random.uniform(-24,5);z=ground-.015;sc=random.uniform(.035,.10)
 ellipsoid('Trail pebble',(x,y,z),(sc,sc*random.uniform(.65,1.4),sc*.38),stone,1)
# Warm natural sunlight and indirect world illumination. Camera-independent sunlight.
world=bpy.data.worlds.new('Golden-hour physical sky');world.use_nodes=True;n=world.node_tree.nodes;n.clear();l=world.node_tree.links;sky=n.new('ShaderNodeTexSky');sky.sky_type='NISHITA';sky.sun_elevation=math.radians(12);sky.sun_rotation=math.radians(75);sky.sun_disc=True;sky.altitude=.08
bg=n.new('ShaderNodeBackground');bg.inputs['Strength'].default_value=.22;l.new(sky.outputs['Color'],bg.inputs['Color']);wo=n.new('ShaderNodeOutputWorld');l.new(bg.outputs[0],wo.inputs[0]);scene.world=world
bpy.ops.object.light_add(type='SUN',location=(7,4,8));sun=bpy.context.object;sun.name='Golden natural sun';sun.data.energy=2.4;sun.data.angle=math.radians(3.0);sun.data.color=(1,.81,.58);sun.rotation_euler=(Vector((0,0,0))-sun.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.light_add(type='AREA',location=(-4,-3,4));fill=bpy.context.object;fill.name='Broad sky bounce';fill.data.energy=300;fill.data.shape='DISK';fill.data.size=6;fill.data.color=(.74,.84,1);fill.rotation_euler=(Vector((0,0,1))-fill.location).to_track_quat('-Z','Y').to_euler()
# Motivated tracking camera: establish, close gently on early walk, track run
# dynamically, then ease outward as character stops. No arbitrary cuts.
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam;cam.name='Cinematic tracking camera';cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=24;cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=5.6;cam.rotation_mode='QUATERNION'
for f in range(1,N+1):
 t=(f-1)/FPS;run=sm((speed(t)-1)/1.23);approach=sm((t-.4)/2.2);finish=sm((t-9.2)/2.1)
 side=6.7-.85*approach+.20*run+.38*finish
 ypos=-path(t)-.65-.14*run+.25*finish
 z=1.55-.28*run+.16*finish
 cam.location=(-side,ypos,z)
 target=Vector((0,-path(t)-.06-.03*run,.98+.04*run));cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y')
 cam.data.lens=40+2.0*approach-2.0*run-1.5*finish;cam.data.dof.focus_distance=(target-cam.location).length
 cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f);cam.data.keyframe_insert('lens',frame=f);cam.data.dof.keyframe_insert('focus_distance',frame=f)
# Render test with real scene, Cycles CPU, sample before committing full render.
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=16;scene.cycles.use_denoising=True;scene.cycles.max_bounces=6;scene.cycles.diffuse_bounces=2;scene.cycles.glossy_bounces=2
scene.render.resolution_x=1080;scene.render.resolution_y=1920;scene.render.resolution_percentage=45;scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
scene.render.use_motion_blur=True;scene.render.motion_blur_shutter=.36
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.2
scene.frame_set(1);bpy.context.view_layer.update()
dest.parent.mkdir(parents=True,exist_ok=True);bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);assert sha(src)==input_sha
maxm={k:max(r['feet'][s][k]for r in metrics for s in ['L','R'])for k in ['target_error_mm','planted_ankle_drift_mm','reach_guard_mm','thigh_error_mm','shin_error_mm']}
r={'source_native_sha256':input_sha,'scene_sha256':sha(dest),'source_reference':'12 s flat reference, original modern character reconstructed as a new rigged adaptation','frames':N,'fps':FPS,'metrics':maxm,'frame_metrics':metrics,'distance_m':path(12),'duration_preserved':True,'scope':'actual native character and environmental reconstruction; motion and visual gates pending'}
dest.with_suffix('.json').write_text(json.dumps(r,indent=2));print('NATIVE BUILD',maxm,'distance',path(12),flush=True)
