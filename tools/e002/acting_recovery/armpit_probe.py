import bpy,math,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;s=bpy.context.scene;s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100
o=bpy.data.objects['Lakshmi connected fitted blouse'];base=o.shape_key_add(name='Basis',from_mix=False);key=o.shape_key_add(name='Underarm tailored connected fold relaxation',from_mix=False)
# Outward local surface displacement only; no detached fabric patches and no saree/border edits.
for i,v in enumerate(o.data.vertices):
 x,y,z=v.co
 w=math.exp(-((x+.130)/.023)**2-((y-.010)/.038)**2-((z-1.109)/.045)**2)
 if x>-.075 or w<.05:w=0
 key.data[i].co=v.co+v.normal*(.012*w)
cam=s.camera
for x in (cam,cam.data):
 if x.animation_data:x.animation_data_clear()
cam.location=Vector((-.88,-.48,1.37));cam.rotation_mode='QUATERNION';cam.rotation_quaternion=(Vector((-.03,-.29,1.26))-cam.location).to_track_quat('-Z','Y');cam.data.lens=41.5
def bvh(n,dg):
 ob=bpy.data.objects[n];ev=ob.evaluated_get(dg);m=ev.to_mesh();v=[ev.matrix_world@v.co for v in m.vertices];p=[tuple(x.vertices)for x in m.polygons];t=BVHTree.FromPolygons(v,p);ev.to_mesh_clear();return t
targets=['Lakshmi unique elderly female body','Lakshmi master collision reference • full unmasked skin','Lakshmi continuous woven saree ribbon','E002 / 008 • animated geometry']
rows=[]
for f in [72,128,198,216]:
 s.frame_set(f);bpy.context.view_layer.update();fr=cam.data.view_frame(scene=s);lox=min(x.x for x in fr);hix=max(x.x for x in fr);loy=min(x.y for x in fr);hiy=max(x.y for x in fr);zz=fr[0].z
 for val in [0,.33,.67,1.]:
  key.value=val;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();bl=bvh(o.name,dg);over={n:len(bl.overlap(bvh(n,dg)))for n in targets}
  ray=[] 
  for x,y in [(35,410),(45,410),(35,425),(45,425),(55,395),(45,395)]:
   vec=Vector((lox+(hix-lox)*(x+.5)/270,hiy-(hiy-loy)*(y+.5)/480,zz));d=(cam.matrix_world.to_3x3()@vec).normalized();hit,loc,normal,idx,ob,m=s.ray_cast(dg,cam.matrix_world.translation,d)
   ray.append({'xy':[x,y],'object':ob.name if hit else 'MISS','distance_mm':(loc-cam.matrix_world.translation).length*1000 if hit else None})
  rows.append({'frame':f,'weight':val,'overlap':over,'rays':ray});print(f,val,over,[(x['xy'],round(x['distance_mm'],1))for x in ray],flush=True)
(P/'armpit_probe.json').write_text(json.dumps(rows,indent=2))
