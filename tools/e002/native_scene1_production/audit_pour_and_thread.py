import bpy,sys,math,json,numpy as np,hashlib,time
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent
src=P.parent/'motion/pour_contact/E002_Native_Pour_Final_Review.blend'
candidate=P/'E002_Pour_Liquid_Contained_Candidate.blend'
thread=P.parent/'motion/organic_contact/E002_Organic_Arm_Contact_Final_Review.blend'
def mesh(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();m.calc_loop_triangles()
 vv=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',vv.ravel());M=np.array(ev.matrix_world);v=vv@M[:3,:3].T+M[:3,3]
 ff=np.empty((len(m.loop_triangles),3),np.int32);m.loop_triangles.foreach_get('vertices',ff.ravel());ev.to_mesh_clear()
 return v,ff
def bvh(v,f):
 ix,inv=np.unique(f,return_inverse=True);return BVHTree.FromPolygons(v[ix].tolist(),inv.reshape(-1,3).tolist(),all_triangles=True)
def overlaps(A,B):
 av,af=A;bv,bf=B;mn=av.min(0)-1e-7;mx=av.max(0)+1e-7
 q=bv[bf];f=bf[(q.max(1)>=mn).all(1)&(q.min(1)<=mx).all(1)]
 return len(bvh(av,af).overlap(bvh(bv,f))) if len(f) else 0
def hash_nonmilk():
 s=bpy.context.scene;out={}
 for o in s.objects:
  if o.name=='Buttermilk inside cup':continue
  # hash native transforms, animation fcurves, shape keys and vertex basis data.
  h=hashlib.sha256()
  def feed(q):h.update(repr(q).encode())
  feed((o.name,o.type,o.parent.name if o.parent else None,tuple(tuple(k) for k in o.matrix_parent_inverse),o.hide_render,o.hide_viewport))
  if o.type=='MESH':
   m=o.data;v=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',v);h.update(v.tobytes())
   for k in m.shape_keys.key_blocks if m.shape_keys else []:
    vv=np.empty(len(k.data)*3,np.float32);k.data.foreach_get('co',vv);h.update(k.name.encode());h.update(vv.tobytes())
  for a in [o,o.data,getattr(o.data,'shape_keys',None)]:
   act=a.animation_data.action if a and a.animation_data and a.animation_data.action else None
   if act:
    for fc in act.fcurves:
     feed((fc.data_path,fc.array_index,fc.extrapolation))
     for k in fc.keyframe_points:feed((tuple(k.co),k.interpolation,tuple(k.handle_left),tuple(k.handle_right),k.handle_left_type,k.handle_right_type))
  out[o.name]=h.hexdigest()
 return out
# original source loaded by command line; before/after actual named content/action hash.
old=hash_nonmilk()
bpy.ops.wm.open_mainfile(filepath=str(candidate),load_ui=False)
new=hash_nonmilk()
changed=[n for n in sorted(set(old)|set(new)) if old.get(n)!=new.get(n)]
print('ACTION_MESH_PRESERVATION',len(old),len(new),'changed',changed,flush=True)
s=bpy.context.scene
milk=bpy.data.objects['Buttermilk inside cup'];cup=bpy.data.objects['Buttermilk cup'];pot=bpy.data.objects['Pouring pitcher'];st=bpy.data.objects['Actual buttermilk from pitcher spout']
targets=[o for o in s.objects if o.name.startswith(('Lakshmi unique elderly female body','Lakshmi master collision reference','Lakshmi continuous woven','Lakshmi connected fitted blouse')) and not o.hide_render or o.name.endswith('animated geometry') or 'aged brass bangle' in o.name]
# collision proxy may intentionally be hidden render: explicitly include it for actual skin.
pr=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'))
if pr not in targets:targets.append(pr)
keep=set(targets+[milk,cup,pot,st])
for o in list(keep):
 p=o.parent
 while p is not None:keep.add(p);p=p.parent
for o in s.objects:
 if o.type not in ('ARMATURE','EMPTY') and o not in keep:o.hide_viewport=True
bpy.context.view_layer.update();print('targets',[o.name for o in targets],flush=True)
rows=[];start=time.monotonic()
for f in range(1,97):
 s.frame_set(f);bpy.context.view_layer.update()
 if milk.hide_render:rows.append({'frame':f,'hidden':True,'overlaps':{},'pass':True});continue
 M=mesh(milk);ov={o.name:overlaps(M,mesh(o)) for o in targets};row={'frame':f,'hidden':False,'overlaps':ov,'pass':not any(ov.values())};rows.append(row)
 if f%8==0 or not row['pass']:print('MILK_ACTOR',f,ov,'elapsed',round(time.monotonic()-start,1),flush=True)
 if f%8==0:(P/'pour_milk_actor_audit_partial.json').write_text(json.dumps(rows,indent=2))
(P/'pour_milk_actor_audit.json').write_text(json.dumps({'changed_nonmilk':changed,'frames':rows},indent=2))
print('MILK_ACTOR_RESULT',sum(q['pass']for q in rows),len(rows),flush=True)
# inspect original thread prop states at native endpoints and middle. Milk level should
# remain in cup; if pot/cup overlap or disk cuts wall, it is a distinct continuity defect.
bpy.ops.wm.open_mainfile(filepath=str(thread),load_ui=False)
s=bpy.context.scene;cup=bpy.data.objects['Buttermilk cup'];milk=bpy.data.objects['Buttermilk inside cup'];pot=bpy.data.objects['Pouring pitcher'];lip=bpy.data.objects['Pitcher lip'];handle=bpy.data.objects['Pitcher handle'];stool=bpy.data.objects['Buttermilk work stool']
keep=set([cup,milk,pot,lip,handle,stool]);
for o in s.objects:
 if o.type not in ('ARMATURE','EMPTY')and o not in keep:o.hide_viewport=True
bpy.context.view_layer.update();rows=[]
for frame in [25,48,72,96,120]:
 s.frame_set(frame);bpy.context.view_layer.update();C=mesh(cup);M=mesh(milk);D=mesh(pot);S=mesh(stool);L=mesh(lip);H=mesh(handle);inv=np.array(cup.matrix_world.inverted());ml=M[0]@inv[:3,:3].T+inv[:3,3];cl=C[0]@inv[:3,:3].T+inv[:3,3];row={'frame':frame,'cup_pos':list(cup.matrix_world.translation),'pot_pos':list(pot.matrix_world.translation),'milk_local_z':float(ml[:,2].mean()),'milk_plane_span_mm':float(np.ptp(ml[:,2])*1000),'milk_radius_mm':float(np.linalg.norm(ml[:,:2],axis=1).max()*1000),'rim_z':float(cl[:,2].max()),'milk_cup_cross':overlaps(M,C),'pot_cup_cross':overlaps(D,C)+overlaps(L,C)+overlaps(H,C),'cup_stool_cross':overlaps(C,S),'pot_stool_cross':overlaps(D,S),'cup_bottom_gap_mm':float((C[0][:,2].min()-S[0][:,2].max())*1000),'pot_bottom_gap_mm':float((D[0][:,2].min()-S[0][:,2].max())*1000)};rows.append(row);print('THREAD_PROP',row,flush=True)
(P/'thread_prop_audit.json').write_text(json.dumps(rows,indent=2))
