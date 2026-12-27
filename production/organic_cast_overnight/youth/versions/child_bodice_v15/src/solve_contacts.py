"""Contact-aware pose correction on the actual native rig; preserve the
requested joint angle and find a nearby shoulder/upper-arm adjustment. It
does not claim full cloth simulation or animation-quality motion. Tests use
visible, unhidden evaluated meshes and record both raw and corrected contacts."""
import bpy,math,numpy as np,json,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parents[1]
role=sys.argv[sys.argv.index('--')+1]
o=root/'output'/role
sys.path.insert(0,str(Path(__file__).parent));from layer_motion_gate import upper_drape_cross,belt_and_tunic_crosses
waist=json.load(open(o/'native.json'))['garment']['waist']
arm=next(x for x in bpy.data.objects if x.type=='ARMATURE')
body=next(x for x in bpy.data.objects if x.type=='MESH' and x.name.startswith('Anatomy'))
ward=[x for x in bpy.data.objects if x.type=='MESH' and x.name.startswith(('Wardrobe','Royal','Envoy','Athlete'))]
def mesh_eval(obj):
 dg=bpy.context.evaluated_depsgraph_get();m=obj.evaluated_get(dg).data
 p=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',p);m.calc_loop_triangles()
 return p.reshape(-1,3),[tuple(f.vertices) for f in m.loop_triangles]
bp,bf=mesh_eval(body);fset=[set(x) for x in bf]
def principal_self(obj):
 dg=bpy.context.evaluated_depsgraph_get();m=obj.evaluated_get(dg).data;m.calc_loop_triangles()
 q=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',q);q=q.reshape(-1,3)
 faces=[tuple(x.vertices)for x in m.loop_triangles];ss=[set(x)for x in faces]
 T=BVHTree.FromPolygons([Vector(v)for v in q],faces,all_triangles=True,epsilon=0)
 return int(sum(i<j and not ss[i].intersection(ss[j])for i,j in T.overlap(T)))
def actual():
 bpy.context.view_layer.update()
 p,f=mesh_eval(body);fset=[set(x) for x in f];tree=BVHTree.FromPolygons([Vector(v) for v in p],f,all_triangles=True,epsilon=0)
 selfpairs=0
 for i,j in tree.overlap(tree):
  if i<j and not fset[i].intersection(fset[j]):selfpairs+=1
 ct={};cs={}
 for obj in ward:
  q,f=mesh_eval(obj);b=BVHTree.FromPolygons([Vector(v) for v in q],f,all_triangles=True,epsilon=0)
  ct[obj.name]=len(tree.overlap(b))
  if obj.name.startswith(('Wardrobe • physically separated leg fabric','Wardrobe • smoothly tailored collar and sleeves','Wardrobe • flared continuous woven tunic')):cs[obj.name]=principal_self(obj)
 belt,coat=belt_and_tunic_crosses()
 return dict(self_pairs=selfpairs,clothing_pairs=sum(ct.values()),cloth_self_pairs=sum(cs.values()),cloth_self_by_part=cs,by_part=ct,upper_drape_layer_pairs=upper_drape_cross(waist),belt_layer_pairs=belt,outer_tunic_layer_pairs=coat)
def clear():
 for pb in arm.pose.bones:
  pb.rotation_mode='XYZ';pb.rotation_euler=(0,0,0)
 bpy.context.view_layer.update()
def setrot(n,axis,angle):
 arm.pose.bones[n].rotation_euler[axis]=math.radians(angle)
def target(n,axis,deg,fix):
 clear();setrot(n,axis,deg)
 for p,a,d in fix:setrot(p,a,d)
 bpy.context.view_layer.update()
 return actual()
# Previous solved joint-angle candidates are only seeds. Re-evaluate
# against every new actual native mesh/contact gate before accepting.
previous={}
if (o/'contact_solver.json').exists():
 try:
  for t in json.load(open(o/'contact_solver.json')).get('tests',[]):
   previous[(t['primary'],t['degrees'],t['axis'])]=t['best']['correction']
 except (KeyError,ValueError):pass
report={'role':role,'baseline':actual(),'tests':[],'method':'Keep exact instructed primary joint rotation; evaluate bounded corrective degrees of freedom at parent shoulder/arm; choose minimal angular correction with zero actual mesh contact. If no solution, fail. No geometry hidden or shrunk.'}
if report['baseline']['self_pairs'] or report['baseline']['clothing_pairs'] or report['baseline']['cloth_self_pairs'] or report['baseline']['upper_drape_layer_pairs'] or report['baseline']['belt_layer_pairs'] or report['baseline']['outer_tunic_layer_pairs']:
 report['blocked_by_invalid_baseline']=True;(o/'contact_solver.json').write_text(json.dumps(report,indent=2));raise RuntimeError('Invalid native neutral contact baseline; repair actual source before pose solving')
for n,deg,axis in [('RForearm',17,0),('LUpperArm',13,2),('RForearm',-12,0)]:
 raw=target(n,axis,deg,[]);side=n[0];fixn=side+('Shoulder' if 'UpperArm' in n else 'UpperArm')
 candidates=[]
 # Reuse previous independently solved *angle candidates*, never previous
 # pass counts or geometry: actual new source contact is re-measured first.
 old=previous.get((n,deg,axis),[])
 if old and raw['self_pairs']+raw['clothing_pairs']+raw['cloth_self_pairs']+raw['upper_drape_layer_pairs']+raw['belt_layer_pairs']+raw['outer_tunic_layer_pairs']:
  val=target(n,axis,deg,old);candidates.append({'correction':old,'result':val,'source':'previous candidate independently retested'})
 seeded=any(c['result']['self_pairs']+c['result']['clothing_pairs']+c['result']['cloth_self_pairs']+c['result']['upper_drape_layer_pairs']+c['result']['belt_layer_pairs']+c['result']['outer_tunic_layer_pairs']==0 for c in candidates)
 # Try small real corrective motions. For a contact-free choice select minimal angle.
 for delta in ([] if seeded or raw['self_pairs']+raw['clothing_pairs']+raw['cloth_self_pairs']+raw['upper_drape_layer_pairs']+raw['belt_layer_pairs']+raw['outer_tunic_layer_pairs']==0 else [4,-4,8,-8,12,-12,18,-18,24,-24]):
  for fixaxis in (2,0,1):
   fix=[(fixn,fixaxis,delta)]
   val=target(n,axis,deg,fix)
   rec={'correction':fix,'result':val}
   candidates.append(rec)
   if val['self_pairs']==0 and val['clothing_pairs']==0 and val['cloth_self_pairs']==0 and val['upper_drape_layer_pairs']==0 and val['belt_layer_pairs']==0 and val['outer_tunic_layer_pairs']==0:break
  else:continue
  break
 def score(c):return (c['result']['self_pairs']+c['result']['clothing_pairs']+c['result']['cloth_self_pairs']+c['result']['upper_drape_layer_pairs']+c['result']['belt_layer_pairs']+c['result']['outer_tunic_layer_pairs'],sum(abs(x[2]) for x in c['correction']))
 best=min(candidates+ [{'correction':[],'result':raw}],key=score)
 # Two-axis parent correction retains original primary joint. Small combinatorial
 # search only over genuinely adjacent valid anatomy controls. If contact remains,
 # don't pretend that changing the target to a no-op is a success.
 if score(best)[0]:
  top=sorted(candidates,key=score)[:4]
  for seed in top:
   other=side+('Forearm' if 'UpperArm' in n else 'Shoulder')
   for extra in [4,-4,8,-8,12,-12]:
    for ax2 in [0,1,2]:
     correction=seed['correction']+[(other,ax2,extra)]
     val=target(n,axis,deg,correction);r={'correction':correction,'result':val};candidates.append(r)
     if score(r)<score(best):best=r
     if not score(best)[0]:break
    else:continue
    break
   if not score(best)[0]:break

 if not best['result']['self_pairs'] and not best['result']['clothing_pairs'] and not best['result']['cloth_self_pairs'] and not best['result']['upper_drape_layer_pairs'] and not best['result']['belt_layer_pairs'] and not best['result']['outer_tunic_layer_pairs']:
  target(n,axis,deg,best['correction'])
  # Persist actual corrected pose as a native action with exact primary angle.
  for pb in arm.pose.bones:pb.keyframe_insert(data_path='rotation_euler',frame=1,group=pb.name)
  arm.animation_data.action.name='Contact-safe '+n+' '+str(deg)+' deg'
  arm.animation_data.action.use_fake_user=True;arm.animation_data.action=None
 rec={'primary':n,'degrees':deg,'axis':axis,'raw':raw,'candidate_count':len(candidates),'best':best,'pass':not best['result']['self_pairs'] and not best['result']['clothing_pairs'] and not best['result']['cloth_self_pairs'] and not best['result']['upper_drape_layer_pairs'] and not best['result']['belt_layer_pairs'] and not best['result']['outer_tunic_layer_pairs']}
 report['tests'].append(rec);(o/'contact_solver.json').write_text(json.dumps(report,indent=2))
 print(n,deg,'raw',raw['self_pairs'],raw['clothing_pairs'],raw['cloth_self_pairs']+raw['upper_drape_layer_pairs']+raw['belt_layer_pairs']+raw['outer_tunic_layer_pairs'],'best',best['result']['self_pairs'],best['result']['clothing_pairs'],best['result']['cloth_self_pairs'],best['result']['upper_drape_layer_pairs'],best['result']['belt_layer_pairs'],best['result']['outer_tunic_layer_pairs'],best['correction'],flush=True)
clear()
bpy.ops.wm.save_as_mainfile(filepath=str(o/(role+'_contact_study.blend')),compress=True)
