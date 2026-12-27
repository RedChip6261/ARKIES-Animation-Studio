import bpy,numpy as np,json,math
from mathutils import Matrix,Quaternion
from pathlib import Path
sc=bpy.context.scene;rig=bpy.data.objects['Lakshmi • 51 controls'];up,fo,ha=[rig.pose.bones[k]for k in ('r-upper_arm','r-forearm','r-hand')]
def sm(t):t=min(1,max(0,t));return t*t*(3-2*t)
def swivel(angle):
 A=up.head.copy();B=fo.head.copy();C=ha.head.copy();U=up.matrix.copy();F=fo.matrix.copy();H=ha.matrix.copy()
 axis=(C-A).normalized();mid=A+axis*(B-A).dot(axis);BN=mid+Quaternion(axis,angle)@(B-mid)
 ru=(B-A).rotation_difference(BN-A);rf=(C-B).rotation_difference(C-BN)
 up.matrix=Matrix.Translation(A)@ru.to_matrix().to_4x4()@Matrix.Translation(-A)@U;bpy.context.view_layer.update()
 fo.matrix=Matrix.Translation(BN)@rf.to_matrix().to_4x4()@Matrix.Translation(-B)@F;bpy.context.view_layer.update()
 ha.matrix=H;bpy.context.view_layer.update()
 return {'wrist_displacement_m':(ha.head-C).length,'wrist_rot_error_rad':(ha.matrix.to_quaternion().rotation_difference(H.to_quaternion())).angle,'upper_length_change_m':abs((fo.head-up.head).length-(B-A).length),'fore_length_change_m':abs((ha.head-fo.head).length-(C-B).length),'elbow_y_delta_m':fo.head.y-B.y}
rows=[]
for f in range(285,309):
 sc.frame_set(f);theta=-.030*sm((f-285)/6)*sm((308-f)/6)
 if abs(theta)<1.e-8:continue
 check=swivel(theta);rows.append(dict(frame=f,swivel_rad=theta,**check))
 for b in [up,fo,ha]:b.keyframe_insert('rotation_quaternion',frame=f,group=b.name)
# Original sampled dense animation uses linear interpolation.
for fc in rig.animation_data.action.fcurves:
 if any(b.name in fc.data_path for b in (up,fo,ha)):
  for p in fc.keyframe_points:p.interpolation='LINEAR'
Path('contact_recovery/swivel_qa.json').write_text(json.dumps(rows,indent=2))
sc.frame_set(136);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path('contact_recovery/Ammamma_Quad_Drape_V4.blend').resolve()),compress=True)
print('wrist max drift',max(r['wrist_displacement_m']for r in rows))
