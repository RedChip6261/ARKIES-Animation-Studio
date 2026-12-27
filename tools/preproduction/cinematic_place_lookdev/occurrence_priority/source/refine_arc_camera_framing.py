"""Two remaining actual visual framing corrections, camera-only; no geometry changed."""
import bpy,json,pathlib,hashlib,sys
from mathutils import Vector
B=pathlib.Path(__file__).resolve().parents[2]/'occurrence_priority';k=sys.argv[sys.argv.index('--')+1];assert k in ('E010_S3','E012_S1');R=B/'renders'/k;q=json.loads((R/'QA.json').read_text());s=bpy.context.scene;c=s.camera
if k=='E010_S3':
 c.location=(-2.3,.70,1.65);t=Vector((0,-3.7,.85));c.rotation_euler=(t-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=30
 q['scene_specific_director_proposal']['camera']=[list(c.location),list(t),30];msg='Prior reverse camera hidden behind altar plinth; moved actual camera to clear side aisle, seeing rooted exit and doorway prospect.'
else:
 # Actual orthographic top-down camera below roof, preserving literal ash circles and counters.
 c.location=(0,-1.10,2.61);c.rotation_euler=(0,0,0);c.data.type='ORTHO';c.data.ortho_scale=3.55;q['scene_specific_director_proposal']['camera']={'location':list(c.location),'direction':'down -Z','ortho_scale':3.55};msg='Prior high-angle crop cut the ash circles; actual below-roof orthographic top-down frame includes full mat and circles/pebbles.'
s.render.filepath=str(R/'Hero.png');bpy.ops.render.render(write_still=True);q['prior_actual_render_sha256']=q['actual_render_sha256'];q['actual_render_sha256']=hashlib.sha256((R/'Hero.png').read_bytes()).hexdigest();q['camera_correction_sha256']=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest();q['visual_correction']+=' '+msg;(R/'QA.json').write_text(json.dumps(q,ensure_ascii=False,indent=2));s.render.filepath='//Hero.png';bpy.ops.wm.save_as_mainfile(filepath=str(R/'Occurrence.blend'),compress=True);print('ARC_CAMERA_REFRAME',k,flush=True)
