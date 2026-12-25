import bpy, json, math, os, sys
from mathutils import Vector
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]; inp=Path(args[0]); out=Path(args[1]); out.mkdir(parents=True,exist_ok=True)
data=json.loads(inp.read_text());bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=False;s.render.resolution_x=320;s.render.resolution_y=450;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.film_transparent=False;s.render.threads_mode='FIXED';s.render.threads=2;s.world.color=(0.22,0.22,0.22)
cam_data=bpy.data.cameras.new('proof');cam=bpy.data.objects.new('proof',cam_data);s.collection.objects.link(cam);s.camera=cam;cam_data.type='ORTHO'
def aim(obj,where):obj.rotation_euler=(Vector(where)-obj.location).to_track_quat('-Z','Y').to_euler()
for name,loc,power,size in [('key',(3,-4,5),250,4),('fill',(-3,-2,2),130,4),('rim',(0,3,4),200,3)]:
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=loc;aim(o,(0,0,1))
for i in data:
 if i['id']=='krishna':continue
 v=i['positions'];verts=[(v[k],-v[k+2],v[k+1]) for k in range(0,len(v),3)];mesh=bpy.data.meshes.new(i['id']);mesh.from_pydata(verts,[],[(k,k+1,k+2) for k in range(0,len(verts),3)]);mesh.update();o=bpy.data.objects.new(i['id'],mesh);s.collection.objects.link(o);mat=bpy.data.materials.new(i['id']);mat.diffuse_color=(0.56,0.42,0.32,1);o.data.materials.append(mat)
 if 'regions' in i:
  palette={'shiva':[(.035,.025,.018,1),(.87,.29,.055,1),(.42,.16,.065,1)],'tata':[(.72,.72,.68,1),(.22,.27,.34,1),(.58,.50,.39,1)],'lakshmi':[(.80,.78,.73,1),(.13,.33,.18,1),(.15,.36,.22,1)]}
  for nm,color in zip(['hair','cloth','lowerCloth'],palette[i['id']]):
   m=bpy.data.materials.new(i['id']+'-'+nm);m.diffuse_color=color;o.data.materials.append(m);start,end=i['regions'][nm];slot=len(o.data.materials)-1
   for q in mesh.polygons:
    if start<=q.vertices[0]<end:q.material_index=slot
  ns=i.get('normals');
  if ns:
   for poly in mesh.polygons:poly.use_smooth=True
   mesh.normals_split_custom_set_from_vertices([(ns[k],-ns[k+2],ns[k+1]) for k in range(0,len(ns),3)])
 for name,angle in [('front',0),('side',90),('back',180),('threequarter',40),('face',0)]:
  o.rotation_euler.z=math.radians(angle);height=i['bounds']['height'];target=(0,0,height*.5 if name!='face' else height*.92);cam.location=(0,-5,target[2]);aim(cam,target);cam_data.ortho_scale=2.15 if name!='face' else height*.26;s.render.filepath=str(out/f'{i["id"]}-{name}.png');bpy.ops.render.render(write_still=True)
 bpy.data.objects.remove(o,do_unlink=True);bpy.data.meshes.remove(mesh)
