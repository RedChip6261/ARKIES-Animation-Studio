"""Isolated seated support diagnostic, not production episode or standing.
Fits actual support height to measured seated anatomy and applies native
pose-specific cloth support correctives. Keep all approved static/standing
actor geometry untouched; this probe uses its own diagnostic prop scene.
"""
import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
a=sys.argv[sys.argv.index('--')+1:];out=Path(a[0]).resolve();out.mkdir(parents=True,exist_ok=True);ref=json.loads(Path(a[1]).read_text())
s=bpy.context.scene;c=next(c for c in bpy.data.collections if c.name.startswith('Independent Lakshmi'));r=next(o for o in c.objects if o.type=='ARMATURE')
cloth=next(o for o in c.objects if o.name.startswith('Lakshmi continuous woven') and not o.hide_render);body=next(o for o in c.objects if o.name.startswith('Lakshmi master collision reference'));shirt=next(o for o in c.objects if o.name.startswith('Lakshmi connected fitted blouse'));seat=next(o for o in s.objects if o.name.startswith('Diagnostic seat support'))
F=Vector(ref['forward']);F.z=0;F.normalize();U=Vector((0,0,1));L=U.cross(F).normalized()
end=s.frame_end;start=end-36;knots=[start+12,start+18,start+24,start+30,end]
def mesh(o,dg=None):
 dg=dg or bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);m=e.to_mesh()
 try:
  v=[e.matrix_world@p.co for p in m.vertices];f=[tuple(x.vertices)for x in m.polygons];return v,f,BVHTree.FromPolygons(v,f)
 finally:e.to_mesh_clear()
s.frame_set(end);bpy.context.view_layer.update()
C=seat.location.copy();sv,_,_=mesh(seat);bv,_,_=mesh(body)
halfD=max(abs((q-C).dot(F))for q in sv);halfW=max(abs((q-C).dot(L))for q in sv)
oldtop=max(q.z for q in sv)
footprint=[q for q in bv if abs((q-C).dot(F))<halfD and abs((q-C).dot(L))<halfW and q.z>.25]
assert footprint
skin_underside=min(q.z for q in footprint)
# 10 mm body clearance + half cotton thickness + 4 mm support separation.
# The actor pelvis stays at the already-authored contact pose; support is
# physically resized to that actual measured stance, not floating.
top=skin_underside-.016;delta=top-oldtop
seat.location.z+=delta
for o in s.objects:
 if o.name.startswith('Diagnostic stool leg'):
  height=o.dimensions.z;o.scale.z*=max(.05,height+delta)/height;o.location.z+=delta*.5
bpy.context.view_layer.update()
print('SUPPORT HEIGHT',oldtop,skin_underside,top,delta,flush=True)
keys=cloth.data.shape_keys.key_blocks;basis=keys['Basis'];nu=int(cloth['cloth_cross_width_samples']);wrap=int(cloth['wrap_rows']);N=len(cloth.data.vertices);rows=int(cloth['cloth_length_samples'])
adj=[set() for _ in range(N)]
for e in cloth.data.edges:
 i,j=e.vertices;adj[i].add(j);adj[j].add(i)
testkeys=[]
def smooth(a,b,x):
 u=max(0,min(1,(x-a)/(b-a)));return u*u*(3-2*u)
def support_push(q,vi):
 p=q.copy();rel=p-C;dF=rel.dot(F);dL=rel.dot(L);D=halfD+.010;W=halfW+.010
 # Protect a real cloth-thickness clearance above support and around
 # side/rear edges. A tail hanging over the back is allowed to fall.
 if abs(dF)>=D or abs(dL)>=W or p.z>=top+.004:return p
 jr=vi//nu;is_tail=jr>=wrap and (jr-wrap)/max(1,rows-wrap-1)>.68
 if is_tail:
  # move free lower pallu around rear edge, lifting only near seat plane.
  rear=dF+D
  if rear<.12 or p.z<top-.04:p-=F*rear
  else:p.z=top+.004
 else:
  # under the pelvis the cloth rests on the top; lower loose side folds
  # flow around the nearest free edge instead of crossing the timber.
  if p.z>=top-.060:p.z=top+.004
  else:
   edge=min([(dF+D,-F),(D-dF,F),(dL+W,-L),(W-dL,L)],key=lambda z:z[0])
   p+=edge[1]*edge[0]
 return p
for f in knots:
 s.frame_set(f);bpy.context.view_layer.update();_,_,skin_tree=mesh(body)
 mats={p.name:p.matrix@r.data.bones[p.name].matrix_local.inverted() for p in r.pose.bones}
 val={k.name:k.value for k in keys if k!=basis and k.name not in [x.name for x in testkeys]}
 raw=[];matrices=[];field=[]
 for vi,v in enumerate(cloth.data.vertices):
  M=Matrix(((0.,0.,0.,0.),)*4);mass=0.
  for g in v.groups:
   n=cloth.vertex_groups[g.group].name
   if n in mats and g.weight>0:M+=mats[n]*g.weight;mass+=g.weight
  M=M*(1/mass) if mass else Matrix.Identity(4);matrices.append(M)
  p=basis.data[vi].co.copy()
  for name,w in val.items():
   if w:p+=(keys[name].data[vi].co-basis.data[vi].co)*w
  q=M@p;raw.append(q)
  t=support_push(q,vi);d=t-q
  if d.length>.12:d.normalize();d*=.12
  field.append(d)
 # Fair support deformation spatially. Local hard constraints are
 # reapplied to nearby cloth only after smoothing, so no isolated snap.
 for _ in range(5):
  old=[x.copy() for x in field]
  for i,near in enumerate(adj):
   if not near:continue
   avg=sum((old[j]for j in near),Vector())/len(near);field[i]=old[i]*.64+avg*.36
 k=cloth.shape_key_add(name=f'Seat support fold knot {f}')
 for i,q in enumerate(raw):
  target=support_push(q+field[i],i)
  # Preserve skin clearance when raising tucked material over support.
  hit,norm,index,dist=skin_tree.find_nearest(target)
  if (target-q).length>.001 and hit is not None and dist<.04:
   signed=(target-hit).dot(norm)
   if signed<.011:
    proposed=target+norm*min(.018,.011-signed)
    target=support_push(proposed,i)
  d=target-q
  if d.length>.12:d.normalize();d*=.12
  k.data[i].co=basis.data[i].co+matrices[i].to_3x3().inverted_safe()@d
 k.value=0;testkeys.append(k);print('SUPPORT KNOT',f,max(x.length for x in field),flush=True)
for k,f in zip(testkeys,knots):
 for fr in [1,start,*knots,end]:
  k.value=float(fr==f);k.keyframe_insert('value',frame=fr)
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(out/'Seat_Support_Probe.blend'),compress=True)
rows=[]
for f in [1,*knots]:
 s.frame_set(f);bpy.context.view_layer.update();v,p,t=mesh(cloth);b,bp,bt=mesh(body);_,_,ht=mesh(shirt);_,_,st=mesh(seat)
 skin_inside=[q.z for q in b if abs((q-C).dot(F))<halfD and abs((q-C).dot(L))<halfW and q.z>.25]
 row={'frame':f,'saree_skin':len(t.overlap(bt)),'blouse_skin':len(ht.overlap(bt)),'saree_blouse':len(t.overlap(ht)),'cloth_support_pairs':len(t.overlap(st)),'skin_support_pairs':len(bt.overlap(st)),'skin_vertical_gap_m':min(skin_inside)-top if skin_inside else None,'cloth_z_min':min(q.z for q in v),'max_edge_m':max((v[x]-v[y]).length for face in p for x,y in zip(face,face[1:]+face[:1]))}
 rows.append(row);print('SUPPORT QA',row,flush=True)
(out/'seat_support_probe_qa.json').write_text(json.dumps({'old_top_m':oldtop,'measured_skin_underside_m':skin_underside,'new_top_m':top,'rows':rows},indent=2)+'\n')
cam=s.camera;full=Vector(ref['full_target']);s.cycles.samples=4
for angle,name in [(28,'three_quarter'),(270,'side')]:
 t=math.radians(angle);ray=Vector((F.x*math.cos(t)-F.y*math.sin(t),F.x*math.sin(t)+F.y*math.cos(t),.025)).normalized();target=full-F*.03;target.z=.78
 cam.location=target+ray*ref['full_distance']*.86;cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y');d=out/name;d.mkdir(exist_ok=True)
 for f in [knots[2],end]:
  s.frame_set(f);s.render.filepath=str(d/f'{f:04d}.png');bpy.ops.render.render(write_still=True)
