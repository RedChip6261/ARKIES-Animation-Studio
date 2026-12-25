"""Render actual authored-camera evidence and physically motivated knot-angle alternatives.
No geometry hidden and no image processing."""
import bpy,sys,pathlib,json,math
from mathutils import Vector,Quaternion
a=sys.argv[sys.argv.index('--')+1:];d=pathlib.Path(a[0]);cut=int(a[1]);start=int(a[2]);offset=int(a[3])
scene=bpy.context.scene;scene.frame_set(offset+1);cam=scene.camera
row=json.loads((d/'authored_camera.json').read_text())[offset]
_,x,y,z,i,j,k,w,*lens=row;cam.animation_data_clear();cam.data.animation_data_clear();cam.location=(x,y,z);cam.rotation_mode='QUATERNION';cam.rotation_quaternion=Quaternion((w,i,j,k));cam.data.sensor_fit='VERTICAL';cam.data.lens=cam.data.sensor_height/(2*math.tan(math.radians(lens[0]/2)))
scene.render.filepath=str(d/f'authored_native_f{start+offset}.png');bpy.ops.render.render(write_still=True)
out={'source_frame24':start+offset,'authored_camera_row':row,'alternatives':[]}
if cut in (8,9):
    props=json.loads((d/'cache'/'props.json').read_text());knot=props[offset]['knot'];target=Vector((knot[0]*.003,-knot[2]*.003,knot[1]*.003))
    for az,el in [(-75,40),(-30,30),(5,40),(35,40),(65,48),(95,48)]:
        theta=math.radians(az);phi=math.radians(el);dist=1.18
        cam.location=target+Vector((dist*math.sin(theta)*math.cos(phi),-dist*math.cos(theta)*math.cos(phi),dist*math.sin(phi)))
        cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y')
        cam.data.lens=cam.data.sensor_height/(2*math.tan(math.radians(30/2)))
        scene.render.filepath=str(d/f'knot_az{az}_el{el}.png');bpy.ops.render.render(write_still=True)
        out['alternatives'].append({'az':az,'el':el,'target_world':list(target),'camera_world':list(cam.location),'fov':30,'distance_m':dist})
(d/'authored_camera_evidence.json').write_text(json.dumps(out,indent=2)+'\n')
