"""Local E002 directed cut only. Supply Blender 4.3.2 -b <corrected cup> -P cup_patch.py -- /path/to/new_directory.
Uses the same 59 mm fill and stool transform as the corrected thread shot, without touching the cup grip or camera.
"""
import bpy, json, sys, pathlib, hashlib, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from array import array
DIR=pathlib.Path(sys.argv[sys.argv.index('--')+1]).resolve()
DIR.mkdir(exist_ok=True,parents=True)
START,END=18,89
C='Buttermilk cup'; M='Buttermilk inside cup'; P='Pouring pitcher'; S='Buttermilk work stool'
ACTORS=('E002 / 008 • animated geometry','Lakshmi unique elderly female body','Lakshmi continuous woven saree ribbon','Lakshmi connected fitted blouse','Lakshmi waist wrap and gravity pleats')
PITCHER=(P,'Pitcher lip','Pitcher handle')
TARGET=(.2675,-.61,.6527)
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def matrix(m):return [[round(v,8) for v in row] for row in m]
def geometry(name,dg):
 o=bpy.data.objects[name].evaluated_get(dg)
 d=o.to_mesh() if o.type=='CURVE' else o.data
 xyz=[o.matrix_world@v.co for v in d.vertices]
 # Drop zero-area triangles at the pivot of the lathed base.
 polys=[p.vertices[:] for p in d.polygons if p.area>1e-14]
 if o.type=='CURVE': o.to_mesh_clear()
 return xyz,BVHTree.FromPolygons(xyz,polys)
def same_motion():
 s=bpy.context.scene; data={}
 for f in range(START,END+1):
  s.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  d=hashlib.sha256()
  for name in ACTORS:
   o=bpy.data.objects[name].evaluated_get(dg);mesh=o.data
   vec=array('f',[0])*(len(mesh.vertices)*3);mesh.vertices.foreach_get('co',vec)
   d.update(vec.tobytes());d.update(str(matrix(o.matrix_world)).encode())
  cam=s.camera;cup=bpy.data.objects[C]
  d.update(str((matrix(cam.matrix_world),cam.data.lens,matrix(cup.matrix_world))).encode())
  data[f]=d.hexdigest()
 return data
def repair():
 s=bpy.context.scene;s.frame_set(START);o=bpy.data.objects
 assert o[M].parent==o[C] and o[P].animation_data is None and o[P].parent is None
 assert all(o[ch].parent==o[P] for ch in PITCHER[1:])
 cup=o[C];milk=o[M]; lb=milk.data.shape_keys.key_blocks
 # Inner surface goes from radius 27mm at z=18mm to 45mm at z=88mm (48 facets).
 profile=sorted(set((round(v.co.z,5),round(v.co.xy.length,5)) for v in cup.data.vertices))
 assert (.018,.027) in profile and (.088,.045) in profile
 height=.059; radius=(.027+(.045-.027)*(height-.018)/(.088-.018))*math.cos(math.pi/48)-.0004
 assert abs(radius-.03706247)<2e-7
 originals={}
 # Determine active shapes from the directed take. From f53 onward the source
 # holds a previous flat fill key and leaves obsolete sip keys unused.
 action=milk.data.shape_keys.animation_data.action
 active={}
 for f in range(START,END+1):
  fc=[c for c in action.fcurves if c.data_path.startswith('key_blocks') and abs(c.evaluate(f))>.00001]
  assert len(fc)==1 and abs(fc[0].evaluate(f)-1)<.00001
  active[f]=fc[0].data_path.split('"')[1]
 assert all('Stable liquid plane' in k for k in active.values()),active
 for f in sorted({int(k[-3:]) for k in active.values()}):
  key=lb[f'Stable liquid plane {f:03d}']
  old=max(v.co.xy.length for v in key.data)
  assert abs(old-.0401)<.0001 and all(abs(v.co.z-.06)<1e-5 for v in key.data)
  originals[f]=(old,key.data[0].co.z)
  for v in key.data:
   v.co.x*=radius/old;v.co.y*=radius/old;v.co.z=height
 milk.data.update();o[P].location=TARGET
 s.frame_set(START+1);s.frame_set(START);bpy.context.view_layer.update()
 return {'active_fill_keys':active,'old_radius_mm':1000*originals[START][0],'old_fill_mm':1000*originals[START][1],'new_fill_mm':height*1000,'new_radius_mm':radius*1000,'pitcher_xyz_m':TARGET}
def verify(frames):
 s=bpy.context.scene; rows=[]
 for f in frames:
  s.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  o=bpy.data.objects; cup=o[C]; cw=cup.matrix_world; inv=cw.inverted()
  cuppts,cb=geometry(C,dg);milkw,mb=geometry(M,dg)
  milk=[inv@v for v in milkw]
  q={k:geometry(k,dg) for k in PITCHER}
  stool,sb=geometry(S,dg)
  pitcher_min=min(v.z for v in q[P][0]);delta=pitcher_min-max(v.z for v in stool)
  bottom=[v for v in q[P][0] if v.z<pitcher_min+.004]
  support_margin=min(min(v[i]-min(a[i] for a in stool),max(a[i] for a in stool)-v[i]) for v in bottom for i in (0,1))
  def plane(pts):return (max(v.z for v in pts)-min(v.z for v in pts))*1e3
  checks={'frame':f,'cup_wall_crossings':len(cb.overlap(mb)),'pitcher_stool_crossings':sum(len(pb.overlap(sb)) for _,pb in q.values()),'pitcher_cup_crossings':sum(len(pb.overlap(cb)) for _,pb in q.values()),'actor_pitcher_crossings':{},'stool_vertical_gap_mm':delta*1000,'support_margin_mm':support_margin*1000,'world_plane_spread_mm':plane(milkw),'liquid_height_mm':milk[0].z*1000,'liquid_radius_mm':max(v.xy.length for v in milk)*1000,'pitcher_error_mm':(o[P].matrix_world.translation-Vector(TARGET)).length*1e3}
  for name in ACTORS+tuple(v.name for v in s.objects if 'aged brass bangle' in v.name):
   actor=o[name].evaluated_get(dg)
   if actor.hide_render:continue
   bounds=[actor.matrix_world@Vector(v) for v in actor.bound_box]
   lo=[min(v[i] for v in bounds) for i in range(3)];hi=[max(v[i] for v in bounds) for i in range(3)]
   candidates=[pb for pts,pb in q.values() if all(max(v[i] for v in pts)>=lo[i] and min(v[i] for v in pts)<=hi[i] for i in range(3))]
   if candidates:
    ab=BVHTree.FromObject(o[name],dg)
    if matrix(actor.matrix_world)!=matrix(__import__('mathutils').Matrix.Identity(4)):ab=geometry(name,dg)[1]
    checks['actor_pitcher_crossings'][name]=sum(len(pb.overlap(ab)) for pb in candidates)
   else:checks['actor_pitcher_crossings'][name]=0
  rig=o['Krishna actual source native rig'];head=rig.matrix_world@rig.pose.bones['Head'].head
  checks['head_base_to_rim_vertical_mm']=(head.z-max(w.z for w in cuppts))*1000
  checks['ok']=(checks['cup_wall_crossings']==checks['pitcher_stool_crossings']==checks['pitcher_cup_crossings']==sum(checks['actor_pitcher_crossings'].values())==0 and checks['world_plane_spread_mm']<.01 and abs(checks['liquid_height_mm']-59)<.01 and abs(checks['liquid_radius_mm']-37.06247)<.01 and checks['pitcher_error_mm']<.001 and .19<checks['stool_vertical_gap_mm']<.21 and checks['support_margin_mm']>5 and checks['head_base_to_rim_vertical_mm']>100)
  rows.append(checks)
  if f in (18,36,52,72,89): print('verify',checks,flush=True)
 return rows

def motion_hash():
 # No per-pose rerender. Compare all source actions, rig and actor inputs,
 # including absolute shape-key coordinates, across save and reopen.
 sig=hashlib.sha256()
 def add(v):sig.update(str(v).encode())
 def pts(p):
  v=array('f',[0])*(len(p)*3);p.foreach_get('co',v);sig.update(v.tobytes())
 for obj in sorted([bpy.data.objects[n] for n in ACTORS+(C,)],key=lambda a:a.name):
  add(obj.name);pts(obj.data.vertices)
  if obj.data.shape_keys:
   for k in obj.data.shape_keys.key_blocks:add(k.name);pts(k.data)
 for a in sorted([a for a in bpy.data.actions if a.users],key=lambda a:a.name):
  add(a.name)
  for fc in a.fcurves:
   add((fc.data_path,fc.array_index))
   for field in ('co','handle_left','handle_right'):
    v=array('f',[0])*(2*len(fc.keyframe_points));fc.keyframe_points.foreach_get(field,v);sig.update(v.tobytes())
 return sig.hexdigest()
def main():
 src=pathlib.Path(bpy.data.filepath);out=DIR/'cup.blend'
 assert src!=out and not out.exists() and 'NoSip' in src.name
 orig=sha(src);before=motion_hash()
 print('Motion digest',before,flush=True)
 settings=repair()
 print('active key',settings['active_fill_keys'][89],flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,copy=True,relative_remap=False)
 bpy.ops.wm.open_mainfile(filepath=str(out),load_ui=False)
 after=motion_hash()
 print('Motion digest',after,flush=True)
 props=validate_props()
 print('72 complete',flush=True)
 rows=verify([18,52,89])
 report={'blender':bpy.app.version_string,'base_sha256':orig,'output_sha256':sha(out),'settings':settings,'preserved_actor_shape_inputs_cup_and_action_curves':before==after,'actor_action_hashes':[before,after],'rows':props,'actor_checks':rows,'pass':all(r['ok'] for r in rows) and len(props)==72 and before==after}
 (DIR/'cup_patch_qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=1))
 print('Verified',len(props),'pass',report['pass'],'actors equal',before==after,flush=True)
 assert report['pass']

def validate_props():
 rows=[];oset=bpy.data.objects;sc=bpy.context.scene
 tmp=bpy.data.scenes.new('Transient fluid and support evaluation')
 for n in (C,M,S)+PITCHER:tmp.collection.objects.link(oset[n])
 bpy.context.window.scene=tmp
 for i in range(START,END+1):
  tmp.frame_set(i);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  c,t=geometry(C,dg);w,m=geometry(M,dg);sv,st=geometry(S,dg)
  ip=oset[C].matrix_world.inverted();vl=[ip@v for v in w]
  vv=[geometry(n,dg) for n in PITCHER]
  gap=(min(v.z for v in vv[0][0])-max(v.z for v in sv))*1000.
  z=vl[0].z*1000;radius=max(v.xy.length for v in vl)*1000
  hit=[len(t.overlap(m)),sum(len(st.overlap(g)) for _,g in vv),sum(len(t.overlap(g)) for _,g in vv)]
  plane=(max(v.z for v in w)-min(v.z for v in w))*1000
  rows.append(dict(f=i,liquid_height_mm=z,radius_mm=radius,gap_mm=gap,hits=hit,plane_mm=plane))
  assert abs(z-59)<.01 and abs(radius-37.06247)<.01 and abs(gap-.2)<.01 and not any(hit) and abs(plane)<.01,rows[-1]
 bpy.context.window.scene=sc;bpy.data.scenes.remove(tmp)
 return rows
if __name__=='__main__':main()
