"""Actual 12-frame linked native blink animation diagnostic. Verify applied
source vertex target at each frame; static geometry exact, no full viseme claim."""
import bpy,numpy as np,json,pathlib,sys
role=sys.argv[sys.argv.index('--')+1];R=pathlib.Path(__file__).resolve().parents[1];o=R/'output'/role;r=json.load(open(o/'native.json'));P=np.load(o/'geometry.npz')['p'];D=np.load(o/'expression_targets.npz')['blink'];q=json.load(open(o/'native_blender_QA.json'));bpy.ops.wm.open_mainfile(filepath=str(o/(role+'_native_expression_rig.blend')));scene=bpy.context.scene;arm=next(x for x in scene.objects if x.type=='ARMATURE');scene.render.fps=24;scene.frame_start=1;scene.frame_end=12;poses=[0.,0.,.18,.65,1.,1.,.76,.38,.08,0.,0.,0.]
for f,val in enumerate(poses,1):arm['facial_blink']=val;arm.keyframe_insert(data_path='["facial_blink"]',frame=f,group='Anatomical blink')
# Explicit native samples avoid accidental overshoot from interpolation.
objs=[(s[1],s[2],bpy.data.objects[row['name']])for s,row in zip(r['sections'],q['section_report'])];frames=[];logs=[]
for i,val in enumerate(poses,1):
 scene.frame_set(i);arm.update_tag();bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get();v=P.copy()
 for a,n,obj in objs:v[a:a+n]=np.array([x.co for x in obj.evaluated_get(deps).data.vertices],'f')
 err=float(np.max(np.linalg.norm(v-(P+D*val),axis=1)));assert err<1e-6,(role,i,err);frames.append(v);logs.append({'frame':i,'native_blink_value':float(arm['facial_blink']),'expected_value':val,'native_target_error_m':err})
scene.frame_set(1);np.savez_compressed(o/'native_blink_motion_frames.npz',p=np.asarray(frames,'f'));bpy.ops.wm.save_as_mainfile(filepath=str(o/(role+'_native_blink_motion.blend')),compress=True);json.dump({'role':role,'geometry_sha':r['geometrySHA'],'frames':logs,'fps':24,'actual_frames':12,'max_native_target_error_m':max(x['native_target_error_m']for x in logs),'scope':'Actual native linked shape animation only; separate visual close/open inspection required.'},open(o/'native_blink_motion_QA.json','w'),indent=2);print(role,logs,flush=True)
