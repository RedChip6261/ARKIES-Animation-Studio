"""Reopen animated native scene and check actual evaluated foot contact and cloth intersections."""
import bpy,sys,pathlib,json,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:];metrics=json.load(open(args[0]));out=pathlib.Path(args[1]);s=bpy.context.scene;arm=next(o for o in s.objects if o.type=='ARMATURE')
body=next(o for o in s.objects if o.type=='MESH'and 'integrated cc0' in o.name.lower())
shirt=next(o for o in s.objects if o.type=='MESH'and 'smoothly tailored collar' in o.name.lower());pants=next(o for o in s.objects if o.type=='MESH'and 'physically separated leg fabric' in o.name.lower())
shoes={side:[o for o in s.objects if o.type=='MESH' and o.name.startswith(side+' shoe •')]for side in ['L','R']}
def mesh(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();v=[e.matrix_world@x.co for x in m.vertices];f=[tuple(x.vertices)for x in m.polygons];e.to_mesh_clear();return v,f
def tree(o):
 v,f=mesh(o);return BVHTree.FromPolygons(v,f,all_triangles=False)
frames=list(range(1,289)) if len(args)>2 and args[2]=="--all" else [1,24,40,64,92,116,137,156,174,198,218,236,258,272,288]
results=[];maxdrift=0.;prev={}
for fr in range(1,289):
 s.frame_set(fr);bpy.context.view_layer.update()
 rec=metrics['frame_metrics'][fr-1]
 for side in ['L','R']:
  f=rec['feet'][side];A=arm.pose.bones[side+'Foot'].head.copy()
  if side in prev and f['plant'] and prev[side][1] and prev[side][2]==f['anchor']:maxdrift=max(maxdrift,(A-prev[side][0]).length*1000)
  prev[side]=(A,f['plant'],f['anchor'])
 if fr not in frames:continue
 T=tree(body);a=tree(shirt);b=tree(pants)
 z={side:min(v.z for o in shoes[side] for v in mesh(o)[0]) for side in ['L','R']}
 results.append({'frame':fr,'skin_shirt_pairs':len(T.overlap(a)),'skin_trouser_pairs':len(T.overlap(b)),'shirt_trouser_pairs':len(a.overlap(b)),'shoe_lowest_world_z':z,'max_penetration_ground_mm':max(0,max(-.020-v for v in z.values())*1000)})
 print(results[-1],flush=True)
r={'frames':288,'actual_reopened_max_plant_ankle_drift_mm':maxdrift,'sampled_native_garment_and_ground':results,'scope':f'reopened 288-frame pose gate, {len(frames)} actual body/cloth intersection samples; not whole-frame visual approval'}
out.write_text(json.dumps(r,indent=2));print('reopen foot drift',maxdrift,flush=True)
