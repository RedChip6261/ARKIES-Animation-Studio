import bpy,math,json,numpy as np
from pathlib import Path
from mathutils import Vector,kdtree
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;s=bpy.context.scene
body=bpy.data.objects['Lakshmi unique elderly female body'];keys=body.data.shape_keys.key_blocks;base=keys['Basis']
tender=body.shape_key_add(name='Tender listening • connected brow lip corners',from_mix=False);aperture=body.shape_key_add(name='Connected upper lid aperture • anatomical rim',from_mix=False)
def g(v,c,w):return math.exp(-((v-c)/w)**2)
for i,v in enumerate(base.data):
 x,y,z=v.co;ax=abs(x);front=max(0,min(1,(-y-.084)/.025))
 lip=g(ax,.037,.013)*g(z,1.361,.013)*front if ax>.019 else 0
 brow=g(ax,.019,.018)*g(z,1.458,.016)*front
 cheek=g(ax,.052,.021)*g(z,1.403,.025)*front
 tender.data[i].co=v.co+Vector((0,-.0010*cheek,.0038*lip+.0036*brow+.0018*cheek))
 # Upper orbital skin expands into a gentler curved aperture. Smooth connected vertex deformation, not eyeball scaling.
 ex=g(ax,.03063,.020)*front
 up=g(z,1.434,.011)*.0055 if z>=1.430 else 0
 low=-g(z,1.425,.009)*.0019 if z<1.430 else 0
 # smooth zero at center line, where corners meet
 fade=min(1,abs(z-1.430)/.003)
 aperture.data[i].co=v.co+Vector((0,0,(up+low)*ex*fade))
# Existing pupil directions remain measured reciprocal sight; minor tangential size unchanged in this experiment.
kd=kdtree.KDTree(len(base.data))
for i,v in enumerate(base.data):kd.insert(v.co,i)
kd.balance()
brows=[]
lids=[]
for o in bpy.data.objects:
 if o.type!='CURVE' or o.hide_render:continue
 if o.name.startswith(('Lakshmi lower lid','Lakshmi upper lid')):
  lids.append(o);continue
 if o.name.startswith(('Hand-shaped silver brow','Fine lower eye crease')):
  for sp in o.data.splines:
   for p in sp.points:
    q=Vector(p.co[:3]);near=kd.find_n(q,4);ww=[1/max(dd,.0008)**2 for _,_,dd in near];sm=sum(ww);brows.append((o,p,q,p.radius,[(ii,w/sm)for (_,ii,dd),w in zip(near,ww)]))
def tree(mesh,verts):return BVHTree.FromPolygons(verts,[tuple(p.vertices)for p in mesh.polygons])
eye_trees={}
for side in 'lr':
 eye=bpy.data.objects[side+' original eyeball'];eye_trees[side]=tree(eye.data,[v.co.copy()for v in eye.data.vertices])
polys=[tuple(p.vertices)for p in body.data.polygons]
def surface(t,x,z):
 return t.ray_cast(Vector((x,-.25,z)),Vector((0,1,0)),.40)
def eye_vis(bt,et,x,z):
 a,_,_,da=surface(bt,x,z);b,_,_,db=surface(et,x,z)
 return db is not None and (da is None or db<da-.00015)
def aperture_map(bt,et,sign):
 points=[]
 for xi in range(9,55):
  x=sign*xi*.001
  zv=[1.409+i*.0005 for i in range(91)if eye_vis(bt,et,x,1.409+i*.0005)]
  if zv:points.append((x,min(zv),max(zv)))
 return points
def bone_parent_curve_update(o,bt,et):
 sp=o.data.splines[0];coords=[Vector(p.co[:3])for p in sp.points]
 # x is stable; true surface y/z is regenerated from actual visible eye opening sample.
 isupper='upper lid' in o.name
 valid=[];offsets=[]
 for q in coords:
  arr=[1.409+j*.0004 for j in range(113)if eye_vis(bt,et,q.x,1.409+j*.0004)]
  valid.append((min(arr),max(arr))if arr else None)
 for j,(p,q) in enumerate(zip(sp.points,coords)):
  v=valid[j]
  if v:
   z=v[1]+.00015 if isupper else v[0]-.00015
  else:
   choices=[(abs(i-j),i)for i,x in enumerate(valid)if x is not None]
   if choices:
    nearest=min(choices)[1];lo,hi=valid[nearest];z=(lo+hi)/2
   else:z=1.4300
  a,_,_,da=surface(bt,q.x,z);b,_,_,db=surface(et,q.x,z)
  # Actual front surface, 0.35mm offset. No hand-authored depth jump.
  ds=[x for x in (da,db)if x is not None];yy=-.25+min(ds)-.00035
  p.co=(q.x,yy,z,1);p.keyframe_insert(data_path='co',frame=s.frame_current);offsets.append(yy)
 return max(abs(a-b)for a,b in zip(offsets,offsets[1:]))
# Actual legitimate right courtyard return joins existing rear outer masonry at x2.95.
mat=bpy.data.materials['Weathered lime plaster'];bpy.ops.mesh.primitive_cube_add(size=1,location=(2.95,-.12,1.42));wall=bpy.context.object;wall.name='Courtyard connected right return masonry';wall.dimensions=(.263,2.66,2.843);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);wall.data.materials.append(mat)
bevel=wall.modifiers.new('Subtle worn lime edge','BEVEL');bevel.width=.012;bevel.segments=2
# Keep existing original grade exactly, no additional look variant.
s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100;s.cycles.samples=8;s.cycles.use_denoising=False;s.render.use_persistent_data=True;s.render.use_sequencer=False;s.render.image_settings.file_format='PNG'
# Scope: a four-second native source excerpt, original D01 complete cue preserved; never a full episode.
a=body.data.shape_keys.animation_data
if a and a.action:a.action=a.action.copy();a.action.name='Scoped D01 connected face review, original phonemes preserved'
# Cache exact shape vectors; no repeated per-vertex Python geometry assembly.
def keycoords(k):
 a=np.empty(len(k.data)*3,dtype=np.float32);k.data.foreach_get('co',a);return a.reshape((-1,3))
base_np=keycoords(base);delta_np={k.name:keycoords(k)-base_np for k in keys[1:]}
shirt=bpy.data.objects['Lakshmi connected fitted blouse'];sb=shirt.shape_key_add(name='Basis',from_mix=False);sk=shirt.shape_key_add(name='Underarm tailored connected fold relaxation',from_mix=False)
for i,v in enumerate(shirt.data.vertices):
 x,y,z=v.co;w=math.exp(-((x+.130)/.023)**2-((y-.010)/.038)**2-((z-1.109)/.045)**2)
 if x>-.075 or w<.05:w=0
 sk.data[i].co=v.co+v.normal*(.012*w)
sk.value=1.
for o in (s.camera,s.camera.data):
 if o.animation_data and o.animation_data.action:o.animation_data.action=o.animation_data.action.copy()
rows=[]
def ease(x):x=max(0,min(1,x));return x*x*(3-2*x)
for f in range(10,106):
 s.frame_set(f);bpy.context.view_layer.update()
 # Warm concern follows actual dialogue shape and decreases into gentle thought. Existing viseme keys untouched.
 u=ease((f-17)/25);v=ease((f-82)/21)
 w=.55+.25*u+.10*v;c=.43-.15*u+.02*v;t=.35+.32*u+.15*v
 keys['Warm reassurance expression'].value=w;keys['Worried quiet expression'].value=c;tender.value=t;aperture.value=.90*(1-keys['Natural eyelid blink'].value)
 for k in (keys['Warm reassurance expression'],keys['Worried quiet expression'],tender,aperture):k.keyframe_insert('value',frame=f)
 active=[k for k in keys[1:]if abs(k.value)>.0001];verts=base_np.copy()
 for k in active:verts+=delta_np[k.name]*k.value
 bt=BVHTree.FromPolygons(verts.tolist(),polys)
 for o,p,q,r,nn in brows:
  delta=Vector()
  for k in active:
   for i,wgt in nn:delta+=(k.data[i].co-base.data[i].co)*(wgt*k.value)
  p.co=(*(q+delta),1);p.radius=r*.90 if o.name.startswith('Hand-shaped silver brow')else r*.80;p.keyframe_insert(data_path='co',frame=f)
 rr={}
 for o in lids:
  side='l'if o.name.endswith('.001')else 'r';rr[o.name]=bone_parent_curve_update(o,bt,eye_trees[side])*1000
 if f>=88:
  cam=s.camera;target=Vector((-.03,-.29,1.26));cam.location=Vector((-.88,-.48,1.37));cam.rotation_mode='QUATERNION';cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y');cam.data.lens=41.5
  cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f);cam.data.keyframe_insert('lens',frame=f)
 rows.append({'frame':f,'blink':keys['Natural eyelid blink'].value,'lid_max_adjacent_depth_mm':rr})
 if f%8==0:print('BAKED',f,rr,flush=True);(P/'face_motion_partial.json').write_text(json.dumps(rows,indent=2))
s.frame_start=10;s.frame_end=105;s.frame_set(10);bpy.context.view_layer.update();s['REVIEW_SCOPE']='D01 4s native excerpt only; exact original source phoneme/action and performer hand anchors; connected orbital rim, legitimate courtyard wall, blouse local relief; not production approved'
s.render.resolution_x=180;s.render.resolution_y=320;s.cycles.samples=4
bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_Connected_Acting_D01_4s_Candidate.blend'),compress=True)
(P/'face_motion_bake.json').write_text(json.dumps(rows,indent=2))
print('SAVED',len(rows),flush=True)
