"""Actual fixed 3/4 alternate camera for a contiguous native knot range.
Usage: blender -b stage/staged.blend -P knot_alternate_native.py -- CACHE OUT
No visibility/pose/mesh changes. Render every actual source frame at native24.
"""
import bpy,sys,math,pathlib,json,os
from mathutils import Vector,Matrix
args=sys.argv[sys.argv.index('--')+1:];cache=pathlib.Path(args[0]);out=pathlib.Path(args[1]);out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene;first,last=s.frame_start,s.frame_end;n=last-first+1
assert s.render.fps==24 and n>=44,'expected contiguous native 24 fps diagnostic, not sparse pose sample'
s.frame_set((first+last)//2);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();rig=next(o for o in bpy.data.objects if o.type=='ARMATURE' and any(c.name.startswith('Independent Lakshmi') for c in o.users_collection));
props=json.loads((cache/'props.json').read_text());p=props[(n-1)//2];knot=Vector((p['knot'][0]*.003,-p['knot'][2]*.003,p['knot'][1]*.003));
def j(name):return rig.matrix_world@rig.pose.bones[name].head
# Include the two forearms and elbow, not only the fingers obscuring each other.
probes=[(knot,3),(j('l-forearm'),3),(j('l-hand'),3),(j('r-forearm'),2),(j('r-hand'),2),(j('l-upper_arm'),2)];target=sum((v for v,w in probes),Vector())/len(probes);target.z+=.09
cam=s.camera;ray=(cam.matrix_world.translation-target);ray.z=max(.08,ray.z*.6);dist=max(1.15,2.0*max((v-target).length for v,w in probes));candidates=[]
for angle in (-65,-50,-40,-20,-5,5,20,40,50,65):
 dr=Matrix.Rotation(math.radians(angle),3,'Z')@ray;loc=target+dr.normalized()*dist;score=0;detail=[]
 for v,w in probes:
  delta=v-loc;hit,pt,nrm,idx,obj,mat=s.ray_cast(dg,loc,delta.normalized(),distance=delta.length+.035)
  gap=(pt-v).length if hit else 0;visible=not hit or gap<=.07;score+=w*int(visible);detail.append({'object':obj.name if obj else None,'distance_to_landmark_m':round(gap,4),'visible':visible,'weight':w})
 candidates.append((score,-abs(abs(angle)-50),angle,loc,detail))
score,_,angle,loc,details=max(candidates,key=lambda v:v[:2]);cam.animation_data_clear();cam.data.animation_data_clear();cam.location=loc;cam.rotation_mode='QUATERNION';cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y');cam.data.sensor_fit='VERTICAL';cam.data.lens=cam.data.sensor_height/(2*math.tan(math.radians(42/2)))
# Keep actual generated lighting/materials/actor geometry. Only camera and diagnostic resolution change.
s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100;s.cycles.use_denoising=os.getenv("E002_DENOISE","0")=="1";s.cycles.samples=int(os.getenv("E002_SAMPLES","6"));s.render.image_settings.file_format='PNG';s.render.filepath=str(out/'frame_');s.frame_set(first);bpy.context.view_layer.update()
(out/'camera_proof.json').write_text(json.dumps({'source_native_frames':n,'fps':24,'angle_deg':angle,'landmark_visibility_score':score,'max_score':sum(w for v,w in probes),'visibility':details,'camera_matrix':[list(row) for row in cam.matrix_world],'actor_visibility_changes':False,'fixed_camera':True},indent=2)+'\n')
bpy.ops.render.render(animation=True)
