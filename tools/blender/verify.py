"""Check the saved Blender scene against PC2 samples and projected shot positions."""
from pathlib import Path
import bpy, json, math
import numpy as np
from mathutils import Vector, Quaternion
from bpy_extras.object_utils import world_to_camera_view

folder=Path(bpy.data.filepath).parent
scene=bpy.context.scene
hero=next(o for o in scene.objects if o.type=='MESH')
mod=hero.modifiers[0]
assert mod.type=='MESH_CACHE' and mod.cache_format=='PC2'
assert Path(bpy.path.abspath(mod.filepath)).is_file()
checks=json.loads((folder/'checks.json').read_text())
assert checks
meta=json.loads((folder/'description.json').read_text())
shot=meta.get('format')=='arkies-shot/1'
assert len(hero.data.vertices)==meta['vertexCount']
if shot:
    assert mod.filepath=='//Shot.pc2'
    assert scene.frame_start==1 and scene.frame_end==meta['count']
    assert scene.render.fps==meta['fps'] and scene.camera.data.sensor_fit=='VERTICAL'
    assert len(hero.data.polygons)==meta['triangleCount']
    assert list(hero.vertex_groups.keys())==[s['name'] for s in meta['slices']]
    camera=json.loads((folder/'camera.json').read_text())
    joints=np.fromfile(folder/'joints.f32','<f4').reshape(meta['count'],len(meta['bones']),3)
    for collection in scene.collection.children:
        if 'joint paths' in collection.name:
            collection.hide_viewport=False
    bpy.context.view_layer.update()
peak=0.0
uv_error=joint_error=cam_error=rotation_error=lens_error=0.
projections=point_samples=joint_samples=0
for row in checks:
    t=row['f']
    scene.frame_set(t+1)
    mesh=hero.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    for i,*xyz in row['points']:
        peak=max(peak,(mesh.vertices[i].co-Vector(xyz)).length)
        point_samples+=1
    if shot:
        c=scene.camera
        frame,x,y,z,i,j,k,w,fov=camera[t]
        assert frame==t+1
        cam_error=max(cam_error,(c.location-Vector((x,y,z))).length)
        q=Quaternion((w,i,j,k))
        if c.rotation_quaternion.dot(q)<0:q.negate()
        rotation_error=max(rotation_error,max(abs(a-b) for a,b in zip(c.rotation_quaternion,q)))
        lens_error=max(lens_error,abs(math.degrees(c.data.angle_y)-fov))
        for vertex,u,v in row['uv']:
            p=world_to_camera_view(scene,c,hero.matrix_world @ mesh.vertices[vertex].co)
            uv_error=max(uv_error,abs(p.x-u)*scene.render.resolution_x,abs(p.y-v)*scene.render.resolution_y)
            projections+=1
        for j,name in enumerate(meta['bones']):
            joint_error=max(joint_error,(scene.objects[name].location-Vector(joints[t,j])).length)
            joint_samples+=1
assert point_samples and peak<1e-5,peak
if shot:
    assert joint_error<1e-5 and cam_error<1e-5 and rotation_error<1e-5,(joint_error,cam_error,rotation_error)
    assert lens_error<.001 and uv_error<.05,(lens_error,uv_error)
    print('Shot validation',json.dumps(dict(episode=meta['episode'],cut=meta['cut'],count=meta['count'],
          actors=[s['character'] for s in meta['slots']],vertices=meta['vertexCount'],
          triangles=meta['triangleCount'],joints=len(meta['bones']),probedFrames=[x['f'] for x in checks],
          positionSamples=point_samples,positionErrorM=peak,jointSamples=joint_samples,jointErrorM=joint_error,
          projections=projections,projectionErrorPx=uv_error if projections else None,cameraPositionErrorM=cam_error,
          cameraQuaternionComponentError=rotation_error,lensErrorDegrees=lens_error,
          blender=bpy.app.version_string),sort_keys=True))
print('Reloaded PC2 OK:',len(mesh.vertices),'vertices, max sample error in metres',peak,'camera:',scene.camera.name)
