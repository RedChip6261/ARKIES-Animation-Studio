import bpy, math, json, numpy as np
from mathutils import Vector, Quaternion
from pathlib import Path
from collections import defaultdict
P=Path(__file__).parent
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
raw=[]; groups=defaultdict(list); g='body'
for line in open(P/'base.obj'):
 if line.startswith('v '): raw.append(list(map(float,line.split()[1:])))
 elif line.startswith('g '):g=line.split()[1]
 elif line.startswith('f '):groups[g].append(tuple(int(a.split('/')[0])-1 for a in line.split()[1:]))
v=np.array(raw)
for fn,weight in [('asian-male-old.target',1),('universal-male-old-minmuscle-minweight.target',.55)]:
 for l in open(P/fn):
  if l.strip() and l[0]!='#':
   i,*d=l.split();v[int(i)]+=np.array(list(map(float,d)))*weight
bodyids=sorted({i for f in groups['body'] for i in f}); lo=v[bodyids,1].min(); hi=v[bodyids,1].max(); scale=1.63/(hi-lo)
# Slight elderly stoop, grounded legs; top remains anatomically continuous.
t=np.clip((v[:,1]-0.3)/6.5,0,1);v[:,2]+=.75*t*t
v=np.stack([v[:,0]*scale,-v[:,2]*scale,(v[:,1]-lo)*scale],axis=1)
joints={k.removeprefix('joint-'):Vector(v[sorted({i for f in fs for i in f})].mean(0)) for k,fs in groups.items() if k.startswith('joint-')}
def mat(name,color,rough=.65):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Roughness'].default_value=rough;return m
skin=mat('Warm aged brown skin',(.27,.125,.062)); ivory=mat('Aged ivory cotton',(.55,.45,.30)); slate=mat('Faded slate woven cotton',(.09,.15,.18)); patch=mat('Rusted fabric patch',(.20,.105,.05)); hair=mat('Silver white hair',(.63,.61,.55)); iris=mat('Dark brown iris',(.055,.024,.012)); sclera=mat('Muted eye whites',(.58,.49,.37)); gold=mat('Weathered brass',(.32,.20,.055),.35)
def mesh(name,verts,faces,material):
 m=bpy.data.meshes.new(name);m.from_pydata(verts,[],faces);m.update();o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o);o.data.materials.append(material)
 for p in m.polygons:p.use_smooth=True
 return o
def subset(name,faces,material,offset=0):
 ids=sorted({i for f in faces for i in f}); idx={i:k for k,i in enumerate(ids)};vs=v[ids].copy(); center=np.array([0,-.02,0])
 if offset:
  for k,pt in enumerate(vs):
   d=pt-center; d[2]=0;vs[k]+=d/max(np.linalg.norm(d),1e-6)*offset
 return mesh(name,vs,[[idx[i] for i in f] for f in faces],material),ids
body,ids=subset('Tata continuous aged anatomy',groups['body'],skin)
# use genuine eye helper geometry, add irises positioned at front of each eye
def sphere(name,center,sc,material):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,location=center);o=bpy.context.object;o.name=name;o.scale=sc;o.data.materials.append(material);return o
for side in ('l','r'):
 o,eids=subset(side+' eyeball',groups['helper-'+side+'-eye'],sclera);vs=v[eids];cx=vs.mean(0);front=vs[:,1].min();sphere(side+' iris',(cx[0],front-.0008,cx[2]),(.005,.0016,.005),iris)
# torso shell from actual body, radial offset around central area. Keep fully clothed.
facecent=lambda f:v[list(f)].mean(0)
upperfaces=[f for f in groups['body'] if .91<facecent(f)[2]<1.35 and abs(facecent(f)[0])<.181]
shirt,_=subset('Worn fitted tunic under shoulder cloth',upperfaces,slate,.009)
# dhoti fabric with layered asymmetric pleated rings
def rings(name,zs,width,depth,material,fold=0.01,phase=0):
 verts=[];f=[];n=64
 for j,z in enumerate(zs):
  for k in range(n):
   t=k*2*math.pi/n;pleat=fold*math.cos(12*t+phase+j*.2)
   verts.append(((width[j]+pleat)*math.cos(t),-.045+(depth[j]+pleat)*math.sin(t),z+.005*math.sin(t*3+phase)))
 for j in range(len(zs)-1):
  for k in range(n):f.append((j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k))
 o=mesh(name,verts,f,material);sol=o.modifiers.new('fabric thickness','SOLIDIFY');sol.thickness=.002;return o
cloth=rings('Ivory patched dhoti', [.21,.33,.51,.72,.87,.92],[.220,.218,.213,.192,.158,.147],[.105,.112,.128,.134,.13,.118],ivory,.012)
rings('Folded waist band',[.865,.91,.959],[.171,.165,.151],[.137,.132,.119],slate,.004)
# draped diagonal woven shoulder mantle front, rear and hem edging.
def drape(name,pts,width,material):
 vs=[];fs=[]
 for i,p in enumerate(pts):
  for k in range(11):
   t=k/10-.5;vs.append((p[0]+t*width,p[1]-.008*math.cos(t*math.pi*4),p[2]+.012*math.sin(t*math.pi)))
 for i in range(len(pts)-1):
  for k in range(10):a=i*11+k;fs.append((a,a+1,a+12,a+11))
 o=mesh(name,vs,fs,material);mod=o.modifiers.new('cotton thickness','SOLIDIFY');mod.thickness=.004;return o
shoulder=[(-.105,-.14,.94),(-.085,-.165,1.045),(-.055,-.173,1.17),(.015,-.167,1.28),(.095,-.115,1.36),(.116,-.045,1.38),(.105,.035,1.35),(.090,.074,1.23),(.055,.078,1.12)]
drape('Slate mantle',shoulder,.13,slate)
for s in [-1,1]:drape('Ivory selvage '+str(s),[(x+s*.065,y-.004,z) for x,y,z in shoulder],.009,ivory)
drape('Dhoti hand sewn visible patch',[(-.075,-.169,.40),(-.07,-.17,.48),(-.065,-.17,.54)],.07,patch)
# scalp from original cranial surface: cap follows old-male topology, not a floating sphere.
headtop=v[bodyids,2].max(); scalpfaces=[f for f in groups['body'] if facecent(f)[2]>headtop-.052 or (facecent(f)[2]>headtop-.117 and facecent(f)[1]>-.085 and abs(facecent(f)[0])<.09)]
scalp,_=subset('Tata silver cropped scalp',scalpfaces,hair,.004)
sphere('Bound silver knot',(0,.015,headtop-.035),(.041,.043,.037),hair)
# hair strands, beard wisps and brows: bevelled poly splines following lower face
def strand(name,pts,r,material):
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=2;sp=c.splines.new('POLY');sp.points.add(len(pts)-1)
 for p,xyz in zip(sp.points,pts): p.co=(*xyz,1)
 o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);o.data.materials.append(material);return o
chin=headtop-.205
# derive forward face depth around lower jaw via original mesh local band.
for k in range(15):
 x=(k-7)*.0036; sample=v[bodyids]; sel=sample[(np.abs(sample[:,0]-x)<.006)&(np.abs(sample[:,2]-(chin+.028))<.025)]
 if len(sel):
  y=float(sel[:,1].min())-.003;strand('White beard wisp %02d'%k,[(x,y,chin+.018),(x*.8,y-.009,chin-.004),(x*.43,y-.001,chin-.017- .009*math.cos(k*.9))],.0011,hair)
for side in [-1,1]:
 e=joints['l-eye' if side>0 else 'r-eye'];strand('White brow '+str(side),[(e.x-side*.015,e.y-.022,e.z+.015),(e.x,e.y-.027,e.z+.019),(e.x+side*.016,e.y-.019,e.z+.016)],.0024,hair)
# modest elderly eyelid creases; no facial morph claims.
# armature built from source joint helpers, deform weights restricted regions.
a=bpy.data.armatures.new('Tata draft rig'); rig=bpy.data.objects.new('Tata skeleton',a);bpy.context.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
spec=[('Pelvis','pelvis','spine-4',None),('Spine','spine-4','spine-2','Pelvis'),('Chest','spine-2','neck','Spine'),('Neck','neck','head','Chest'),('Head','head','head-2','Neck')]
for side,pref in [('L','l'),('R','r')]:
 spec +=[(side+' Shoulder',pref+'-shoulder',pref+'-elbow','Chest'),(side+' Forearm',pref+'-elbow',pref+'-hand',side+' Shoulder'),(side+' Hand',pref+'-hand',pref+'-hand-3',side+' Forearm'),(side+' Thigh',pref+'-upper-leg',pref+'-knee','Pelvis'),(side+' Shin',pref+'-knee',pref+'-ankle',side+' Thigh'),(side+' Foot',pref+'-ankle',pref+'-foot-1',side+' Shin')]
for name,h,t,pa in spec:
 b=a.edit_bones.new(name);b.head=joints[h];b.tail=joints[t]
 if pa:b.parent=a.edit_bones[pa]
bpy.ops.object.mode_set(mode='OBJECT')
# Bind main body with explicit anatomical limb classification and nearest two segment weights.
segments={n:(joints[h],joints[t]) for n,h,t,p in spec}
vg={n:body.vertex_groups.new(name=n) for n in segments}
def dist(p,seg):
 A,B=seg;D=B-A;t=max(0,min(1,(p-A).dot(D)/D.length_squared));return (p-A-D*t).length
for k,i in enumerate(ids):
 p=Vector(v[i]);x,y,z=p
 if z>1.39:choices=['Head','Neck']
 elif z>.87 and abs(x)>.19:choices=[('L' if x>0 else 'R')+' '+n for n in ['Shoulder','Forearm','Hand']]
 elif z<.83:choices=[('L' if x>0 else 'R')+' '+n for n in ['Thigh','Shin','Foot']]+['Pelvis']
 else:choices=['Pelvis','Spine','Chest','Neck']
 ds=sorted((dist(p,segments[n]),n) for n in choices)[:2]; ww=[1/(d+.009)**4 for d,n in ds];tot=sum(ww)
 for (_,n),w in zip(ds,ww):vg[n].add([k],w/tot,'REPLACE')
mo=body.modifiers.new('Rest-pose skin binding draft','ARMATURE');mo.object=rig;body.parent=rig
for side,sign in [('L',1),('R',-1)]:
 pb=rig.pose.bones[side+' Shoulder']; q=pb.bone.matrix_local.to_quaternion();pb.rotation_mode='QUATERNION';pb.rotation_quaternion=q.inverted() @ Quaternion((0,1,0), math.radians(sign*23)) @ q
bpy.context.view_layer.update()
# clothing static proof, no motion approval. Add a subtle shoulder arm rest pose via rotation around global Y; avoid tunic deform gaps in this still.
# camera frontal/three-quarter, warm neutral lighting.
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=False;s.render.resolution_x=480;s.render.resolution_y=600;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
s.world.color=(.25,.25,.25)
floor=mesh('Proof floor',[(-10,-10,0),(10,-10,0),(10,10,0),(-10,10,0)],[(0,1,2,3)],mat('Neutral floor',(.13,.16,.19)))
def aim(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
for name,xyz,power,size,col in [('Key',(-2,-3,4),420,4,(1,.85,.72)),('Fill',(2,-1,2),180,3,(.74,.82,1)),('Rim',(1,2,3),250,3,(1,.88,.72))]:
 l=bpy.data.lights.new(name,'AREA');l.energy=power;l.shape='DISK';l.size=size;l.color=col;o=bpy.data.objects.new(name,l);bpy.context.collection.objects.link(o);o.location=xyz;aim(o,(0,0,1))
c=bpy.data.cameras.new('Camera');cam=bpy.data.objects.new('Camera',c);bpy.context.collection.objects.link(cam);s.camera=cam;c.type='ORTHO';c.ortho_scale=2.02
for name,loc in [('front',(0,-4,1.0)),('threequarter',(2,-3.6,1.1))]:
 cam.location=loc;aim(cam,(0,-.04,.83));s.render.filepath=str(P/(name+'.png'));bpy.ops.render.render(write_still=True)
cam.location=(1,-3.5,1.65);aim(cam,(0,-.08,1.49));c.ortho_scale=.48;s.render.filepath=str(P/'face.png');bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(P/'Tata_Draft.blend'))
(P/'receipt.json').write_text(json.dumps({'body_vertices':len(body.data.vertices),'body_faces':len(body.data.polygons),'rig_bones':len(a.bones),'weighted_vertices':sum(bool(x.groups) for x in body.data.vertices),'source':'MakeHuman a8bc2d54 CC0 body + asian-male-old + universal-male-old-minmuscle-minweight','height_m':1.63,'state':'draft; no cloth binding/motion QA'},indent=2))
