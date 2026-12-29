"""Original contact-timed IK gait on actual Ila armature, no renderer substitution."""
import bpy,math,json,sys,pathlib,hashlib,re
from mathutils import Vector,Matrix,Euler
args=sys.argv[sys.argv.index('--')+1:];dest=pathlib.Path(args[0])
source=pathlib.Path(bpy.data.filepath);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();source_sha=sha(source)
scene=bpy.context.scene;scene.frame_set(1);bpy.context.view_layer.update()
# Exact V4 source preserved; this new scene is a distinct elder gait test.
for ob in scene.objects:
 if ob.type=='MESH' and ob.data.shape_keys and ob.data.shape_keys.animation_data:
  ob.data.shape_keys.animation_data_clear()
arm=next(o for o in scene.objects if o.type=='ARMATURE')
norm=lambda n:re.sub(r'[^a-z0-9]','',n.lower())
bones={norm(b.name):b for b in arm.pose.bones}
B=lambda n:bones.get(norm(n))
assert all(B(k)for k in ['pelvis','l-thigh','r-thigh','l-shin','r-shin','l-foot','r-foot'])
if arm.animation_data:arm.animation_data_clear()
rest={norm(b.name):b.matrix.copy()for b in arm.pose.bones};base={norm(b.name):b.matrix_basis.copy()for b in arm.pose.bones}
origank={s:B(s+'-foot').head.copy()for s in ['l','r']}
origknee={s:B(s+'-shin').head.copy()for s in ['l','r']}
origleg={s:(B(s+'-thigh').length,B(s+'-shin').length)for s in ['l','r']}
scale=sum(sum(x)for x in origleg.values())/(2*.74246639)
print('lengths',origleg,flush=True)
def smooth(u):u=max(0,min(1,u));return u*u*(3-2*u)
def orient(mat,head,tail):
 q=mat.to_quaternion();axis=q@Vector((0,1,0));target=(tail-head).normalized();qq=axis.rotation_difference(target)@q
 m=qq.to_matrix().to_4x4();m.translation=head;return m
def ik(H,A,L1,L2,P):
 d=A-H;raw=d.length;assert raw>1e-6;axis=d/raw
 # Leg reach guard. Track any unreachable target separately, never hide it.
 dist=max(abs(L1-L2)+1e-6,min(L1+L2-1e-6,raw));A=H+axis*dist
 bend=P-axis*P.dot(axis)
 if bend.length<1e-6:bend=Vector((0,-1,0))-axis*axis.dot(Vector((0,-1,0)))
 bend.normalize();mid=(L1*L1-L2*L2+dist*dist)/(2*dist)
 K=H+axis*mid+bend*math.sqrt(max(0,L1*L1-mid*mid));return A,K,abs(raw-dist)
N=49;fps=24;speed=.18*scale;cycle=1.0;advance=.18*scale
reports=[];prior={}
for f in range(N):
 t=f/fps;scene.frame_set(f+1)
 for b in arm.pose.bones:b.matrix_basis=base[norm(b.name)]
 root=B('pelvis')
 root.matrix=rest['pelvis'].copy()
 # Body lowers a fraction for achievable extension and transfers support.
 motion=Vector((.010*scale*math.sin(2*math.pi*t),-speed*t,scale*(-.018+.006*math.cos(4*math.pi*t))))
 m=rest['pelvis'].copy();m.translation+=motion;root.matrix=m
 # Independent but phase-related upper body counter-swing. No copied
 # character timing or external reference animation. Preserve native rig.
 phi=2*math.pi*t
 for n,rot in {'spine':(0,2.5*math.sin(phi),0),'chest':(0,-3.5*math.sin(phi+.15),0),'head':(1.2*math.sin(2*phi+.3),1.5*math.sin(phi+.25),0),'l-upperarm':(-3.5*math.cos(phi),0,-1.7*math.sin(phi)),'r-upperarm':(3.5*math.cos(phi),0,1.7*math.sin(phi)),'l-forearm':(3+2*math.sin(phi+.2),0,0),'r-forearm':(3-2*math.sin(phi+.2),0,0)}.items():
  b=B(n)
  if b:b.matrix_basis=base[norm(n)]@Euler(tuple(math.radians(x)for x in rot),'XYZ').to_matrix().to_4x4()
 bpy.context.view_layer.update()
 rec={'frame':f+1,'time':t,'feet':{}}
 for side,s in [('l',0.),('r',.5)]:
  phase=t/cycle+s;k=math.floor(phase);u=phase-k;planted=u<.62
  # The contact anchor remains mathematically fixed in world space.
  # Native reference ankles start offset by half a stride.
  y=-advance*(k-s+.19)
  swing=0 if planted else smooth((u-.62)/.38)
  yy=y-advance*swing;h=0 if planted else .045*scale*math.sin(math.pi*(u-.62)/.38)**2
  A=origank[side]+Vector((0,yy,h))
  thigh=B(side+'-thigh');shin=B(side+'-shin');foot=B(side+'-foot')
  H=thigh.head.copy();L1,L2=origleg[side]
  pole=(origknee[side]-rest[norm(side+'-thigh')].translation)
  A1,K,reach=ik(H,A,L1,L2,pole)
  thigh.matrix=orient(rest[norm(side+'-thigh')],H,K);bpy.context.view_layer.update()
  shin.matrix=orient(rest[norm(side+'-shin')],K,A1);bpy.context.view_layer.update()
  F=rest[norm(side+'-foot')].copy();F.translation=A1
  if not planted:
   # swing toe clearance and slight roll; zero during support.
   roll=.18*math.sin(math.pi*(u-.62)/.38)
   q=Matrix.Rotation(roll,4,'X')@F.to_3x3().to_4x4();q.translation=A1;F=q
  foot.matrix=F;bpy.context.view_layer.update()
  actual=foot.head.copy();K2=shin.head.copy();H2=thigh.head.copy()
  drift=(actual-prior[side]['actual']).length if side in prior and planted and prior[side]['plant'] and k==prior[side]['event'] else 0
  prior[side]={'actual':actual,'plant':planted,'event':k}
  rec['feet'][side]={'plant':planted,'contact_event':k,'desired':list(A),'actual':list(actual),'target_error_mm':(actual-A).length*1000,'reach_guard_mm':reach*1000,'planted_drift_mm':drift*1000,'thigh_length_error_mm':abs((K2-H2).length-L1)*1000,'shin_length_error_mm':abs((actual-K2).length-L2)*1000,'knee':list(K2),'hip':list(H2)}
 for name in ['pelvis','spine','chest','head','l-upperarm','r-upperarm','l-forearm','r-forearm','l-thigh','r-thigh','l-shin','r-shin','l-foot','r-foot']:
  b=B(name)
  if not b:continue
  b.rotation_mode='QUATERNION';b.keyframe_insert('location',frame=f+1);b.keyframe_insert('rotation_quaternion',frame=f+1);b.keyframe_insert('scale',frame=f+1)
 reports.append(rec)
scene.frame_start=1;scene.frame_end=N;scene.render.fps=fps;scene.frame_set(1);bpy.context.view_layer.update()
dest.parent.mkdir(exist_ok=True);bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);assert sha(source)==source_sha
met={k:max(x['feet'][s][k]for x in reports for s in ['l','r'])for k in ['target_error_mm','reach_guard_mm','planted_drift_mm','thigh_length_error_mm','shin_length_error_mm']}
r={'source_sha256':source_sha,'derived_sha256':sha(dest),'frames':N,'fps':fps,'metrics':met,'gait_scale':scale,'actual_bone_lengths_m':origleg,'frames_data':reports,'status':'actual native IK test only, cloth collision and visual approval pending'}
dest.with_suffix('.json').write_text(json.dumps(r,indent=2));print(met,flush=True)

