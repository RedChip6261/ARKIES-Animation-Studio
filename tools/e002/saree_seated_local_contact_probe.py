"""Experimental pose-space localized seated collision correctives.
Use actual measured lower-body skin contact and smooth rest-space offsets
at specific seated pose knots. Never alter standing or approved neutral.
The diagnostic keys are not integrated into episode action without QA.
"""
import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from true_saree import bound_clearance
a=sys.argv[sys.argv.index('--')+1:];out=Path(a[0]).resolve();out.mkdir(parents=True,exist_ok=True);ref=json.loads(Path(a[1]).read_text())
s=bpy.context.scene;c=next(c for c in bpy.data.collections if c.name.startswith('Independent Lakshmi'))
r=next(o for o in c.objects if o.type=='ARMATURE');cloth=next(o for o in c.objects if o.name.startswith('Lakshmi continuous woven') and not o.hide_render);body=next(o for o in c.objects if o.name.startswith('Lakshmi master collision reference'));shirt=next(o for o in c.objects if o.name.startswith('Lakshmi connected fitted blouse'))
bound_clearance(cloth,.020)
end=s.frame_end;start=end-36;knots=[start+8,start+18,start+28,end]
F=Vector(ref['forward']);F.z=0;F.normalize();U=Vector((0,0,1));L=U.cross(F).normalized()
def smooth(a,b,x):
 t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
# Leave standing untouched. Modestly move seated arms outward to maintain
# cloth clearance at the knee; this is explicitly not a hand-object grip.
hidden={o.name:o.hide_viewport for o in s.objects}
for o in s.objects:
 if o!=r:o.hide_viewport=True
bpy.context.view_layer.update()
for f in range(start+1,end+1):
 s.frame_set(f);bpy.context.view_layer.update()
 w=smooth(start,start+16,f)
 for name,axis in [('l-upper_arm',F),('r-upper_arm',-F)]:
  p=r.pose.bones[name];local=p.matrix.to_quaternion().inverted()@axis
  p.rotation_quaternion=p.rotation_quaternion@Quaternion(local,math.radians(6*w));p.keyframe_insert('rotation_quaternion',frame=f,group=name)
for o in s.objects:o.hide_viewport=hidden[o.name]
s.frame_set(1);bpy.context.view_layer.update();print('LOCAL SEAT ARM CLEARANCE AUTHORED',flush=True)
# Warp only the real contact neighborhoods of the lower folded wrap.
keys=cloth.data.shape_keys.key_blocks;basis=keys['Basis'];nu=int(cloth['cloth_cross_width_samples']);wrap=int(cloth['wrap_rows']);nv=wrap*nu
adj=[set() for _ in range(nv)]
for e in cloth.data.edges:
 x,y=e.vertices
 if max(x,y)<nv:adj[x].add(y);adj[y].add(x)
groups=('pelvis','spine-4','spine-3','l-thigh','r-thigh','l-shin','r-shin','l-foot','r-foot')
lower_ids=set(v.index for v in body.data.vertices if sum(g.weight for g in v.groups if body.vertex_groups[g.group].name in groups)>.35)
testkeys=[]
for f in knots:
 s.frame_set(f);bpy.context.view_layer.update()
 dg=bpy.context.evaluated_depsgraph_get();ev=body.evaluated_get(dg);m=ev.to_mesh()
 vv=[ev.matrix_world@v.co for v in m.vertices];faces=[tuple(p.vertices)for p in m.polygons if all(i in lower_ids for i in p.vertices)];ev.to_mesh_clear()
 tree=BVHTree.FromPolygons(vv,faces)
 mats={p.name:p.matrix@r.data.bones[p.name].matrix_local.inverted() for p in r.pose.bones}
 val={k.name:k.value for k in keys if k!=basis and k.name not in [x.name for x in testkeys]}
 H=r.pose.bones['pelvis'].head.copy()
 matrices=[];raw=[];field=[]
 for vi in range(nv):
  v=cloth.data.vertices[vi];M=Matrix(((0.,0.,0.,0.),)*4);mass=0.
  for g in v.groups:
   n=cloth.vertex_groups[g.group].name
   if n in mats and g.weight>0:M+=mats[n]*g.weight;mass+=g.weight
  M=M*(1/mass) if mass else Matrix.Identity(4);matrices.append(M)
  p=basis.data[vi].co.copy()
  for name,w in val.items():
   if w:p+=(keys[name].data[vi].co-basis.data[vi].co)*w
  q=M@p;raw.append(q);hit,normal,index,dist=tree.find_nearest(q)
  delta=Vector()
  if hit is not None and dist<.095:
   signed=(q-hit).dot(normal)
   if signed<.013:
    direction=normal.normalized()
    # rear hip midline receives a gentle rear-directed correction rather
    # than jumping to a far thigh/arm. All other contacts use local lower
    # skin normals, not the hand surfaces.
    rel=q-H
    if rel.dot(F)<-.035 and abs(rel.dot(L))<.13 and q.z>H.z-.19 and q.z<H.z+.18 and direction.dot(-F)>.28:
     direction=-F
    denom=max(.35,direction.dot(normal))
    amount=min(.065,max(0,(.013-signed)/denom));delta=direction*amount
  t=1-(vi%nu)/(nu-1)
  # Lower the outer hem slightly in deep sitting, without touching floor.
  if t>.78 and q.z>.11:
   delta.z-=.022*smooth(.78,1,t)*smooth(start,start+24,f)
  # Keep seam/tuck vertices from tearing while allowing nearby corrections.
  delta*=smooth(.015,.13,t)
  field.append(delta)
 # Smooth neighboring world corrections to avoid isolated stretching spikes.
 for _ in range(4):
  old=[x.copy() for x in field]
  for i,near in enumerate(adj):
   if not near:continue
   avg=sum((old[j] for j in near),Vector())/len(near);field[i]=old[i]*.6+avg*.4
 k=cloth.shape_key_add(name=f'Seat localized contact knot {f}')
 for i in range(nv):
  delta=field[i];local=matrices[i].to_3x3().inverted_safe()@delta;k.data[i].co=basis.data[i].co+local
 k.value=0;testkeys.append(k)
 print('LOCAL KNOT',f,max(v.length for v in field),flush=True)
# Exact keyed diagnostic interpolation, not a general solver/approved rig.
for k,f in zip(testkeys,knots):
 for fr in [1,start,*knots,end]:
  k.value=float(fr==f);k.keyframe_insert('value',frame=fr)
s.frame_set(1);bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Local_Seat_Probe.blend'),compress=True)
def mesh(o):
 dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);m=e.to_mesh()
 v=[e.matrix_world@p.co for p in m.vertices];f=[tuple(p.vertices)for p in m.polygons];e.to_mesh_clear();return v,f,BVHTree.FromPolygons(v,f)
rows=[]
for f in [1,start+4,*knots]:
 s.frame_set(f);bpy.context.view_layer.update();v,p,t=mesh(cloth);_,_,bt=mesh(body);_,_,ht=mesh(shirt)
 rows.append({'frame':f,'saree_skin':len(t.overlap(bt)),'blouse_skin':len(ht.overlap(bt)),'saree_blouse':len(t.overlap(ht)),'max_edge_m':max((v[x]-v[y]).length for face in p for x,y in zip(face,face[1:]+face[:1])),'cloth_z_min':min(x.z for x in v)})
 print('LOCAL QA',rows[-1],flush=True)
(out/'local_seat_probe_qa.json').write_text(json.dumps(rows,indent=2)+'\n')
cam=s.camera;full=Vector(ref['full_target']);s.cycles.samples=4
for angle,name in [(28,'three_quarter'),(270,'side')]:
 t=math.radians(angle);ray=Vector((F.x*math.cos(t)-F.y*math.sin(t),F.x*math.sin(t)+F.y*math.cos(t),.025)).normalized();target=full-F*.03;target.z=.78
 cam.location=target+ray*ref['full_distance']*.86;cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y')
 d=out/name;d.mkdir(exist_ok=True)
 for f in [knots[1],end]:
  s.frame_set(f);s.render.filepath=str(d/f'{f:04d}.png');bpy.ops.render.render(write_still=True)
