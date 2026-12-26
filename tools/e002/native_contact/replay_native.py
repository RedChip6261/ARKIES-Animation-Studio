"""Independent native action replay, with actual framewise triangle gates.
Load the saved .blend (not the authoring rig Python state), evaluate each
native Blender frame. Keep all original production modifier states enabled.
"""
import bpy,sys,json,math,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
s=bpy.context.scene;assert s.render.fps==24 and s.frame_start==1 and s.frame_end==120
s.frame_set(1);bpy.context.view_layer.update()
r=next(o for o in s.objects if o.type=='ARMATURE');body=next(o for o in s.objects if o.name.startswith('Lakshmi unique'));hero=next(o for o in s.objects if o.name.endswith('animated geometry'))
assert r.animation_data and r.animation_data.action
assert not any(m.type=='MESH_CACHE' for m in hero.modifiers)
def mesh(o):
 dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles()
 vs=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',vs);mat=np.array(e.matrix_world,dtype=np.float64);v=vs.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]
 fs=np.empty(len(m.loop_triangles)*3,dtype=np.int32);m.loop_triangles.foreach_get('vertices',fs);f=fs.reshape(-1,3);e.to_mesh_clear();return v,f
def make(v,f):
 ids,inv=np.unique(f,return_inverse=True);return BVHTree.FromPolygons(v[ids].tolist(),inv.reshape(-1,3).tolist(),all_triangles=True)
kv,kf=mesh(hero);kb=make(kv,kf)
names={g.index:g.name for g in body.vertex_groups}
def ids(*tags,threshold=.3):return [v.index for v in body.data.vertices if any(names[g.group].startswith(tags) and g.weight>threshold for g in v.groups)]
handids={sd:ids(sd+'-hand',sd+'-finger-',sd+'-forearm')for sd in 'lr'}
fingerids={(sd,i):ids(f'{sd}-finger-{i}-',threshold=.45) for sd in 'lr' for i in range(1,6)}
props=json.load(open('cache/props.json'))[0];knot=Vector((props['knot'][0]*.003,-props['knot'][2]*.003,props['knot'][1]*.003))
rows=[];old=None
for f in range(1,121):
 s.frame_set(f);bpy.context.view_layer.update();v,faces=mesh(body)
 hand={sd:faces[np.any(np.isin(faces,handids[sd]),axis=1)]for sd in 'lr'}
 hb={sd:make(v,hand[sd])for sd in 'lr'}
 rec={'frame':f,'l':len(hb['l'].overlap(kb)),'r':len(hb['r'].overlap(kb)),'elder_interhand':len(hb['l'].overlap(hb['r'])),'interdigits':{}}
 for sd in 'lr':
  fs=[faces[np.all(np.isin(faces,fingerids[(sd,i)]),axis=1)]for i in range(1,6)];bs=[make(v,t)for t in fs]
  for i in range(5):
   for j in range(i+1,5):
    n=sum(not bool(set(fs[i][a])&set(fs[j][b]))for a,b in bs[i].overlap(bs[j]))
    if n:rec['interdigits'][sd+str(i+1)+'/'+str(j+1)]=n
 # Per-frame positions and actual wrist velocity: continuity (no teleport)
 ws={sd:list(r.matrix_world@r.pose.bones[sd+'-hand'].head)for sd in 'lr'}
 rec['wrist_world']=ws
 if old:rec['delta_mm']={sd:1000*(Vector(ws[sd])-Vector(old[sd])).length for sd in 'lr'}
 old=ws
 # Sample clothing contact as scoped additional warning, not passed as
 # dynamic cloth: separate cloth correction must still be integrated.
 if f in (1,24,40,48,64,90,106,120):
  rec['elder_hand_to_garment']={}
  for ob in s.objects:
   if ob.type!='MESH' or not ob.name.startswith(('Lakshmi connected fitted blouse','Lakshmi continuous woven saree ribbon')):continue
   ov,of=mesh(ob);cb=make(ov,of);rec['elder_hand_to_garment'][ob.name]={sd:len(hb[sd].overlap(cb))for sd in 'lr'}
 rows.append(rec);print('REPLAY',f,rec['l'],rec['r'],rec['elder_interhand'],rec['interdigits'],flush=True)
bad=[x['frame']for x in rows if x['l']+x['r']+x['elder_interhand']+sum(x['interdigits'].values())]
Path('replay_contact_qa.json').write_text(json.dumps({'native_action':r.animation_data.action.name,'frames':len(rows),'fps':24,'bad_contact_frames':bad,'scope':'Reloaded saved .blend with all original modifier states, actual skin mesh, exact frozen target and no excluded crossings. Adjacent topologically shared digit triangles only excluded. Garment contact is sampled warning, not a garment pass.','rows':rows},indent=2))
# Fixed alternate actual camera, no changing geometry/visibility.
s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100;s.cycles.samples=12;s.cycles.use_denoising=False
cam=s.camera;cam.animation_data_clear();cam.data.animation_data_clear();cam.data.sensor_fit='VERTICAL';cam.rotation_mode='QUATERNION'
for angle,dr in [('opposite',Vector((.45,-.70,.44))),('upper',Vector((-.22,-.40,.85)))]:
 cam.location=knot+dr;target=knot+Vector((.03,0,.035));cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y');cam.data.lens=50
 for f in (1,36,60,103):
  s.frame_set(f);s.render.filepath=str(Path.cwd()/f'replay_{angle}_{f:03}.png');bpy.ops.render.render(write_still=True)
if bad:raise RuntimeError('Reloaded native action contains interpenetration')
