"""Read-only native E002 place measurement and environment-only still.
This script changes visibility and creates a diagnostic camera in memory only.
No Blender file is saved, no character sheet or storyboard frame is made."""
import bpy,sys,pathlib,json,math,hashlib
from mathutils import Vector
args=sys.argv[sys.argv.index("--")+1:]
sid,frame,out=args[0],int(args[1]),pathlib.Path(args[2]);out.mkdir(exist_ok=True,parents=True)
scene=bpy.context.scene;scene.frame_set(frame);bpy.context.view_layer.update()
root=set(scene.collection.objects)
def worldbounds(o):
    try:
        corners=[o.matrix_world@Vector(p) for p in o.bound_box]
        return [[round(min(x[i] for x in corners),6) for i in range(3)],[round(max(x[i] for x in corners),6) for i in range(3)]]
    except:return None
def rec(o):
    return dict(name=o.name,type=o.type,world_origin=[round(x,6) for x in o.matrix_world.translation],world_bounds=worldbounds(o),
        material_names=[s.material.name for s in o.material_slots if s.material],hidden_render=bool(o.hide_render),parent=o.parent.name if o.parent else None)
keys=["Courtyard soil","Limewash plinth","Below veranda lower step","Continuous veranda masonry base","Courtyard lime wall masonry 0","Courtyard lime wall masonry 1","Courtyard lime wall masonry 2","Courtyard lime wall masonry 3","Visible inner room floor","Recessed cool room back wall","Recessed doorway side reveal","Recessed doorway side reveal.001","Carved door jamb","Carved door jamb.001","Door lintel","Timber post","Timber post.001","House roof beam","Recess shutter","Recess shutter.001","Recess shutter.002","Door threshold stone","Tulsi pot","Water storage pot","Water pot beside entrance","Harvest reed basket","Courtyard tree angled trunk","Foreground garden clay planter","Buttermilk work stool","Buttermilk cup","Pouring pitcher","Buttermilk inside cup","Churning low stone support","Traditional buttermilk churn","Churn wooden spindle","Scene2 heirloom portrait stand top","Scene2 father portrait backing","Exact inherited father portrait painting","Scene2 small clay diya","Scene2 small wick flame","S3 clay stove left wall","S3 clay stove right wall","S3 clay stove back wall","S3 soot recess","S3 brass milk vessel","S3 fitted trembling brass lid","S3 lid turned lifting knob","S3 milk surface inside vessel"]
items=[rec(bpy.data.objects[k]) for k in keys if bpy.data.objects.get(k)]
cameras=[]
for o in scene.objects:
    if o.type=="CAMERA":
        cameras.append(dict(name=o.name,world_origin=[round(x,6) for x in o.matrix_world.translation],world_forward=[round(x,6) for x in (o.matrix_world.to_3x3()@Vector((0,0,-1)))],focal_mm=round(o.data.lens,3),active=(o==scene.camera)))
lights=[]
for o in scene.objects:
    if o.type=="LIGHT":
        lights.append(dict(name=o.name,world_origin=[round(x,6) for x in o.matrix_world.translation],type=o.data.type,power=round(o.data.energy,3),color=[round(x,4) for x in o.data.color]))
sha=hashlib.sha256(pathlib.Path(bpy.data.filepath).read_bytes()).hexdigest()
data=dict(scene_id=sid,source_file=pathlib.Path(bpy.data.filepath).name,source_sha256=sha,source_native_frame=frame,scene_name=scene.name,unit_system=scene.unit_settings.system,unit_scale=scene.unit_settings.scale_length,meters_note="World axes/coordinate units measured from Blender scenes; values treated as project units, not real-world as-built dimensions.",objects=items,cameras=cameras,lights=lights,
    status="NATIVE_ENVIRONMENT_REFERENCE_PROVISIONAL_NOT_APPROVED_SOURCE")
# Only root scene environment props visible; all actor mesh/rig/joint collection content hidden for environment inspection.
hide=[]
for o in scene.objects:
    n=o.name
    if o not in root or "animated geometry" in n or n.startswith(("Foot contact","Seat contact")) or "source native rig" in n.lower():
        hide.append(n);o.hide_render=True
    # S3 cup at boundary is held; do not show a floating object in environment-only view.
    if sid=="E002_S3" and n in ("Buttermilk cup","Buttermilk inside cup","S3 sealed thread warmth"):
        hide.append(n);o.hide_render=True
# D01 courtyard separate wide; portrait and kitchen progressively closer.
views={
"E002_S1":((3.3,-5.7,2.9),(-0.1,0.55,1.15),34),
"E002_S2":((-0.65,-2.45,1.45),(0.46,-0.43,0.83),46),
"E002_S3":((2.5,-3.8,2.2),(0.14,-0.08,0.85),36)}
loc,target,lens=views[sid]
cam=bpy.data.objects.new("PLACE_DIAGNOSTIC_ONLY",bpy.data.cameras.new("PLACE_DIAGNOSTIC_ONLY"))
scene.collection.objects.link(cam);
for marker in scene.timeline_markers: marker.camera=None
cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler();cam.data.lens=lens;scene.camera=cam
data["diagnostic_camera"]=dict(position=loc,target=target,lens_mm=lens,not_an_authored_storyboard_camera=True)
data["hidden_for_environment_inspection"]=hide
# Existing source light and materials retained; only resolution/camera/character visibility changed.
scene.render.engine="CYCLES";scene.cycles.device="CPU";scene.cycles.samples=12
try:scene.cycles.use_denoising=False
except:pass
scene.render.threads_mode="FIXED";scene.render.threads=1
scene.render.resolution_x=540;scene.render.resolution_y=330;scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG";scene.render.filepath=str(out/(sid+"_environment.png"))
(out/(sid+"_native_geometry.json")).write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n")
bpy.ops.render.render(write_still=True)
print("PLACE_STILL_SAVED",sid,sha)
