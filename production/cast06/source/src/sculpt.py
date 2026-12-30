"""Character study rigs derived from Cast05 in Blender. Units are real metres."""
import sys,os,re,bpy,bmesh,math,numpy as np,json,hashlib,time
from math import pi
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
from cache import export_scene,raw
specs=json.load(open(root/'src'/'designs.json'))['roles']
sin,cos=np.sin,np.cos
def sm(a,b,x):
 u=np.clip((x-a)/(b-a),0,1);return u*u*(3-2*u)
def mix(a,b,f):return a+(b-a)*f
def col(v):return np.array(list(bytes.fromhex(v.strip('#'))),float)/255 if type(v)==str else np.asarray(v)
def pigment(m,c):
 a=m.color_attributes.get('Loom') or m.color_attributes.new(name='Loom',type='FLOAT_COLOR',domain='POINT')
 rgba=np.ones((len(m.vertices),4),'f');rgba[:,:3]=np.clip(col(c),0,1).reshape(-1,3)
 a.data.foreach_set('color_srgb',rgba.ravel())
 m.color_attributes.active_color=a
 m.color_attributes.render_color_index=m.color_attributes.find(a.name)
def shader():
 mat=bpy.data.materials.new('ARKIES • woven pigment');mat.use_nodes=True
 t=mat.node_tree;bs=t.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.76
 vc=t.nodes.new('ShaderNodeVertexColor');vc.layer_name='Loom';vc.location=(-320,240);t.links.new(vc.outputs[0],bs.inputs[0]);return mat
def dye(o,c):
 m=o.data;pigment(m,c);m.materials.clear();m.materials.append(loom)
def world(o,v):return (v@np.asarray(o.matrix_world)[:3,:3].T+np.asarray(o.matrix_world)[:3,3])/h
def local(o,v):
 m=np.asarray(o.matrix_world.inverted());return (v*h)@m[:3,:3].T+m[:3,3]
def verts(o):return world(o,raw(o.data.vertices,'co',len(o.data.vertices),3))
def edit(o,fn):
 m=o.data
 for data in ([k.data for k in m.shape_keys.key_blocks] if m.shape_keys else [])+[m.vertices]:
  v=world(o,raw(data,'co',len(data),3));fn(v);data.foreach_set('co',local(o,v).astype('f').ravel())
 m.update()
def canon(n):return n.lower().replace('-','').replace('_','')
def bone(key):return bones[canon(key)]
def point(key):return np.array(rig.matrix_world@bone(key).head_local)/h
def paint(base,shape):return np.broadcast_to(col(base),(*shape,3)).copy()
def surface(x,y,z):return np.stack(np.broadcast_arrays(x,y,z),-1)
def cloth(name,v,c,closed=False,weight='core',thick=.0016,wind=0,flip=False,smooth=0,merge=False):
 # Cylindrical or open quad grid. Each vertex can carry a distinct woven colour.
 nr,nc=v.shape[:2];ids=np.arange(nr*nc).reshape(nr,nc)
 i=ids[:-1,:] if closed else ids[:-1,:-1];j=np.roll(ids,-1,axis=1)[:-1,:i.shape[1]]
 fs=np.stack((i,j,j+nc,i+nc),-1).reshape(-1,4)
 if flip:fs=fs[:,::-1]
 v=v.reshape(-1,3)
 me=bpy.data.meshes.new(name);me.from_pydata((v*h).tolist(),[],fs.tolist())
 ob=bpy.data.objects.new(name,me);sc.collection.objects.link(ob)
 me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
 dye(ob,c)
 z=v[:,2]
 pelvis=bone('pelvis').name; spine=bone('spine').name; chest=bone('chest').name
 t=sm(.535,.70,z);b=sm(.635,.795,z)
 weights={pelvis:1-t,spine:t-b,chest:b}
 if weight=='legs':
  t=sm(.38,.505,z);f=sm(.20,.325,z)
  weights={pelvis:t}
  for sign,side in [(1,'l'),(-1,'r')]:
   j=(v[:,0]*sign>0).astype(float)
   weights[bone(side+'thigh').name]=j*(1-t)*f;weights[bone(side+'shin').name]=j*(1-t)*(1-f)
 elif weight=='head':weights={bone('head').name:np.ones(len(z))}
 elif weight=='cape':
  d=.18*sm(.42,.82,z);weights={pelvis:(1-t)*(1-d),spine:(t-b)*(1-d),chest:b*(1-d)+d}
 elif weight=='pin':
  weights={chest:np.ones(len(z))}
 elif isinstance(weight,dict):weights=weight
 for k,w in weights.items():
  if np.max(w)<.001:continue
  g=ob.vertex_groups.new(name=k);a=np.clip(np.rint(100*w),0,100).astype(int)
  for p in np.unique(a):
   if p:g.add(np.where(a==p)[0].tolist(),float(p)/100,'REPLACE')
 if merge or smooth:
  bm=bmesh.new();bm.from_mesh(me)
  if merge:bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00005)
  if smooth:
   mask=[a for a in bm.verts if not a.is_boundary]
   for _ in range(smooth):bmesh.ops.smooth_vert(bm,verts=mask,factor=.54,use_axis_x=True,use_axis_y=True,use_axis_z=True)
  bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
 if wind:
  ob.shape_key_add(name='Basis');k=ob.shape_key_add(name='Hem follow')
  v=raw(k.data,'co',len(k.data),3)/h
  d=sm(.71,.13,v[:,2]);v[:,0]+=wind*d*(.68+.32*sin(v[:,1]*27+v[:,2]*14));v[:,1]+=wind*d*.37
  k.data.foreach_set('co',(v*h).astype('f').ravel());k.slider_min=-1
  for fr,value in [(1,0),(20,-.15),(38,.28),(60,1),(79,-.32),(100,.14),(120,0)]:k.value=value;k.keyframe_insert(data_path='value',frame=fr)
 am=ob.modifiers.new('Costume follows performance','ARMATURE');am.object=rig
 if thick:
  mod=ob.modifiers.new('Turned selvedge','SOLIDIFY');mod.thickness=thick*h;mod.offset=0;mod.use_rim=True
 add.append(name);return ob
def grid(n=60,k=100,closed=True):
 return np.meshgrid(np.linspace(0,1,k,endpoint=not closed),np.linspace(0,1,n))
# Age, cranial width, jaw breadth, eye openness, corner cant, brow pitch,
# nose projection, resting smile, chin above clavicles, skull height, style.
DN='''ila 16 .350 .88 1.07 .029 .045 .90 -.04 .035 .132 part
tata 76 .349 1.12 .70 -.015 -.02 1.50 .44 .019 .143 bald
karthik 17 .345 1.06 .87 .025 .071 1.00 .43 .030 .129 prince
vishakha 34 .344 .90 .89 .044 .066 1.05 -.23 .036 .132 veil
kalanemi 49 .314 1.20 .66 .031 .095 1.45 -.57 .028 .127 iron
devadatta 42 .379 1.22 .83 .027 .065 1.23 -.18 .020 .132 warrior
dronavarma 64 .349 1.13 .80 .005 .044 1.27 -.29 .023 .133 silver
king 56 .392 1.19 .74 .012 .071 1.34 -.18 .024 .134 royal
guru 51 .351 1.01 .92 -.009 -.027 1.16 .18 .027 .137 teacher
boy 14 .371 .91 1.10 .027 .054 .82 .72 .021 .146 boy
child 7 .420 .92 1.36 -.002 -.049 .68 -.08 .018 .174 twintail
mother 33 .354 .98 1.10 -.007 -.043 .93 -.12 .030 .139 part
healer 49 .370 1.03 .98 .014 .006 1.02 .41 .032 .135 bun
sister 22 .342 .93 1.09 -.015 -.035 .88 -.14 .038 .142 part
villager 46 .390 1.17 .83 .015 .028 1.18 .47 .022 .143 crop
boatman 38 .370 1.13 .87 .022 .021 1.18 .36 .022 .132 band
messenger 27 .348 .99 .98 .017 .037 1.03 .32 .032 .136 hood
scribe 38 .332 1.02 .92 -.009 .022 1.23 -.06 .032 .136 smooth
guard 39 .398 1.24 .84 .017 .081 1.19 -.28 .019 .132 wrap
gatekeeper 55 .380 1.24 .79 .005 .062 1.26 -.26 .024 .135 bald
delegate 55 .409 1.20 .81 .018 .022 1.20 .14 .018 .138 turban
announcer 40 .360 1.05 1.02 .014 -.018 1.08 .94 .030 .128 wave
wind_master 54 .340 1.13 .82 .026 .083 1.24 -.20 .030 .129 band
attendant 27 .366 .95 1.06 .006 -.013 .91 .52 .027 .14 smooth
elder 76 .375 1.19 .72 .005 .037 1.49 -.21 .019 .142 bald
competitor 20 .371 1.19 .87 .012 .068 1.11 -.07 .023 .138 crop
student 16 .368 .89 1.09 -.025 -.035 .91 -.09 .025 .144 flat
traveller 43 .338 1.02 .98 -.023 -.058 1.21 -.37 .028 .136 travel
karthik_follower 17 .362 .96 1.02 .024 .046 .94 .69 .029 .133 wave
spy 30 .321 1.07 .83 .023 .085 1.27 -.35 .033 .135 hood
family_a 43 .381 1.05 .98 .012 .005 1.04 .45 .030 .145 part
family_b 46 .387 1.10 .89 -.005 .026 1.19 .30 .026 .143 crop
family_c 74 .383 1.06 .81 -.021 -.025 1.10 .60 .025 .145 bun
family_d 10 .405 .94 1.25 .017 .006 .74 .88 .020 .158 boy'''
profiles={s.split()[0]:s.split()[1:] for s in DN.splitlines()}
def unit(a):
 return a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-10)
def sphere(n,o,rad,color,w='head',dim=(19,28)):
 u,t=grid(*dim);a=u*(2*pi);p=(t-.5)*(pi-.005)
 return cloth(n,np.array(o)+surface(sin(a)*cos(p),-cos(a)*cos(p),sin(p))*rad,color,True,w,0)
def tube(n,pts,rad,color,w='head',ratio=1,k=10,axis=(0,-1,0)):
 p=np.array(pts);T=unit(np.gradient(p,axis=0));B=unit(np.cross(T,np.array(axis)));N=unit(np.cross(B,T))
 a=np.linspace(0,2*pi,k,endpoint=False)[None,:,None]
 q=p[:,None,:]+np.broadcast_to(rad,(len(p),))[:,None,None]*(B[:,None,:]*sin(a)+N[:,None,:]*cos(a)*ratio)
 return cloth(n,q,color,True,w,0)
def smoothpath(P,n=36):
 P=np.array(P);p=np.vstack((P[0],P,P[-1]));t=np.linspace(0,len(P)-1-.0001,n);i=t.astype(int)
 u=(t-i)[:,None];a,b,c,d=p[i],p[i+1],p[i+2],p[i+3]
 return b+.5*u*(c-a+u*(2*a-5*b+4*c-d+u*(3*(b-c)+d-a)))
def pose(ob,n,v,frames):
 if not ob.data.shape_keys:ob.shape_key_add(name='Basis')
 k=ob.shape_key_add(name=n);k.data.foreach_set('co',(v.reshape(-1,3)*h).astype('f').ravel())
 for f,x in frames:k.value=x;k.keyframe_insert(data_path='value',frame=f)
 k.value=0
def ip(z,y):
 # Uniform coordinate, slope-limited cubic interpolation of a sculpt profile.
 x=np.clip(z,0,.99999)*(len(y)-1);i=x.astype(int);a=x-i
 y=np.asarray(y);d=np.diff(y);m=np.r_[d[0],(d[1:]+d[:-1])*.5*(d[1:]*d[:-1]>0),d[-1]]
 return y[i]+(y[i+1]-y[i])*a*a*(3-2*a)+a*(1-a)*((1-a)*m[i]-a*m[i+1])
def gauss(x):return np.exp(-x*x)
def dims(z):
 w=W*ip(z,[.025,.34,.53,.68,.786,.865,.935,.975,1,1,.998,.995,.989,.968,.943,.897,.837,.74,.592,.425,.07])
 w*=1+(jaw-1)*gauss((z-.162)/.137)
 y=ip(z,[-.327,-.279,-.204,-.133,-.071,-.017,.014,.020,.015,.012,.010,.009,.012,.018,.026,.032,.042,.049,.054,.057,.06])
 d=ip(z,[.023,.121,.198,.277,.33,.378,.421,.442,.441,.431,.433,.438,.443,.439,.428,.405,.372,.321,.26,.179,.033])
 return w,y,d
def details(x,z):
 a=abs(x)/W;dx=abs(x)
 eye=.017*gauss((a-.446)/.304)*gauss((z-E)/.070)
 brows=-.008*gauss((a-.408)/.31)*gauss((z-E-.096)/.047)
 cheek=-.018*gauss((a-.573)/.32)*gauss((z-E+.099)/.09)
 jowl=.018*(jaw-1)*gauss((a-.67)/.16)*gauss((z-.258)/.085)
 nose=-noseval*(.041*gauss(x/.048)*gauss((z-E+.076)/.115)+.052*gauss(x/.064)*gauss((z-NT)/.049)+.020*gauss((dx-.049)/.024)*gauss((z-NT+.014)/.024))
 lip=-.017*gauss((z-M)/.046)*gauss(x/.126)
 return nose+eye+brows+lip+cheek+jowl
def faceY(x,z):
 w,y,d=dims(z);a=x/np.maximum(.001,w)
 v=np.sqrt(np.clip(1-a*a,0,1));return y-d*v**.802+details(x,z)*sm(0,.43,v)
def plane(x,z,lift=.002):
 return surface(x,faceY(x,z)-lift,z)*S+org
def line(n,x,z,rad,c,offset=.004,k=7):
 return tube(n,plane(x,z,offset),S*rad,c,k=k)
def clean():
 # Keep the rig, the articulated limbs and the original uncut head under a mask.
 for ob in parts:
  if ob==body:continue
  v=verts(ob);n=ob.name
  if np.min(v[:,2])>=.82 or re.search('Hair •|silver wire|rear coiffure|Wind headcloth|Mantle •|Spy narrow|Natural gathered|Short woven',n):bpy.data.objects.remove(ob,do_unlink=True)
 v=verts(body);at=body.data.color_attributes.active_color
 cs=raw(at.data,'color_srgb',len(v),4)[:,:3]
 pick=(abs(v[:,0])<.048)&(abs(v[:,2]-zc)<.020)
 global skin
 skin=np.median(cs[pick],axis=0)
 skin=np.clip(skin*np.array([1.095,1.021,1.01]),0,1)
 if role=='sister':skin*=1.09
 if role=='kalanemi':skin=col('#976c54')
 if role=='announcer':skin=col('#a76b43')
 if role=='competitor':skin=col('#99603d')
 if role=='delegate':skin=col('#b88158')
 a=np.clip((cs+.025)/(np.median(cs[pick],axis=0)+.025),.79,1.13)
 dye(body,skin*a)
 def blend(v):
  x,y,z=v.T
  f=sm(zc-.026,zc+.013,z)*sm(.078,.035,abs(x))
  y[:]=mix(y,basey+.02*(y-basey),f);x*=1-.62*f
 edit(body,blend)
 vg=body.vertex_groups.new(name='Original portrait archive')
 vg.add(np.flatnonzero(v[:,2]>zc+.013).tolist(),1.,'REPLACE')
 mod=body.modifiers.new('Head and collar cut','MASK');mod.vertex_group=vg.name;mod.invert_vertex_group=True;mod.use_smooth=True;mod.threshold=.02
def neck():
 u,t=grid(35,72);a=2*pi*u
 z=mix(zc-.043,org[2]+.233*S,t)
 sz=.025 if lady else .031 if jaw>1.07 else .027
 if age<13:sz=.027
 taper=sm(zc-.032,zc+.017,z);top=sm(org[2]-.02,org[2]+.25*S,z)
 x=sin(a)*(sz+.008*(1-taper)**2-.014*sm(zc-.014,zc-.043,z)+.006*top)
 mid=mix(basey,org[1]+.031*S,sm(zc-.038,org[2]+.023,z))
 y=mid-cos(a)*(sz*1.08-.015*sm(zc-.012,zc-.041,z)+.002*top)
 p=surface(x,y,z);c=paint(skin,z.shape)*(.985-.146*top-.041*gauss((abs(sin(a))-.62)/.145)*sin(pi*t))[...,None]
 A=sm(zc-.022,zc+.019,z).ravel();B=sm(zc+.012,org[2]+.195*S,z).ravel()
 cloth('Skin • nape to clavicles',p,c,True,{bone('chest').name:1-A,bone('neck').name:A-B,bone('head').name:B},0)
def head():
 u,z=grid(133,160);q=2*pi*u;w,Y,d=dims(z);x=w*sin(q);b=cos(q)
 y=Y-np.where(b>0,np.maximum(0,b)**.802,b*(.84+.18*sm(.26,.48,z)))*d+details(x,z)*sm(0,.43,b)
 blush=gauss((abs(x)/W-.52)/.32)*gauss((z-E+.102)/.077)*sm(.1,.6,b)
 shadow=.125*gauss((abs(x)/W-.43)/.30)*gauss((z-E-.028)/.067)*sm(.12,.65,b)
 c=paint(skin,z.shape)*(1-shadow)[...,None]+blush[...,None]*np.array([.072,-.017,-.010])
 c*=(1-.071*gauss(x/.054)*gauss((z-NT+.050)/.027))[...,None]
 p=org+S*surface(x,y,z)
 ob=cloth('Face • cheeks orbital bridge and jaw',p,c,True,'head',0)
 posed=p.copy();posed[:,:,2]-=S*.052*sm(M+.084,.004,z)*sm(-.08,.85,b)
 pose(ob,'Jaw • open',posed,speak)
 for side in [-1,1]:
  o=np.array([side*W*1.005,-.025,.38])
  sphere('Skin • helix '+str(side),org+o*S,np.array([.066,.053,.112])*S,skin)
  sphere('Skin • concha '+str(side),org+(o+[side*.015,-.021,.007])*S,np.array([.051,.04,.075])*S,skin*[.88,.68,.69])
  t=np.linspace(0,1,25);v=surface(side*(W+.015+.022*sin(t*3.7)),-.066-.012*sin(t*pi),.349+.071*t)
  tube('Skin • inner helix',org+v*S,S*(.002+.009*sin(pi*t)),skin)
  if lady or role in ['king','delegate','competitor','announcer','karthik']:
   co=col('d8d6d5') if role in ['ila','healer'] else gold
   pt=org+(o+[side*.012,-.043,-.087])*S
   sphere('Metal • stud',pt,S*np.array([.028,.023,.028]),co)
   if lady and age>13 or role=='king':
    t=np.linspace(0,2*pi,30);tube('Metal • earring',pt+S*surface(.033*cos(t),.003*t*0,.044*sin(t)-.058),S*.009,co)
    sphere('Metal • drop',pt+[0,0,-S*.108],S*np.array([.019,.016,.028]),co)
 if lady or role in ('karthik','king'):
  r=.011 if role=='child' else .016 if role in ('ila','vishakha') else .019
  sphere('Kumkum • forehead',plane(0.,E+.129,.003),np.array([r,.007,r*1.28])*S,'772525' if role not in ['ila','vishakha','karthik'] else '242332')
def expression():
 # A coloured corneal surface follows the orbital volume. Upper and lower rims
 # converge to the same curved lid on a blink. All poses deform in head space.
 iris=col('99512a') if role!='kalanemi' else col('99a9b0')
 ix=1.06 if age<15 else .98 if age>44 else 1
 for sign in [-1,1]:
  upper=.055*op;lower=.037*op
  def orbit(t):
   x=W*(.166+t*.549)*ix
   m=E+tilt*(t-.47)*.74
   return sign*x,m,np.maximum(sin(np.clip(t,0,1)*pi),0)**(.66 if age<13 else .82)
  u,v=grid(39,85,False);x,m,a=orbit(u)
  z=m+a*(v*(upper+lower)-lower)
  v0=plane(x,z,.0055+.011*a*sin(pi*v))
  dx=(u-.477)*.549*W;dz=z-E-.007*op
  R=.054*op**.66;dist=np.hypot(dx,dz)/R
  c=paint('fff5df',x.shape)*(1-.155*v[...,None]**3)
  amber=paint(iris,x.shape)*(.45+.89*sm(.4,-.92,dz/R))[...,None]
  amber=mix(amber,col('231520'),sm(.735,1,dist)[...,None]);amber=mix(amber,col('170e17'),sm(.55,.42,dist)[...,None])
  amber+=np.array([.38,.29,.055])*gauss((dist-.684)/.115)[...,None]*sm(-.28,-.76,dz/R)[...,None]
  c=mix(c,amber,sm(1.045,.914,dist)[...,None])
  for xx,zz,rad in [(-.36,.36,.255),(.33,-.48,.119)]:
   c=mix(c,col('fffef6'),sm(rad+.068,rad-.056,np.hypot(sign*dx/R-xx,dz/R-zz))[...,None])
  eye=cloth('Gaze '+str(sign)+' • cornea iris pupil',v0,c,False,'head',0)
  pose(eye,'Blink',plane(x,m-a*.018+v*.00025,-.002),blink)
  for side in [1,-1]:
   u,v=grid(6,64,False);t=u*(1.074 if side==1 and lady else 1.012)
   x,m,a=orbit(t);b=sm(.0,.18,t)*sm(1.075,.90,t)
   z=m+a*(upper if side==1 else -lower)
   thick=(.021 if lady else .017) if side==1 else .0075
   lash=(thick*(.49+.58*t)*b+.001)*(v-.24)*side
   wing=np.maximum(t-1,0)*(.36 if lady else .09)
   ob=cloth('Lash • '+str(sign)+' '+str(side),plane(x,z+lash+wing,.0085),ink if side==1 else ink+.035,False,'head',0)
   pose(ob,'Blink',plane(x,m-.018*a+lash+wing,.0085),blink)
  t=np.linspace(.08,.93,32);x,m,a=orbit(t)
  line('Lid • fold',x,m+.048+upper*.70*a,.0038*sin(pi*t),skin*.56)
  u,v=grid(7,47,False);x=sign*W*(.132+.674*u)
  z=E+.086+pitch*.83*(u-.33)+.029*sin(pi*u)-.013*sm(.65,1,u)
  thick=(.027 if lady else .042 if age>14 else .030)*(.79+.25*sin(pi*u))*sm(1.03,.56,u)*sm(-.04,.07,u)
  z+=(v-.4)*thick
  c=col('aaa197') if age>60 and not role=='gatekeeper' else col('2b1b19') if age<56 else col('433534')
  brow=cloth('Brow • '+str(sign),plane(x,z,.006),c,False,'head',0)
  pose(brow,'Brow lift',plane(x,z+.044*(1-u*.32),.007),[(1,0),(14,.12),(24,.88 if sign==1 else .57),(41,.06),(63,.34),(92,0),(120,0)])
  t=np.linspace(0,1,28)
  line('Skin • alar contour',sign*(.023+t*.043)*noseval**.45,NT-.025+.009*sin(t*pi)-.005*t,.0065*sin(pi*t)**.65,skin*.35)
  if age>=39:
   line('Face • lower orbit',sign*W*(.30+.356*t),E-.073-.011*sin(t*pi)+.018*t,.0035*sin(pi*t),skin*.69)
   if age>=50:
    for j in range(2):line('Face • eye corner',sign*W*(.676+t*.155),E-.012-j*.022+(.012-j*.036)*t,.0037*sin(pi*t),skin*.59)
    line('Face • laugh crease',sign*(.071+.072*t+.016*sin(pi*t)),NT-.01-.13*t,.0043*sin(pi*t),skin*.64)
  if role in ['delegate','announcer','wind_master','attendant']:
   line('Kumkum • pale tilak',sign*.027*t**.5,E+.136+.096*t,.0065+.002*t,'f9dfb6')
 if age>=50:
  for i in range(2):
   t=np.linspace(-1,1,35);line('Face • forehead',t*(.149+.037*i),E+.213+i*.041+.013*t*t,.0038*(1-t**2),skin*.70)
 t=np.linspace(-1,1,27);line('Face • nasal tip',t*.019,NT+.013+.003*t,.005*(1-t*t),mix(skin,col('ffe3b3'),.69))
 # Moving lip seam, teeth, and lower plane with coarticulated jaw movement.
 u,v=grid(18,58,False);t=2*u-1
 span=.117*(1+max(0,smile)*.23)*(1 if age>=14 else .93)
 x=span*t;curve=M+.047*smile*t*t+.004*gauss((abs(t)-.22)/.25)
 shape=(1-t*t)**.78
 gap=.009+.031*max(0,smile-.42)
 z=curve+gap*(v-.57)*shape
 cc=paint('37151a',t.shape)
 cc+=gauss((v-.22)/.137)[...,None]*np.array([.26,.091,.06])
 if smile>.46:cc=mix(cc,col('fff0d7'),(sm(.5,.66,v)*sm(.98,.87,v)*sm(.84,.65,abs(t)))[...,None])
 ob=cloth('Expression • lip seam',plane(x,z,.008),cc,False,'head',0)
 p=plane(x,curve+.083*(v-.83)*shape,.011);p[:,:,1]-=.014*S*shape
 pose(ob,'Speak',p,speak)
 for sign in [-1,1]:
  z=curve+((.015 if sign==1 else .023)*v+gap*.38)*shape*sign
  c=skin*(np.array([.77,.53,.63]) if sign==1 else np.array([1.09,.88,.98]))
  if not lady:c=mix(c,skin,.53)
  ob=cloth('Lips • upper' if sign==1 else 'Lips • lower',plane(x,z,.006),c,False,'head',0)
  posed=plane(x,z+(.010 if sign==1 else -.066)*shape,.009)
  posed[:,:,1]-=.012*S*shape;pose(ob,'Speak',posed,speak)
 if lady:
  line('Lips • light',t[0]*.042,M-.016+0*t[0],.003*(1-t[0]**2),skin*1.3,.009)
def beard():
 pale=col('dbd0bd');dark=col('261c1e')
 color=pale if age>60 or role in ['gatekeeper','delegate'] else dark
 if role in 'king elder tata villager wind_master devadatta boatman spy traveller'.split():
  u,v=grid(37,128,False);a=(u-.5)*2.855
  high=.102+.275*(abs(a)/1.428)**1.91+.022*cos(7*a)
  if role in ('villager','tata','traveller'):high+=.032
  extra={'king':.069,'elder':.254,'tata':.034,'wind_master':.06,'devadatta':.062,'boatman':.042,'spy':.055}.get(role,0.)
  base=.014+.124*(abs(a)/1.428)**2
  z=mix(base,high,v);w,y,d=dims(z)
  thick=extra*(1-v)**2
  x=(w+thick*.78+.007)*sin(a)
  p=surface(x,y-(d+.012+thick)*cos(a)**.802,z-thick)
  p[:,:,1]-=(.014+thick*.18)*gauss(a/.57)
  p[:,:,1]+=.036*(1-v)**2
  p[:,:,1]-=.019*gauss(a/.38)*sm(.1,.8,v)
  if role=='elder':
   p[:,:,0]=mix(.238*sin(a),p[:,:,0],sm(0,.80,v))
   p[:,:,1]=mix(-.37+.14*abs(sin(a))-.05*cos(a),p[:,:,1],sm(.08,.85,v))
  if role=='spy':
   p[:,:,1]+=.018*sm(.22,.55,abs(a))
  p[:,:,2]+=.009*gauss((abs(a)-.15)/.22)*(1-v)+.003*sin(59*a)
  C=paint(color,z.shape)
  if role in ('king','wind_master','villager'):C=mix(C,pale,(sm(.71,1.15,abs(a))*.58+.25*(1-v))[...,None])
  if role in ('tata','traveller','villager'):C=mix(C,skin,.51 if role!='tata' else .23)
  C*=(.99+.07*cos(a*85)+.09*cos(a*29))[...,None]
  cloth('Beard • cut jaw and sideburns',org+S*p,C,False,'head',.00048)
 if role not in 'king elder tata villager wind_master devadatta boatman spy traveller scribe guru announcer gatekeeper guard family_b delegate dronavarma'.split():return
 fine=role in ('spy','scribe','announcer','traveller','wind_master','boatman')
 for sig in [-1,1]:
  t=np.linspace(0,1,47);k=role in ['king','guard','family_b','villager','announcer','delegate','dronavarma']
  x=sig*(.008+(.205 if k else .152)*t);z=M+.055+.010*sin(t*2*pi)-.035*t+(.057 if k else -.013)*t**5
  if role=='elder':z+=.008
  r=(.025 if fine else .044)*(.19+.75*sin(t*pi)**.74+.392*(1-t))
  tube('Moustache • swept',plane(x,z,.013),r*S,color,ratio=.69)
  if role in ['devadatta','boatman','tata','king','elder']:
   line('Beard • cheek return',sig*(.129+.02*sin(t*pi*.65)),M+.048-.145*t,(.011+.015*sin(t*pi)),color,.014)
  tube('Moustache • upper edge',plane(x,z+.49*r,.013+r*.58),S*r*.13,color*1.27)
for srcfile in ['groom','outfit','complete']:
 path=root/'src'/(srcfile+'.py')
 if path.exists():exec(compile(path.read_text(),str(path),'exec'))
