import bpy, math, random, json, hashlib
from pathlib import Path
from collections import defaultdict
from mathutils import Vector
import numpy as np
D=Path(__file__).parent/'data'; O=Path(__file__).parent/'output'; O.mkdir(exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
verts=[]; groups=defaultdict(list); g=''
for line in (D/'base.obj').read_text().splitlines():
 p=line.split()
 if not p: continue
 if p[0]=='v':verts.append(tuple(map(float,p[1:4])))
 elif p[0]=='g':g=p[1]
 elif p[0]=='f':groups[g].append([int(x.split('/')[0])-1 for x in p[1:]])
v=np.array(verts,float)
morphs={'asian-male-young.target':.58,'caucasian-male-young.target':.42,'universal-male-young-maxmuscle-averageweight.target':.57,'universal-male-young-averagemuscle-averageweight.target':.43}
for fn,w in morphs.items():
 for l in (D/fn).read_text().splitlines():
  p=l.split()
  if len(p)==4 and p[0].isdigit():v[int(p[0])]+=w*np.array([float(x) for x in p[1:]])
bodyids=sorted(set(i for f in groups['body'] for i in f)); vb=v[bodyids];lo,hi=vb[:,1].min(),vb[:,1].max(); k=1.79/(hi-lo)
xyz=np.column_stack([v[:,0]*k,-v[:,2]*k,(v[:,1]-lo)*k])
def mat(name,c,rough=.55):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=rough;return m
skin=mat('Shiva warm deep brown skin',(.29,.105,.047)); saffron=mat('Saffron handloom',(.80,.239,.018)); dhoti=mat('Terracotta weave',(.25,.064,.028)); gold=mat('Ochre gold border',(.8,.43,.06),.32); hair=mat('Black hair',(.018,.011,.009)); white=mat('Warm sclera',(.78,.72,.64)); iris=mat('Umber iris',(.044,.013,.008)); red=mat('Vermilion tilak',(.6,.022,.013)); lip=mat('Muted lip',(.22,.065,.039))
def mesh(name,verts,faces,material):
 m=bpy.data.meshes.new(name);m.from_pydata([tuple(x) for x in verts],[],faces);m.update(); ob=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(ob);m.materials.append(material)
 for p in m.polygons:p.use_smooth=True
 return ob
def part(name,faces,material,transform=None):
 ids=sorted(set(i for f in faces for i in f)); ix={i:j for j,i in enumerate(ids)}
 coords=[xyz[i] if transform is None else transform(xyz[i].copy()) for i in ids]
 return mesh(name,coords,[tuple(ix[i] for i in f) for f in faces],material),ids
body,ids=part('Shiva anatomy CC0',groups['body'],skin)
# Opaque cloth masks ensure coverage even if cloth is removed accidentally. Body surface is editable.
body.data.materials.append(dhoti)
# Use actual hip and torso landmarks
def center(g):return Vector(xyz[list(set(i for f in groups[g] for i in f))].mean(0))
hip=center('joint-pelvis'); knee=center('joint-l-knee'); head=center('joint-head'); neck=center('joint-neck')
waist=hip.z+.11; hem=knee.z+.05
for poly in body.data.polygons:
 c=poly.center
 if hem-.02<c.z<waist+.03 and abs(c.x)<.34:poly.material_index=1
# Sculpt draped dhoti around each leg with frontal pleats and a joined waist band.
def drape(name,zs,cxs,rxs,rys,material,pleat=.08):
 vs=[];fs=[];n=64
 for j,z in enumerate(zs):
  for i in range(n):
   a=2*math.pi*i/n;r=1+pleat*(.7+.3*j/max(1,len(zs)-1))*math.cos(a*12+.25*j)
   vs.append((cxs[j]+rxs[j]*r*math.cos(a),-.015+rys[j]*r*math.sin(a),z))
 for j in range(len(zs)-1):
  for i in range(n):a=j*n+i;b=j*n+(i+1)%n;fs.append((a,b,b+n,a+n))
 ob=mesh(name,vs,fs,material);sub=ob.modifiers.new('woven cloth smoothing','SUBSURF');sub.levels=1;sub.render_levels=1
 sol=ob.modifiers.new('cloth thickness','SOLIDIFY');sol.thickness=.004;return ob
# derive actual cross-section widths from morph body
hips=xyz[bodyids]; zone=hips[(hips[:,2]>waist-.065)&(hips[:,2]<waist+.02)&(abs(hips[:,0])<.29)]
rx=max(abs(zone[:,0]))+.016; ry=max(abs(zone[:,1]+.015))+.016
# One contiguous pleated wrap. It is sized from each actual leg cross-section,
# so there is no disconnected cuff seam or visible penetrating thigh.
zs=sorted([hem,hem+.018,(waist+hem)*.5,waist-.16,waist-.08,waist,waist+.018])
rxlist=[];rylist=[]
for z in zs:
 q=hips[(abs(hips[:,2]-z)<.035)&(abs(hips[:,0])<.40)]
 if len(q)==0:rxlist.append(rx);rylist.append(ry);continue
 rxlist.append(max(abs(q[:,0]))+.025);rylist.append(max(abs(q[:,1]+.015))+.025)
waistob=drape('Continuous pleated dhoti',zs,[0]*len(zs),rxlist,rylist,dhoti,.032)
drape('Dhoti continuous border',[hem,hem+.025],[0,0],[rxlist[0]+.002,rxlist[1]+.002],[rylist[0]+.004,rylist[1]+.004],gold,.032)
drape('Sash belt',[waist+.015,waist+.045],[0,0],[rx*.94]*2,[ry*.96]*2,saffron,.028)
# Pleated front tuck extends from waistband, hiding the lower wrap join.
vs=[]; fs=[]
for j,z in enumerate([waist-.008,waist-.05,waist-.15,(waist+hem)/2,hem+.01]):
 for i in range(19):
  t=i/18-.5
  vs.append((t*rx*(.95+.36*j/4),-ry- .018-.013*math.cos(t*math.pi*10)*(1-j*.10),z))
for j in range(4):
 for i in range(18):
  k=j*19+i;fs.append((k,k+1,k+20,k+19))
tuck=mesh('Pleated dhoti front tuck',vs,fs,dhoti)
su=tuck.modifiers.new('Folds smooth','SUBSURF');su.levels=1;su.render_levels=1
so=tuck.modifiers.new('Cloth thickness','SOLIDIFY');so.thickness=.006
# Angavastram thick cloth follows shoulder/chest in a closed draping path, broad and folded.
shoulder=center('joint-l-shoulder'); chest=neck.z-.19
vs=[];fs=[];n=12
path=[(rx*.88,-ry*.79,waist+.035),(.08,-.185,chest-.02),(-.035,-.17,chest+.105),(-abs(shoulder.x)*.76,-.075,shoulder.z+.025),(-abs(shoulder.x)*.75,.045,shoulder.z+.040),(-.07,.14,chest+.04),(.10,.12,waist+.13)]
for j,pt in enumerate(path):
 for i in range(n):
  t=i/(n-1)-.5;vs.append((pt[0]+t*.11,pt[1]-.013*math.cos(t*math.pi*5),pt[2]-t*.04))
for j in range(len(path)-1):
 for i in range(n-1):a=j*n+i;fs.append((a,a+1,a+n+1,a+n))
sash=mesh('Saffron angavastram',vs,fs,saffron);su=sash.modifiers.new('drape smooth','SUBSURF');su.levels=2;su.render_levels=2;so=sash.modifiers.new('woven thickness','SOLIDIFY');so.thickness=.009
# Eyeball topology from the same licensed mesh, with separate iris disks in front.
def sphere(name,loc,sc,ma):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=loc);o=bpy.context.object;o.name=name;o.scale=sc;o.data.materials.append(ma)
 for p in o.data.polygons:p.use_smooth=True
 return o
for side in ['l','r']:
 eye,ei=part('Sclera '+side,groups['helper-'+side+'-eye'],white)
 c=np.array([xyz[i] for i in ei]).mean(0);e=np.array([xyz[i] for i in ei]);r=(e[:,1].max()-e[:,1].min())*.5
 sphere('Iris '+side,(c[0],e[:,1].min()-.0008,c[2]),(.0075,.0034,.0075),iris)
# short curled, cropped sculpted hair, coverage from actual mesh region.
top=float(xyz[bodyids,2].max())
hd=xyz[bodyids];hzone=hd[hd[:,2]>top-.14];hcx=0;hy=(hzone[:,1].min()+hzone[:,1].max())*.5
hrx=max(abs(hzone[:,0]))*.95;hry=(hzone[:,1].max()-hzone[:,1].min())*.49
sphere('Hair cap',(0,hy,top-.051),(hrx*.965,hry*.99,.057),hair)
random.seed(25)
for j in range(7):
 th=math.pi*(j+.5)/14
 for i in range(13 if j<3 else 16):
  a=math.tau*i/(13 if j<3 else 16)+j*.39
  x=hrx*math.sin(th)*math.cos(a);y=hy+hry*math.sin(th)*math.sin(a);z=top-.040+.063*math.cos(th)
  r=.010+random.random()*.004
  sphere('Sculpted curl %02d-%02d'%(j,i),(x,y,z),(r*1.17,r*.82,r*.64),hair)
# narrow brow strokes on face, approximated from eye helper center.
for side in ['l','r']:
 c=center('helper-'+side+'-eye');sgn=1 if c.x>0 else -1
 curve=bpy.data.curves.new('Brow arc '+side,'CURVE');curve.dimensions='3D';curve.bevel_depth=.0026;curve.bevel_resolution=3;sp=curve.splines.new('POLY');sp.points.add(8)
 for i,pt in enumerate(sp.points):
  t=i/8;x=c.x+sgn*(t-.5)*.041;z=c.z+.022+.006*math.sin(math.pi*t)-.003*t
  close=hd[(abs(hd[:,0]-x)<.008)&(abs(hd[:,2]-z)<.008)]
  y=float(close[:,1].min())-.0018 if len(close) else c.y-.019
  pt.co=(x,y,z,1);pt.radius=.5+.5*math.sin(math.pi*t)
 o=bpy.data.objects.new('Brow '+side,curve);scene=bpy.context.scene;scene.collection.objects.link(o);curve.materials.append(hair)
# Tilak and ear studs
fc=hd[(hd[:,2]>top-.104)&(hd[:,2]<top-.074)&(abs(hd[:,0])<.022)]
fy=fc[:,1].min() if len(fc) else hy-hry
sphere('Vermilion tilak',(0,fy-.002,top-.09),(.004,.0025,.017),red)
for side in [-1,1]:sphere('Gold stud',(side*hrx*.96,hy+.008,top-.153),(.007,.006,.007),gold)
# Real independent bone structure and automatic mesh binding, optional if official weights file missing.
armd=bpy.data.armatures.new('Shiva independent skeleton');arm=bpy.data.objects.new('Shiva Rig',armd);bpy.context.collection.objects.link(arm);bpy.context.view_layer.objects.active=arm;arm.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
def bon(n,h,t,parent=None):
 b=armd.edit_bones.new(n);b.head=h;b.tail=t
 if parent:b.parent=armd.edit_bones[parent]
 return b
pel=hip;sp=Vector((0,hip.y,hip.z+.24));ch=Vector((0,neck.y,neck.z-.10))
bon('Pelvis',pel,sp);bon('Spine',sp,ch,'Pelvis');bon('Chest',ch,neck,'Spine');bon('Neck',neck,head,'Chest');bon('Head',head,Vector((0,head.y,top)),'Neck')
for side in ('l','r'):
 P=side.upper();sh=center('joint-'+side+'-shoulder');el=center('joint-'+side+'-elbow');wr=center('joint-'+side+'-hand');hp=center('joint-'+side+'-upper-leg');kn=center('joint-'+side+'-knee');an=center('joint-'+side+'-ankle')
 bon(P+'Shoulder',neck,sh,'Chest');bon(P+'UpperArm',sh,el,P+'Shoulder');bon(P+'Forearm',el,wr,P+'UpperArm')
 hand=center('joint-'+side+'-hand-2');bon(P+'Hand',wr,hand,P+'Forearm')
 for d in range(1,6):
  for j in range(1,4):
   n=f'{P}Finger{d}_{j}';h=center(f'joint-{side}-finger-{d}-{j}');t=center(f'joint-{side}-finger-{d}-{j+1}');bon(n,h,t,P+'Hand' if j==1 else f'{P}Finger{d}_{j-1}')
 bon(P+'Thigh',hp,kn,'Pelvis');bon(P+'Shin',kn,an,P+'Thigh');bon(P+'Foot',an,center('joint-'+side+'-foot-2'),P+'Shin')
bpy.ops.object.mode_set(mode='OBJECT')
# Distance-to-segment weights; this is an actual deform modifier, not an approved production skin.
bones=list(armd.bones)
def distance(p,b):
 a=b.head_local;t=b.tail_local-a;f=max(0,min(1,(p-a).dot(t)/max(1e-9,t.length_squared)));return (p-(a+t*f)).length
for obj in [body]:
 gs={b.name:obj.vertex_groups.new(name=b.name) for b in bones}
 for i,p in enumerate(obj.data.vertices):
  ds=sorted((distance(p.co,b),b.name) for b in bones)[:3];w=[1/(d+.015)**4 for d,n in ds];total=sum(w)
  for (_,n),x in zip(ds,w):gs[n].add([i],x/total,'REPLACE')
 mod=obj.modifiers.new('Actual independent skin binding','ARMATURE');mod.object=arm;obj.parent=arm
# Head accessories rigid bind to head; wrap clothing rest asset not animated/skin approved.
for obj in list(bpy.context.scene.objects):
 if obj.type=='MESH' and obj!=body and any(x in obj.name for x in ['Sclera','Iris','Hair','curl','Brow','tilak','stud']):
  mw=obj.matrix_world.copy();obj.parent=arm;obj.parent_type='BONE';obj.parent_bone='Head';obj.matrix_world=mw
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=20;scene.cycles.use_denoising=False;scene.render.threads_mode='FIXED';scene.render.threads=2
scene.world.color=(.12,.12,.12);scene.render.resolution_x=640;scene.render.resolution_y=800;scene.render.resolution_percentage=100
scene.view_settings.view_transform='AgX'
def aim(obj,pt):obj.rotation_euler=(Vector(pt)-obj.location).to_track_quat('-Z','Y').to_euler()
for name,loc,energy,size in [('Key',(2,-3,3.2),350,3),('Fill',(-2,-2,1.7),130,3),('Rim',(.2,2,2.7),280,2)]:
 d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.size=size;o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=loc;aim(o,(0,0,1))
cd=bpy.data.cameras.new('Model review');cam=bpy.data.objects.new('Model review',cd);scene.collection.objects.link(cam);scene.camera=cam;cd.type='ORTHO';cd.ortho_scale=2.10
# Camera position is set before save, so opening the native scene is immediately usable.
cam.location=(2.3,-3.3,.91);aim(cam,(0,0,.91))
bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get()
before=np.array([tuple(x.co) for x in body.evaluated_get(deps).data.vertices])
arm.pose.bones['LForearm'].rotation_mode='XYZ';arm.pose.bones['LForearm'].rotation_euler.x=.21
bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
after=np.array([tuple(x.co) for x in body.evaluated_get(deps).data.vertices])
moved=np.linalg.norm(after-before,axis=1)
assert moved.max()>.005 and np.isfinite(after).all()
arm.pose.bones['LForearm'].rotation_euler.x=0
bpy.context.view_layer.update()
(O/'rig_qa.json').write_text(json.dumps({'bones':len(armd.bones),'body_vertices':len(body.data.vertices),'body_faces':len(body.data.polygons),'pose_test':'LForearm 0.21 rad, local coordinates of evaluated surface','moved_vertices':int((moved>.0001).sum()),'largest_movement_m':float(moved.max()),'garment_binding':'not performed; static draft only','identity_approved':False},indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(O/'Shiva_Draft.blend'))
for name,ang in [('front',0),('threequarter',35),('side',90),('back',180)]:
 a=math.radians(ang);cam.location=(4*math.sin(a),-4*math.cos(a),.91);aim(cam,(0,0,.91));scene.render.filepath=str(O/f'{name}.png');bpy.ops.render.render(write_still=True)
cd.ortho_scale=.43;cam.location=(0,-3,1.64);aim(cam,(0,0,1.64));scene.render.filepath=str(O/'face.png');bpy.ops.render.render(write_still=True)
print('SHIVA_QA',len(body.data.vertices),len(body.data.polygons),len(armd.bones),1.79)
