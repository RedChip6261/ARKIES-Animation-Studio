"""Native binding of the *exact* approved E002 Krishna frozen source mesh.
Uses embedded 01 krishna joint markers and actual procedural source connected
surface components. No mesh replacement; source geometry preserved at bind.
"""
import bpy,math,numpy as np,json
from mathutils import Vector,Matrix,Quaternion

def smooth(a,b,t):
 t=max(0.,min(1.,(t-a)/(b-a)));return t*t*(3-2*t)

def get_components(hero,slice_name):
 group=hero.vertex_groups[slice_name];ids={q.index for q in hero.data.vertices if any(w.group==group.index and w.weight>.5 for w in q.groups)};adj={i:set()for i in ids}
 for e in hero.data.edges:
  a,b=e.vertices
  if a in ids and b in ids:adj[a].add(b);adj[b].add(a)
 result=[];left=set(ids)
 while left:
  seed=min(left);stack=[seed];left.remove(seed);comp=[]
  while stack:
   a=stack.pop();comp.append(a)
   for b in adj[a]:
    if b in left:left.remove(b);stack.append(b)
  result.append(np.array(sorted(comp),dtype=np.int32))
 return result

def source_joints(scene):
 joints={}
 for o in scene.objects:
  if o.type!='EMPTY' or not o.name.startswith('01 krishna / '):continue
  fcs=o.animation_data.action.fcurves if o.animation_data and o.animation_data.action else []
  xyz=[next((fc.evaluate(1)for fc in fcs if fc.data_path=='location'and fc.array_index==i),o.location[i])for i in range(3)]
  joints[o.name.split(' / ')[1]]=Vector(xyz)
 assert len(joints)==47,len(joints)
 return joints

def bind_existing_krishna(hero,scene):
 assert hero.name.endswith('animated geometry')and len(hero.data.vertices)==46469
 v=np.array([q.co[:]for q in hero.data.vertices]);components=get_components(hero,'01 krishna / arms');lengths=[1170,648,*([144]*5),330,126,*([130]*5),1170,130,130,182,56,56,648,*([144]*5),330,126,*([130]*5)]
 assert [len(c)for c in components]==lengths,'Source component layout changed'
 J=source_joints(scene);arm=bpy.data.armatures.new('Krishna actual source native skeleton');rig=bpy.data.objects.new('Krishna actual source native rig',arm);scene.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT');eb={}
 def add(n,a,b,parent=None):
  x=arm.edit_bones.new(n);x.head=a;x.tail=b
  if parent:x.parent=eb[parent]
  if (x.tail-x.head).length<1e-6:x.tail+=Vector((0,0,.01))
  eb[n]=x
 add('Pelvis',J['Pelvis'],J['Chest']);add('Chest',J['Chest'],J['Neck'],'Pelvis');add('Neck',J['Neck'],J['Head'],'Chest');add('Head',J['Head'],J['Head']+Vector((0,0,.20)),'Neck')
 for prefix,off in [('Near',9),('Far',28)]:
  add(prefix+'UpperArm',J[prefix+'UpperArm'],J[prefix+'Forearm'],'Chest');add(prefix+'Forearm',J[prefix+'Forearm'],J[prefix+'Hand'],prefix+'UpperArm');add(prefix+'Hand',J[prefix+'Hand'],J[prefix+'Digit1_0'],prefix+'Forearm')
  for f in range(5):
   comp=components[off+f];assert len(comp)==130;tail=Vector(v[comp[-10:]].mean(0))
   for j in range(3):
    name=prefix+f'Digit{f}_{j}';tip=J[prefix+f'Digit{f}_{j+1}'] if j<2 else tail;parent=prefix+'Hand'if j==0 else prefix+f'Digit{f}_{j-1}';add(name,J[name],tip,parent)
  for n,a,b,pa in [('Thigh','Thigh','Shin','Pelvis'),('Shin','Shin','Foot',prefix+'Thigh')]:add(prefix+n,J[prefix+a],J[prefix+b],pa)
  add(prefix+'Foot',J[prefix+'Foot'],J[prefix+'Foot']+Vector((0,-.10,-.04)),prefix+'Shin')
 bpy.ops.object.mode_set(mode='OBJECT')
 groups={n:hero.vertex_groups.new(name=n)for n in arm.bones.keys()};maps=[None]*len(v)
 def assign(ids,weights):
  for k in ids:maps[int(k)]=weights
 def ids_by_group(name):
  g=hero.vertex_groups[name];return [p.index for p in hero.data.vertices if any(x.group==g.index and x.weight>.5 for x in p.groups)]
 assign(ids_by_group('01 krishna / portrait'),{'Head':1.});assign(ids_by_group('01 krishna / expression'),{'Head':1.})
 # Draped torso/neck/legs retained original component. Subtle performance
 # moves chest/neck but seated pelvis and feet do not slide.
 for k in ids_by_group('01 krishna / costume'):
  z=v[k,2];wc=smooth(.64,.86,z);wn=smooth(1.075,1.19,z)*wc;maps[k]={'Pelvis':1-wc,'Chest':wc-wn,'Neck':wn}
 for sd,start,digit_start,palm_start,braces in [('Near',0,9,7,range(1,7)),('Far',14,28,26,range(20,26))]:
  component=components[start];S=np.array(J[sd+'UpperArm']);E=np.array(J[sd+'Forearm']);W=np.array(J[sd+'Hand']);upper=S-E;UL=np.linalg.norm(upper);upper/=UL;lower=W-E;LL=np.linalg.norm(lower);lower/=LL
  # Actual connected source arm grid is 45 longitudinal rings × 26. Assign
  # smooth continuous skin blend by measured station position, not closest
  # independent surface (which is ambiguous near bent wrist/elbow).
  rings=component.reshape(45,26)
  for j,ring in enumerate(rings):
   center=v[ring].mean(0);r=j/44;distW=np.linalg.norm(center-W);a=np.dot(center-E,upper);b=np.dot(center-E,lower); # rings begin at wrist, end acromion
   # Determine elbow crossover from actual ring centroid proximity.
   # Source stations around E are known from exact source component.
   elbow_row=16;upper_w=smooth(elbow_row-3,elbow_row+3,j);hand_w=(1-upper_w)*(1-smooth(.008,.042,distW))*.82;chest_w=upper_w*smooth(41,44,j)*.72
   assign(ring,{sd+'Hand':hand_w,sd+'Forearm':1-upper_w-hand_w,sd+'UpperArm':upper_w-chest_w,'Chest':chest_w})
  for q in braces:assign(components[q],{sd+'Forearm':1.})
  assign(components[palm_start],{sd+'Hand':1.});assign(components[palm_start+1],{sd+'Hand':1.})
  # Exact source m.lock grid 13×10: phalanx stations at rows 0,3,6,12.
  for f in range(5):
   rings=components[digit_start+f].reshape(13,10)
   for j,ring in enumerate(rings):
    w0=(1-smooth(2,4,j));w2=smooth(5,7,j);w1=1-w0-w2;hand=.55*(1-smooth(0,2,j));weights={sd+'Hand':hand,sd+f'Digit{f}_0':w0*(1-hand),sd+f'Digit{f}_1':w1*(1-hand),sd+f'Digit{f}_2':w2*(1-hand)};assign(ring,weights)
 # Actual two existing yarn loops, knot and two free ends are distinct native
 # connected components. Wrist-proximal cloth follows forearm, not palm twist.
 for i in range(15,20):assign(components[i],{'FarForearm':1.})
 assert all(x is not None for x in maps)
 batches={}
 for i,w in enumerate(maps):
  total=sum(w.values());assert abs(total-1)<1e-6
  for n,val in w.items():
   if val>1e-6:batches.setdefault((n,round(val,5)),[]).append(i)
 for (n,w),ii in batches.items():groups[n].add(ii,w,'REPLACE')
 # Native local thread-tail keys on actual black yarn vertices only. Original
 # loops remain in place; free yarn ends extend then settle towards knot.
 assert hero.data.shape_keys is None
 basis=hero.shape_key_add(name='Basis');pull=hero.shape_key_add(name='Actual free black yarn pull');settle=hero.shape_key_add(name='Actual free black yarn settle')
 knots=[];tails=[]
 for i in (18,19):
  rings=components[i].reshape(7,8);root=v[rings[0]].mean(0);tip=v[rings[-1]].mean(0);direction=(tip-root);direction/=np.linalg.norm(direction);tails.append({'root':root.tolist(),'tip':tip.tolist(),'direction':direction.tolist()})
  for j,ring in enumerate(rings):
   t=j/6;w=smooth(0,1,t);q=direction*(.0050 if i==18 else .0018)*w;qq=-direction*(.0028 if i==18 else .0012)*w
   for k in ring:pull.data[int(k)].co=basis.data[int(k)].co+Vector(q);settle.data[int(k)].co=basis.data[int(k)].co+Vector(qq)
 mod=hero.modifiers.new('Native actual source skin binding','ARMATURE');mod.object=rig;mod.use_deform_preserve_volume=True;hero.animation_data_clear();hero['native_source_bind']='Exact retained E002 source geometry and embedded 47 joint markers; native Blender armature, no cache playback.'
 rig['source_component_counts']=[len(x)for x in components];rig['right_wrist']='FarHand canonical right; existing thread loops/knot and two free yarn tails';
 bpy.context.view_layer.update();ev=hero.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();vv=np.array([x.co[:]for x in m.vertices]);ev.to_mesh_clear();drift=float(np.linalg.norm(vv-v,axis=1).max());assert drift<1e-6,drift
 return rig,components,{'vertices':len(v),'native_bones':len(arm.bones),'max_bind_pose_delta_m':drift,'source_joint_markers':len(J),'tail_components':tails}
