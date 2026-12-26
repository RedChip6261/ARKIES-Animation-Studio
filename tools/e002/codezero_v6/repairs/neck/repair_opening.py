"""Blender 4.3.2: apply once on a working copy of E002_Opening_Prop_Continuity_Candidate.
blender -b --factory-startup ORIGINAL.blend -t 3 --python-exit-code 1 -P repair_opening.py -- opening.blend
"""
import bpy,os,sys,json,math
from mathutils import Quaternion
from pathlib import Path
from math import radians,exp
s=bpy.context.scene
r=bpy.data.objects['Lakshmi armature'];k=bpy.data.objects['Krishna actual source native rig']
a=bpy.data.objects['Lakshmi unique elderly female body'];h=next(o for o in bpy.data.objects if 'animated geometry' in o.name)
assert 'E002_V6_cervical' not in s
def sat(x):
 x=max(0.,min(1.,x));return x*x*(3-2*x)
def pulse(f,t,w):return exp(-.5*((f-t)/w)**2)
def channels(rig,name):
 path=rig.pose.bones[name].path_from_id('rotation_quaternion')
 return [rig.animation_data.action.fcurves.find(path,index=i) for i in range(4)]
def put(chans,vals):
 for j,fc in enumerate(chans):
  fc.keyframe_points.clear()
  fc.keyframe_points.add(len(vals))
  fc.keyframe_points.foreach_set('co',[x for i,q in enumerate(vals) for x in (i+1,q[j])])
  for p in fc.keyframe_points:p.interpolation='LINEAR'
  fc.update()
def balance(rig,neck,head,amount):
 nq=channels(rig,neck);hq=channels(rig,head)
 rel=(rig.data.bones[neck].matrix_local.inverted()@rig.data.bones[head].matrix_local).to_quaternion()
 nkeys=[];hkeys=[];stats=[]
 for f in range(1,217):
  n=Quaternion([fc.evaluate(f) for fc in nq]).normalized()
  q=Quaternion([fc.evaluate(f) for fc in hq]).normalized()
  angle=q.to_swing_twist('Y')[1]*amount
  # Twist around local cervical axis, not world vertical. Head pivot stays seated.
  twist=Quaternion((0,1,0),angle)
  unwind=rel.inverted()@twist.inverted()@rel
  nkeys.append(n@twist)
  if rig==r:
   # Listening lift, question, then a small accepting nod after D02.
   pitch=-2.9-.9*pulse(f,31,5)+1.0*pulse(f,68,7)-1.6*pulse(f,93,6)+2.1*pulse(f,199,5)
   roll=-1.25*pulse(f,91,21)+1.4*pulse(f,187,11)
  else:
   pitch=1.8*pulse(f,120,7)+2.5*pulse(f,148,10)-1.15*pulse(f,182,8)
   roll=-1.2*pulse(f,155,17)
  hkeys.append(unwind@q@Quaternion((1,0,0),radians(pitch))@Quaternion((0,0,1),radians(roll)))
  stats.append([math.degrees(x.to_swing_twist('Y')[1]) for x in (n,q,nkeys[-1],hkeys[-1])])
 put(nq,nkeys);put(hq,hkeys)
 return {str(f):[round(x,3) for x in stats[f-1]] for f in [1,50,94,128,148,199,216]}
def base_anchor(rig):
 # Keep garment-line vertices on the exact original neck motion instead of counter-driving the blouse.
 bpy.context.view_layer.objects.active=rig
 rig.select_set(True)
 bpy.ops.object.mode_set(mode='EDIT')
 for name,parent in [('neck','spine-1'),('head','Cervical base neck')]:
  src=rig.data.edit_bones[name];new=rig.data.edit_bones.new('Cervical base '+name)
  new.head=src.head;new.tail=src.tail;new.roll=src.roll;new.parent=rig.data.edit_bones[parent];new.use_deform=True
 bpy.ops.object.mode_set(mode='OBJECT')
 fc=rig.animation_data.action.fcurves
 for name in ('neck','head'):
  src=rig.pose.bones[name];new=rig.pose.bones['Cervical base '+name];new.rotation_mode=src.rotation_mode
  for channel in ('rotation_quaternion','location','scale'):
   for i in range(4 if channel.startswith('rotation') else 3):
    c=fc.find(src.path_from_id(channel),index=i)
    if not c:continue
    out=fc.new(new.path_from_id(channel),index=i,action_group=new.name)
    out.keyframe_points.add(216)
    out.keyframe_points.foreach_set('co',[x for f in range(1,217) for x in (f,c.evaluate(f))])
    out.update()
def reweight(o):
 groups=o.vertex_groups;ids=[groups[n].index for n in ['spine-1','neck','head']]
 mask=groups['Anatomical arm volume blend'];count=0
 anchor=[groups.new(name='Cervical base '+n) for n in ('neck','head')]
 for v in o.data.vertices:
  x,y,z=v.co
  wt={g.group:g.weight for g in v.groups};orig=[wt.get(i,0) for i in ids];total=sum(orig)
  if total<1e-6 or (orig[1]<1e-7 and orig[2]<1e-7):continue
  # Keep the original local deformation at the garment edge and rear shoulder.
  front=sat((-.030-y)/.062)
  b=sat((z-1.293+.018*front)/.05)
  for j in (1,2):
   if b<1 and orig[j]>0:
    anchor[j-1].add([v.index],orig[j]*(1.-b),'REPLACE')
    groups[ids[j]].add([v.index],orig[j]*b,'REPLACE')
  if not (1.275<z<1.367 and abs(x)<.087) or total<.90 or b<1.e-6:continue
  delta=.46*front*orig[1]*b
  groups[ids[1]].add([v.index],orig[1]*b-delta,'REPLACE')
  groups[ids[2]].add([v.index],min(1.,orig[2]*b+delta),'REPLACE')
  mask.add([v.index],max(wt.get(mask.index,0.),b*.8),'REPLACE')
  count+=1
 return count
def knit(o):
 neck=o.vertex_groups['Neck'];head=o.vertex_groups['Head'];count=0
 for v in o.data.vertices:
  if v.co.z<=1.135:continue
  wt={g.group:g.weight for g in v.groups};w=wt.get(neck.index,0.)
  if w<.01:continue
  b=.96*sat((v.co.z-1.135)/.075)
  neck.add([v.index],w*(1-b),'REPLACE')
  head.add([v.index],wt.get(head.index,0)+w*b,'REPLACE');count+=1
 return count
def adjust(o,name,fn):
 key=o.data.shape_keys.key_blocks[name]
 fc=o.data.shape_keys.animation_data.action.fcurves.find(key.path_from_id('value'))
 if fc:
  for p in fc.keyframe_points:
   f,v=p.co;p.co.y=max(0,min(1,fn(f,v)))
  fc.update()
base_anchor(r)
res={'lakshmi_deg':balance(r,'neck','head',.32),'krishna_deg':balance(k,'Neck','Head',.39),'lakshmi_vertices':reweight(a),'krishna_vertices':knit(h)}
for o in bpy.data.objects:
 if o.name.startswith('Lakshmi master collision reference'):res['proxy_vertices']=reweight(o)
# Preserve the prior garment solver inputs on every non-skin armature modifier.
for o in bpy.data.objects:
 if o.name in ('smooth swept silver scalp','distinct low bun') or o==a or o.name.startswith('Lakshmi master collision reference') or o.type!='MESH':continue
 if any(m.type=='ARMATURE' and m.object==r for m in o.modifiers):
  for name in ('neck','head'):
   if name in o.vertex_groups:
    o.vertex_groups[name].name='Cervical base '+name
    print('Garment carrier',o.name,name,flush=True)
adjust(a,'Worried quiet expression',lambda f,v:.8*v+.28*pulse(f,166,17))
adjust(a,'Warm reassurance expression',lambda f,v:.84*v+.22*pulse(f,205,10))
adjust(h,'D01_D02 • gaze_down',lambda f,v:v+.18*pulse(f,149,8))
adjust(h,'D01_D02 • gaze_up',lambda f,v:v*(1-.83*pulse(f,147,11)))
adjust(h,'D01_D02 • sad',lambda f,v:.88*v+.18*pulse(f,174,9))
s['E002_V6_cervical']=json.dumps(res)
s.render.use_sequencer=False
s.frame_set(94)
out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
bpy.context.preferences.filepaths.save_version=0
print('V6',res,flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
out.with_suffix('.json').write_text(json.dumps(res,indent=2))
