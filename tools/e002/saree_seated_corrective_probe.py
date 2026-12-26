"""Experimental deep seated cloth corrective, not part of approved static pose.
Uses actual seated rig joints and lower-body envelope. A native shape key
is inverse-skinned to the actual pose; its driver is zero in the approved
standing pose. Run only on a diagnostic copy after seat collision failure.
"""
import bpy,math,sys,json
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from true_saree import bound_clearance
args=sys.argv[sys.argv.index('--')+1:];out=Path(args[0]).resolve();out.mkdir(parents=True,exist_ok=True)
ref=json.loads(Path(args[1]).read_text())
scene=bpy.context.scene;col=next(c for c in bpy.data.collections if c.name.startswith('Independent Lakshmi'))
rig=next(o for o in col.objects if o.type=='ARMATURE')
s=next(o for o in col.objects if o.name.startswith('Lakshmi continuous woven') and not o.hide_render)
proxy=next(o for o in col.objects if o.name.startswith('Lakshmi master collision reference'))
shirt=next(o for o in col.objects if o.name.startswith('Lakshmi connected fitted blouse'))
bound_clearance(s,.020)
end=scene.frame_end;scene.frame_set(end);bpy.context.view_layer.update()
forward=Vector(ref['forward']);forward.z=0;forward.normalize();up=Vector((0,0,1));left=up.cross(forward).normalized()
def smooth(a,b,x):
 t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def mean(a,b):return (a+b)*.5
H=mean(rig.pose.bones['l-thigh'].head,rig.pose.bones['r-thigh'].head)
K=mean(rig.pose.bones['l-shin'].head,rig.pose.bones['r-shin'].head)
A=mean(rig.pose.bones['l-foot'].head,rig.pose.bones['r-foot'].head)
stations=[(0.,H+up*.13),(.12,H+forward*.06+up*.077),(.32,H.lerp(K,.57)+up*.046),(.50,K+up*.024),(.68,K.lerp(A,.36)+forward*.02),(.85,K.lerp(A,.75)+forward*.014),(1.,A+up*.04)]
def center(t):
 t=max(0,min(1,t))
 for (ta,a),(tb,b) in zip(stations,stations[1:]):
  if t<=tb:return a.lerp(b,(t-ta)/(tb-ta))
 return stations[-1][1]
def cross(t):
 c=center(t);T=(center(t+.025)-center(t-.025)).normalized()
 n=-T.z*forward+T.dot(forward)*up;n.normalize()
 return c,T,n
dg=bpy.context.evaluated_depsgraph_get();e=proxy.evaluated_get(dg);m=e.to_mesh()
skin=[]
for p,v in zip(proxy.data.vertices,m.vertices):
 lower=sum(g.weight for g in p.groups if proxy.vertex_groups[g.group].name in ('pelvis','spine-4','l-thigh','r-thigh','l-shin','r-shin','l-foot','r-foot'))
 if lower>.48:skin.append(e.matrix_world@v.co)
e.to_mesh_clear()
nu=int(s['cloth_cross_width_samples']);wrap=int(s['wrap_rows'])
# Measure actual seated cross sections around the pelvis->lap->shin profile.
sections=[]
for i in range(nu):
 t=1-i/(nu-1);c,T,n=cross(t)
 pts=[v-c for v in skin if abs((v-c).dot(T))<.040 and abs((v-c).dot(left))<.32]
 if pts:
  lateral=[p.dot(left) for p in pts];normal=[p.dot(n) for p in pts]
  rx=max(.12,max(abs(x) for x in lateral)+.023)
  low=min(normal)-.022;high=max(normal)+.025
 else:rx=.18;low=-.075;high=.075
 # Keep free cloth broad enough for feet/legs, but do not inflate it into
 # the old 30-cm sagittal balloon at the lap.
 sections.append([rx,low,high])
# Smooth measured envelopes along length; never directly copy skin vertices.
for _ in range(2):
 old=[x[:] for x in sections]
 for i in range(1,nu-1):
  sections[i]=[.25*old[i-1][k]+.50*old[i][k]+.25*old[i+1][k] for k in range(3)]
keys=s.data.shape_keys.key_blocks;base=keys['Basis']
oldvalues={k.name:float(k.value) for k in keys if k!=base}
pose_matrices={p.name:p.matrix@rig.data.bones[p.name].matrix_local.inverted() for p in rig.pose.bones}
def deform_matrix(v):
 M=Matrix(((0.,0.,0.,0.),)*4);mass=0
 for g in v.groups:
  n=s.vertex_groups[g.group].name
  if n in pose_matrices and g.weight>0:M+=pose_matrices[n]*g.weight;mass+=g.weight
 return M*(1/mass) if mass else Matrix.Identity(4)
def old_pos(i):
 q=base.data[i].co.copy()
 for name,val in oldvalues.items():
  if val:q+=(keys[name].data[i].co-base.data[i].co)*val
 return q
corr=s.shape_key_add(name='Deep seated measured lap envelope')
for vi in range(wrap*nu):
 i=vi%nu;j=vi//nu;t=1-i/(nu-1);w=smooth(.025,.18,t)
 if w<=0:continue
 c,T,n=cross(t);rx,low,high=sections[i]
 theta=.95+(math.tau+.40)*j/(wrap-1)
 cc,ss=math.cos(theta),math.sin(theta)
 # Rounded loose envelope with preserved textile fold variation.
 fold=(.009+.005*t)*math.sin(7*theta+.65*t)+.005*math.cos(11*theta-.4*t)
 x=(rx+fold)*math.copysign(abs(cc)**.85,cc)
 nn=(high+low)/2-((high-low)/2+fold)*math.copysign(abs(ss)**.85,ss)
 target=c+left*x+n*nn
 M=deform_matrix(s.data.vertices[vi])
 corr.data[vi].co=base.data[vi].co+(M.inverted_safe()@target-old_pos(vi))*w
# Driver independent of old seat pose; zero throughout neutral/standing.
fc=corr.driver_add('value');dv=fc.driver;dv.type='SCRIPTED'
for name,bone in [('lf','l-thigh'),('rt','r-thigh')]:
 var=dv.variables.new();var.name=name;var.type='TRANSFORMS'
 target=var.targets[0];target.id=rig;target.bone_target=bone;target.transform_type='ROT_X';target.transform_space='LOCAL_SPACE'
x='min(1,max(0,(min(1,max(0,(-lf-rt-.22)/1.75))-.18)/.82))'
dv.expression=f'{x}**2*(3-2*{x})'
scene.frame_set(1);bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Seat_Probe.blend'),compress=True)
def tree(o,dg):
 e=o.evaluated_get(dg);m=e.to_mesh();v=[e.matrix_world@x.co for x in m.vertices];p=[tuple(f.vertices) for f in m.polygons];e.to_mesh_clear();return v,p,BVHTree.FromPolygons(v,p)
rows=[]
frames=[1,end-26,end-20,end-12,end-5,end]
for f in frames:
 scene.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 v,p,st=tree(s,dg);_,_,bt=tree(proxy,dg);_,_,vt=tree(shirt,dg)
 maxedge=max((v[a]-v[b]).length for face in p for a,b in zip(face,face[1:]+face[:1]))
 rows.append({'frame':f,'saree_skin':len(st.overlap(bt)),'blouse_skin':len(vt.overlap(bt)),'saree_blouse':len(st.overlap(vt)),'max_edge_m':maxedge,'correction':corr.value,'cloth_z_min':min(x.z for x in v)})
 print('SEAT PROBE',rows[-1],flush=True)
(out/'seat_probe_qa.json').write_text(json.dumps(rows,indent=2)+'\n')
cam=scene.camera;full=Vector(ref['full_target']);scene.cycles.samples=5
for angle,name in [(28,'three_quarter'),(270,'side')]:
 t=math.radians(angle);ray=Vector((forward.x*math.cos(t)-forward.y*math.sin(t),forward.x*math.sin(t)+forward.y*math.cos(t),.025)).normalized()
 target=full-forward*.03;target.z=.78
 cam.location=target+ray*ref['full_distance']*.86;cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y')
 d=out/name;d.mkdir(exist_ok=True)
 for f in frames[1:]:
  scene.frame_set(f);scene.render.filepath=str(d/f'{f:04d}.png');bpy.ops.render.render(write_still=True)
