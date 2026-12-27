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
arm=next(x for x in bpy.data.objects if x.type=='ARMATURE')
body=next(x for x in bpy.data.objects if x.type=='MESH' and x.name.startswith('Anatomy'))
ward=[x for x in bpy.data.objects if x.type=='MESH' and x.name.startswith(('Wardrobe','Royal','Envoy','Athlete'))]
def mesh_eval(obj):
 dg=bpy.context.evaluated_depsgraph_get();m=obj.evaluated_get(dg).data
 p=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',p)
 return p.reshape(-1,3),[tuple(f.vertices) for f in obj.data.polygons]
bp,bf=mesh_eval(body);fset=[set(x) for x in bf]
def actual():
 bpy.context.view_layer.update()
 p,f=mesh_eval(body);tree=BVHTree.FromPolygons([Vector(v) for v in p],f,all_triangles=False,epsilon=0)
 selfpairs=0
 for i,j in tree.overlap(tree):
  if i<j and not fset[i].intersection(fset[j]):selfpairs+=1
 ct={}
 for obj in ward:
  q,f=mesh_eval(obj);b=BVHTree.FromPolygons([Vector(v) for v in q],f,all_triangles=False,epsilon=0)
  ct[obj.name]=len(tree.overlap(b))
 return dict(self_pairs=selfpairs,clothing_pairs=sum(ct.values()),by_part=ct)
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
report={'role':role,'baseline':actual(),'tests':[],'method':'Keep exact instructed primary joint rotation; evaluate bounded corrective degrees of freedom at parent shoulder/arm; choose minimal angular correction with zero actual mesh contact. If no solution, fail. No geometry hidden or shrunk.'}
if report['baseline']['self_pairs'] or report['baseline']['clothing_pairs']:
 report['blocked_by_invalid_baseline']=True;(o/'contact_solver.json').write_text(json.dumps(report,indent=2));raise RuntimeError('Invalid native neutral contact baseline; repair actual source before pose solving')
for n,deg,axis in [('RForearm',17,0),('LUpperArm',13,2),('RForearm',-12,0)]:
 raw=target(n,axis,deg,[]);side=n[0];fixn=side+('Shoulder' if 'UpperArm' in n else 'UpperArm')
 candidates=[]
 # Try small real corrective motions. For a contact-free choice select minimal angle.
 for delta in ([] if raw['self_pairs']+raw['clothing_pairs']==0 else [4,-4,8,-8,12,-12,18,-18,24,-24]):
  for fixaxis in (2,0,1):
   fix=[(fixn,fixaxis,delta)]
   val=target(n,axis,deg,fix)
   rec={'correction':fix,'result':val}
   candidates.append(rec)
   if val['self_pairs']==0 and val['clothing_pairs']==0:break
  else:continue
  break
 def score(c):return (c['result']['self_pairs']+c['result']['clothing_pairs'],sum(abs(x[2]) for x in c['correction']))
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

 if not best['result']['self_pairs'] and not best['result']['clothing_pairs']:
  target(n,axis,deg,best['correction'])
  # Persist actual corrected pose as a native action with exact primary angle.
  for pb in arm.pose.bones:pb.keyframe_insert(data_path='rotation_euler',frame=1,group=pb.name)
  arm.animation_data.action.name='Contact-safe '+n+' '+str(deg)+' deg'
  arm.animation_data.action.use_fake_user=True;arm.animation_data.action=None
 rec={'primary':n,'degrees':deg,'axis':axis,'raw':raw,'candidate_count':len(candidates),'best':best,'pass':not best['result']['self_pairs'] and not best['result']['clothing_pairs']}
 report['tests'].append(rec);(o/'contact_solver.json').write_text(json.dumps(report,indent=2))
 print(n,deg,'raw',raw['self_pairs'],raw['clothing_pairs'],'best',best['result']['self_pairs'],best['result']['clothing_pairs'],best['correction'],flush=True)
clear()
bpy.ops.wm.save_as_mainfile(filepath=str(o/(role+'_contact_study.blend')),compress=True)
