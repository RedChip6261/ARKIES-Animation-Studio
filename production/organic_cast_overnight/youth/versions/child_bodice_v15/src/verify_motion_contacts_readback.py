"""Reopen final native action library, evaluate actual Blender loop triangles
at every existing motion keyframe/interpolation frame, not alternate polygon
triangulation; compare exact geometry packets to the rendered source."""
import bpy,sys,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
role=sys.argv[sys.argv.index('--')+1];root=Path(__file__).resolve().parents[1];o=root/'output'/role
r=json.load(open(o/'native.json'));source=np.load(o/'native_eval.npz')
arm=next(x for x in bpy.data.objects if x.type=='ARMATURE');body=next(x for x in bpy.data.objects if x.type=='MESH' and x.name.startswith('Anatomy'))
ward=[x for x in bpy.data.objects if x.type=='MESH' and x.name.startswith(('Wardrobe','Royal','Envoy','Athlete'))]
def evalmesh(obj):
 m=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;m.calc_loop_triangles();p=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',p);p=p.reshape(-1,3);f=[tuple(x.vertices)for x in m.loop_triangles]
 return p,f,BVHTree.FromPolygons([Vector(v)for v in p],f,all_triangles=True,epsilon=0)
def nonadj(T,f):
 sets=[set(x)for x in f];return int(sum(i<j and not sets[i].intersection(sets[j])for i,j in T.overlap(T)))
for ob in bpy.data.objects:
 if ob.type=='MESH' and ob.data.shape_keys:
  for k in ob.data.shape_keys.key_blocks:
   if k.name!='Basis':k.value=0
count=0;report=[]
for motion in json.load(open(o/'motion_frame_contacts.json')):
 if motion['pass_frames']!=25:continue
 arm.animation_data.action=bpy.data.actions[motion['action']]
 for frame in range(1,26):
  bpy.context.scene.frame_set(frame);bpy.context.view_layer.update();bp,bf,B=evalmesh(body);skin=nonadj(B,bf);cc={};cs={}
  for ob in ward:
   _,f,T=evalmesh(ob);cc[ob.name]=len(B.overlap(T))
   if ob.name.startswith(('Wardrobe • physically separated leg fabric','Wardrobe • smoothly tailored collar and sleeves','Wardrobe • flared continuous woven tunic')):cs[ob.name]=nonadj(T,f)
  P=source['p'].copy()
  for n,a,v,*_ in r['sections']:
   m=bpy.data.objects[n].evaluated_get(bpy.context.evaluated_depsgraph_get()).data;p=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',p);P[a:a+v]=p.reshape(-1,3)
  expected=np.load(root/'work'/('motionframes_'+role)/f'{count:04d}.npy');err=float(np.abs(P-expected).max())
  report.append({'action':motion['action'],'frame':frame,'skin_self_triangle_pairs':skin,'body_cloth_triangle_pairs':sum(cc.values()),'principal_cloth_self_triangle_pairs':sum(cs.values()),'by_part':cc,'max_render_packet_error_m':err,'pass':not(skin+sum(cc.values())+sum(cs.values())) and err<1.e-7})
  count+=1
 result=sum(x['pass'] for x in report if x['action']==motion['action']);print(motion['action'],result,'/25 exact triangles',flush=True)
(o/'motion_triangle_reaudit.json').write_text(json.dumps({'role':role,'source_geometry_sha256':r['geometrySHA'],'frames':report,'pass_frames':sum(x['pass']for x in report),'total_frames':len(report),'scope':'Actual reopened native loop-triangle contact checks and exact prior rendered frame packet match'},indent=2))
