import bpy as b,sys,os,math,numpy as np,json
from mathutils import Quaternion,Vector
from math import sin,cos,pi,exp
k=sys.argv[-1]; L,I,T,K=[k==n for n in ('lakshmi','ila','tata','karthik')]
path=os.path.abspath('r3/'+k)
s=b.context.scene;ob=list(s.objects);rig=next(o for o in ob if o.type=='ARMATURE')
bones=rig.pose.bones;body=ob[1 if K else 2]
rig.animation_data_clear()
s.frame_start=1;s.frame_end=120;s.render.fps=24;s.render.fps_base=1
s.render.use_persistent_data=True;s.cycles.samples=6;s.cycles.use_denoising=False
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
s.world.color=(.84,.79,.69)
def arr(data,field='co',n=3):
 a=np.empty(len(data)*n,np.float32);data.foreach_get(field,a);return a.reshape(-1,n)
def smooth(t):
 u=np.clip(t,0,1);return u*u*(3-2*u)
def bell(x,w):return np.exp(-(x/w)**2)
for m in b.data.materials:
 if not m.node_tree:continue
 t=m.node_tree
 for node in t.nodes:
  if node.type=='VALTORGB':
   r=node.color_ramp;r.interpolation='LINEAR'
   while len(r.elements)>2:r.elements.remove(r.elements[-1])
   r.elements[0].position=0;r.elements[1].position=1
   r.elements[0].color=(.50,.40,.47,1);r.elements[1].color=(1.12,1.07,.99,1)
   for p,col in [(.06,(.57,.47,.51)),(.10,(.78,.68,.65)),(.44,(.85,.77,.72)),(.48,(1,.97,.94)),(.83,(1.03,.99,.96))]:r.elements.new(p).color=(*col,1)
  if node.type=='MATH' and node.operation=='GREATER_THAN':node.inputs[1].default_value=.78
cloth=[]
for i,o in enumerate(ob):
 if o.type!='MESH':continue
 me=o.data; keys=me.shape_keys
 if keys:keys.animation_data_clear()
 a=arr(me.vertices);x,y,z=a.T.copy();ax=abs(x);side=np.sign(x)
 if o==body:
  if I:
   w=smooth((.145-z)/.1);a[:,0]+=(x-side*.11)*.19*w;a[:,1]+=(y+.01)*.14*w
  if T:
   w=bell(z-1.09,.15)*smooth((ax-.168)/.06);a[:,0]+=side*.004*w;a[:,1]+=(y+.065)*w*.066
  if L or K:
   w=smooth((ax-(.171 if L else .26))/.04)*bell(z-(.865 if L else .96),.115)
   a[:,0]+=side*w*.004;a[:,1]+=(y+.1)*w*.042
 if L and i in [12,13,14,15]:
  if i in [12,13]:
   a[:,1]-=smooth((y-.10)/.17)*(.053*bell(z-1.03,.19)+.014*bell(z-.66,.2))
  else:
   a[:,0]*=1+.073*smooth((.72-z)/.55)
   a[:,1]-=smooth((-y-.02)/.07)*(.010+.009*np.cos(47*x+3*z))*smooth((.91-z)/.29)
  cloth.append(o)
 if I and i==11:
  a[:,0]*=1+.032*bell(z-.92,.068)+.045*smooth((.75-z)/.5)
  a[:,1]-=.009*bell(z-.93,.05)*smooth(-y/.1)
  a[:,1]-=.017*smooth((y-.095)/.08)*bell(z-.8,.27)
  cloth.append(o)
 if I and i in [12,14]:a[:,0]-=.013
 if I and i==9:
  a[:,0]+=.035*smooth((1.49-z)/.42);a[:,1]+=.013*np.sin((1.54-z)*6);cloth.append(o)
 if T and i==9:
  a[:,2]-=.025*smooth((1.452-z)/.056)*(.75+.25*np.cos(x*190))
  a[:,1]-=.006*smooth((1.455-z)/.052)
 if T and i==12:
  w=smooth((.88-z)/.5);a[:,2]+=w*(.056*bell(x,.056)+.04*ax/.19)
  a[:,1]+=w*smooth(-y/.12)*(.045*bell(x,.034)-.014*np.sin(47*ax+z*5))
  a[:,0]*=1+.055*bell(z-.54,.17);cloth.append(o)
 if T and i in [15,16]:a[:,1]-=.022;a[:,0]-=.011
 if K and i in [8,9,10,11,14,15,16,17,18]:
  if i in [8,10,11]:
   a[:,1]-=.008*smooth(-y/.08)*(.6+.4*np.sin(42*x+z*4))
   a[:,0]+=side*.006*bell(z-.53,.14)*np.cos(32*z+4*x);cloth.append(o)
  if i in [8,9,10,15,17]:
   mod=o.modifiers.new('Tailored surface','SUBSURF');mod.levels=1;mod.render_levels=1;mod.boundary_smooth='PRESERVE_CORNERS'
 if L and i in [11,12,13]:
  w=bell(z-.928,.061)*smooth((y-.012)/.045)
  a[:,0]+=side*.011*w*smooth(ax/.08)
  a[:,1]+=.012*w
 if L and i in [14,15]:
  a[:,0]+=side*.012*bell(z-.71,.106)*smooth((ax-.11)/.07)
 if I and i==11:
  w=smooth((z-.81)/.18)*smooth((1.065-z)/.07)
  a[:,0]*=1-.124*w
  a[:,1]-=.041*w*smooth((y-.07)/.07)
  a[:,2]+=.018*bell(z-.98,.04)*np.sin(x*10)
 if I and i in [12,14]:a[:,0]-=.012
 if T and i==9:
  # Preserve the source stubble as the base of the short layered beard.
  a[:,2]+=.014*smooth((1.452-z)/.056)
 if K and i==8:
  a[:,2]-=.009*bell(z-.876,.048)*bell(x,.04)
  mod.subdivision_type='SIMPLE'
 delta=a-arr(me.vertices)
 if keys:
  for q in keys.key_blocks:
   q.data.foreach_set('co',(arr(q.data)+delta).ravel())
   if q==keys.key_blocks[0]:continue
   for f in range(1,121):
    t=f-1;bt=[30,37,51,26][[L,I,T,K].index(True)]
    if 'blink' in q.name.lower():v=max(exp(-((t-j)/1.55)**2) for j in [bt,bt+58])
    elif q.name.lower() in ['smile','warm_smile','warm smile','focus','quiet_resolve','concern','worry']:
     if not ((L and q.name=='Smile') or (I and q.name=='warm_smile') or (T and q.name=='concern') or (K and q.name=='Focus')):continue
     v=.7*exp(-((t-65)/21)**2)
    else:continue
    q.value=v;q.keyframe_insert('value',frame=f)
 else:me.vertices.foreach_set('co',a.ravel())
 me.update()
 if o in cloth:
  o.shape_key_add(name='Basis');q=o.shape_key_add(name='Settle')
  u=a.copy();w=smooth((1.51-z)/.4) if i==9 and I else smooth((.93-z)/.64)
  u[:,0]+=(.026 if i==9 and I else .009)*w
  u[:,1]+=.004*w*np.sin(x*23+z*6);q.data.foreach_set('co',u.ravel());q.slider_min=-1
  for f in range(1,121,2):
   q.value=sin((f-12)*.074)*sin(pi*(f-1)/119);q.keyframe_insert('value',frame=f)
if T:
 # Rounded, swept tapered tufts on the mandible. Each root follows the jaw arc.
 verts=[];faces=[];colors=[]
 for j in range(-18,19):
  t=j/18; ang=t*1.27;xx=.054*sin(ang);yy=-.134-.058*cos(ang)
  for l in range(12):
   u=l/11;rad=.0058*(1-u**2)**.75+.00008
   for h in range(8):
    phi=h*pi/4
    verts.append((xx*(1-.22*u)+rad*cos(phi),yy+.008*u*u-.004*sin(pi*u)+rad*sin(phi),1.433+.023*t*t-u*(.048-.009*t*t+.003*sin(j*4))))
    q=(.39+.07*cos(j*7)+.075*(1-u))*(1+.11*cos(phi))
    colors.append((q,q*.96,q*.87,1))
    if l:
     v=len(verts)-1;w=v+1 if h<7 else v-7;faces.append((v,w,w-8,v-8))
 me=b.data.meshes.new('Mandible locks');me.from_pydata(verts,[],faces);me.update()
 o=b.data.objects.new('Rudrayya • brushed silver beard',me);s.collection.objects.link(o)
 me.materials.append(ob[9].active_material)
 ca=me.color_attributes.new(name='ARKIES_sRGB',type='FLOAT_COLOR',domain='POINT');ca.data.foreach_set('color',np.array(colors,np.float32).ravel())
 for poly in me.polygons:poly.use_smooth=True
 o.vertex_groups.new(name='head').add(list(range(len(verts))),1,'REPLACE')
 o.modifiers.new('Head follow','ARMATURE').object=rig
def bone(n):return bones.get(n)
base={p.name:p.matrix_basis.to_quaternion() for p in bones}
def rotate(p,axis,angle,f):
 if not p:return
 p.rotation_mode='QUATERNION';p.rotation_quaternion=base[p.name]@Quaternion(p.bone.matrix_local.to_3x3().inverted()@Vector(axis),angle);p.keyframe_insert('rotation_quaternion',frame=f)
for f in range(1,121):
 t=f-1; u=t/119;ease=sin(pi*u)**2;beat=exp(-((t-[54,65,72,48][[L,I,T,K].index(True)])/22)**2)
 turn=[.21,-.31,.16,-.34][[L,I,T,K].index(True)]*(ease-.13*sin(pi*4*u))
 rotate(bone('Head' if K else 'head'),(.16,0,1),turn,f)
 rotate(bone('Spine' if K else 'spine-2' if L else 'spine'),(.2,1,.12),.055*sin(pi*2*u)*ease,f)
 for side in ['l','r']:
  m=1 if side=='l' else -1
  g=(beat if m==1 else .17*ease)
  rotate(bone(side.upper()+'Forearm' if K else side+'-forearm'),(1,-m*.28,0),(.32 if T else .54)*g+.075*ease,f)
  for d in range(1,6):
   for j in range(1,4):
    p=bone(side.upper()+f'Finger{d}_{j}' if K else side+f'-finger-{d}-{j}')
    rotate(p,(.08,m,0),(.075 if d==1 else [.32,.46,.23][j-1])*(g+.12),f)
s.frame_set(1);b.context.view_layer.update()
z=[1.575,1.66,1.60,1.855][[L,I,T,K].index(True)]
c=s.camera
def cam(p,a,scale):
 p=Vector(p);c.location=p+Vector((5*sin(a),-5*cos(a),0));c.rotation_euler=(p-c.location).to_track_quat('-Z','Y').to_euler();c.data.ortho_scale=scale
cam((0,0,z*.5),.38,z*1.12)
s.render.resolution_x=270;s.render.resolution_y=480
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=path+'.blend',compress=True,copy=True)
for i,a in enumerate([0,35,90,180,0,38,112]):
 h=bone('LHand' if K else 'l-hand' if L else 'l-palm')
 p=(0,0,z*.5) if i<4 else (0,-.05,z-.14) if i<6 else rig.matrix_world@h.tail+Vector((0,0,-.035))
 cam(p,math.radians(a),z*1.1 if i<4 else .36 if i<6 else .30)
 s.render.resolution_x=270 if i<4 else 360;s.render.resolution_y=480 if i<4 else 360
 s.render.filepath=path+str(i)+'.png';b.ops.render.render(write_still=True)
