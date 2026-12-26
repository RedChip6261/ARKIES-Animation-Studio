"""Evaluate critical contact geometry in the supplied *corrected* source. No rendering.
blender --factory-startup -b -t 1 -P inspect_contacts.py -- /path/to/base/sources /path/to/output.json
"""
import bpy,glob,os,json,sys,hashlib,collections
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
root,out=map(Path,sys.argv[sys.argv.index('--')+1:]);root=root.resolve();out=out.resolve()
res={}
def o(name):return bpy.data.objects[name].evaluated_get(bpy.context.evaluated_depsgraph_get())
def vertices(obj):return [obj.matrix_world@v.co for v in obj.data.vertices]
def bvh(obj):return BVHTree.FromPolygons(vertices(obj),[p.vertices[:] for p in obj.data.polygons if p.area>1e-12])
def pt(v):return [round(x,6) for x in v]
for name,frames in [('Thread',[25,48,65,75,82,94,120]),('Pour',[1,23,24,25,26,27,32,48,59,62,63,96]),('Cup',[18,31,52,71,89]),('Opening',[1,216])]:
 src=next(root.glob('*_'+name+'_*.blend'))
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False)
 s=bpy.context.scene;rows=[];res[name]={'sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'portrait_or_lamp_assets':[ob.name for ob in s.objects if any(k in ob.name.lower() for k in ('portrait','father','lamp','framed painting'))],'frames':rows}
 for f in frames:
  s.frame_set(f);bpy.context.view_layer.update()
  rig=o('Krishna actual source native rig');pb=rig.pose.bones
  def b(n,tip=False):return rig.matrix_world@(pb[n].tail if tip else pb[n].head)
  up=(b('Head')-b('Pelvis')).normalized();forward=(b('FarThigh',True)+b('NearThigh',True)-b('FarThigh')-b('NearThigh')).normalized()
  right=forward.cross(up).normalized()
  near=b('NearHand');far=b('FarHand');far_right=(b('FarUpperArm')-b('NearUpperArm')).dot(right)
  cup=o('Buttermilk cup');milk=o('Buttermilk inside cup');pot=o('Pouring pitcher');cuppts=vertices(cup);milkpts=vertices(milk)
  inv=cup.matrix_world.inverted();local=[inv@v for v in milkpts]
  r={'f':f,'cup_xyz':pt(cup.matrix_world.translation),'pitcher_xyz':pt(pot.matrix_world.translation),'liquid':not milk.hide_render,'cup_liquid_crossings':len(bvh(cup).overlap(bvh(milk))),'liquid_height_mm':local[0].z*1000,'liquid_radius_mm':max(v.xy.length for v in local)*1000,'far_right_offset_mm':far_right*1000}
  if name=='Thread':
   hero=o('E002 / 008 • animated geometry');ds=hero.data; colors=ds.color_attributes[0].data
   assert ds.color_attributes[0].domain=='POINT'
   # Select the dark red-black band in the forearm neighborhood. Compare both wrists.
   xyz=vertices(hero);allblack=[i for i,v in enumerate(colors) if max(v.color[:3])<.012 and v.color[0]>v.color[2]]
   black=[xyz[i] for i in allblack if min((xyz[i]-near).length,(xyz[i]-far).length)<.08]
   r['dark_wrist_vertices']=len(black);r['far_dark_count']=sum((x-far).length<.08 for x in black);r['near_dark_count']=sum((x-near).length<.08 for x in black)
   if black:
    center=sum(black,Vector((0,0,0)))/len(black)
    r['dark_centroid']=pt(center);r['far_wrist_mm']=(center-far).length*1000;r['near_wrist_mm']=(center-near).length*1000
    elder=bvh(o('Lakshmi unique elderly female body'));r['min_dark_elder_surface_mm']=min(elder.find_nearest(x)[3] for x in black)*1000
  elif name=='Pour':
   st=o('Actual buttermilk from pitcher spout');r['stream_visible']=not st.hide_render
   if not st.hide_render:
    stream=[inv@v for v in vertices(st)]; tip=min(x.z for x in stream)
    lower=[x for x in stream if x.z<=tip+.0008]
    r['lowest_mesh_to_fill_mm']=(tip-local[0].z)*1000;r['lowest_mesh_radial_max_mm']=max(v.xy.length for v in lower)*1000
    r['stream_cup_crossings']=len(bvh(cup).overlap(bvh(st)));r['stream_milk_crossings']=len(bvh(milk).overlap(bvh(st)))
    lip=bvh(o('Pitcher lip'));r['min_lip_to_stream_mm']=min(lip.find_nearest(x)[3] for x in vertices(st))*1000
  elif name=='Cup':
   r['headbase_minus_rim_z_mm']=(b('Head').z-max(w.z for w in cuppts))*1000
   r['pitcher_floor_gap_mm']=(min(w.z for w in vertices(pot))-max(w.z for w in vertices(o('Buttermilk work stool'))))*1000
  rows.append(r)
 print(name,rows[len(rows)//2],flush=True)
 out.write_text(json.dumps(res,indent=1))
