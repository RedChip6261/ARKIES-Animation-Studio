"""One bounded stronger concern gesture on original verified D01 source.
Only pose candidates on fixed native rig; no production action committed until gates.
"""
import bpy,numpy as np,json,math
from pathlib import Path
from mathutils import Vector,Quaternion,Matrix
P=Path(__file__).resolve().parent;exec((P/'coherent_solver_defs.py').read_text());r=bpy.data.objects['Lakshmi armature'];kr=next(o for o in s.objects if o.type=='ARMATURE'and o.name.startswith('Krishna'));direction=Vector((-.84,.54,0)).normalized();axis=Vector((0,0,1)).cross(direction).normalized()
def smooth(a,b,t):t=max(0.,min(1.,(t-a)/(b-a)));return t*t*t*(10+t*(-15+6*t))
def amp(frame):return smooth(14,43,frame)*(1-smooth(56,82,frame))
def capture():return {p.name:p.matrix.copy()for p in r.pose.bones}
def basis():return {p.name:p.matrix_basis.copy()for p in r.pose.bones}
def restore(b):
 for p in r.pose.bones:p.matrix_basis=b[p.name]
 bpy.context.view_layer.update()
def spin(n,ax,deg):
 p=r.pose.bones[n];m=p.matrix.copy();h=m.translation.copy();q=Quaternion(ax,math.radians(deg));p.matrix=Matrix.Translation(h)@q.to_matrix().to_4x4()@Matrix.Translation(-h)@m;bpy.context.view_layer.update()
def aim(old,v0,v1,origin):
 q=v0.normalized().rotation_difference(v1.normalized());m=q.to_matrix().to_4x4()@old;m.translation=origin;return m
def two_link(S,W,E0,a,b,swivel=0):
 D=W-S;d=D.length;assert abs(a-b)+.001<d<a+b-.001,(d,a,b);z=D.normalized();along=(a*a-b*b+d*d)/(2*d);rad=math.sqrt(max(0,a*a-along*along));C=S+along*z;pole=E0-C;pole-=z*pole.dot(z);pole.normalize();return C+rad*(Quaternion(z,math.radians(swivel))@pole)
def apply_abs(targets):
 old=capture();tar={**old,**targets}
 for pb in r.pose.bones:
  n=pb.name
  if n not in targets:continue
  b=pb.bone;pa=b.parent;kw={}if pa is None else {'parent_matrix':tar[pa.name],'parent_matrix_local':pa.matrix_local};pb.rotation_mode='QUATERNION';pb.matrix_basis=b.convert_local_to_pose(tar[n],b.matrix_local,invert=True,**kw)
 bpy.context.view_layer.update()
def pose(frame,factor=None):
 s.frame_set(frame);bpy.context.view_layer.update();orig=capture();A=amp(frame) if factor is None else factor
 # Grounded weight transfer, actual feet planted. Pelvis remains upright;
 # torso gently inclines toward Krishna rather than sliding the whole actor.
 p=r.pose.bones['pelvis'];M=p.matrix.copy();M.translation+=direction*(.012*A)+Vector((0,0,-.004*A));p.matrix=M;bpy.context.view_layer.update();leg={}
 for sd in 'lr':
  n1=sd+'-thigh';n2=sd+'-shin';n3=sd+'-foot';S=r.pose.bones[n1].head.copy();E0=orig[n2].translation.copy();W=orig[n3].translation.copy();a=(E0-orig[n1].translation).length;b=(W-E0).length;E=two_link(S,W,E0,a,b);leg[n1]=aim(orig[n1],E0-orig[n1].translation,E-S,S);leg[n2]=aim(orig[n2],W-E0,W-E,E);leg[n3]=orig[n3]
 apply_abs(leg)
 # A readable 5.0° cumulative whole-spine concern lean, shoulders follow;
 # no head replacement, expression keys preserved. Tiny head counter-tilt.
 for n,w in [('spine-4',.40),('spine-3',.35),('spine-2',.25)]:spin(n,axis,5.0*w*A)
 spin('neck',axis,-1.6*A)
 # Left palm remains in its original torso-relative pallu-contact pose.
 # Relaxed right hand lifts toward child, not touching; native two-link IK.
 sd='r';S=r.pose.bones['r-upper_arm'].head.copy();origS=orig['r-upper_arm'].translation;E0=orig['r-forearm'].translation;W0=orig['r-hand'].translation;W=W0+direction*(.032*A)+Vector((0,0,.038*A));a=(E0-origS).length;b=(W0-E0).length;E=two_link(S,W,E0,a,b,12*A);mu=aim(orig['r-upper_arm'],E0-origS,E-S,S);mf=aim(orig['r-forearm'],W0-E0,W-E,E);H=orig['r-hand'].copy();q=Quaternion((W-E).normalized(),math.radians(8*A));H=q.to_matrix().to_4x4()@H;H.translation=W;apply_abs({'r-upper_arm':mu,'r-forearm':mf,'r-hand':H});now=capture()
 return {'frame':frame,'amplitude':A,'pelvis_mm':1000*(now['pelvis'].translation-orig['pelvis'].translation).length,'head_mm':1000*(now['head'].translation-orig['head'].translation).length,'right_shoulder_mm':1000*(now['r-upper_arm'].translation-origS).length,'right_elbow_mm':1000*(now['r-forearm'].translation-E0).length,'right_wrist_mm':1000*(now['r-hand'].translation-W0).length,'left_wrist_mm':1000*(now['l-hand'].translation-orig['l-hand'].translation).length,'foot_drift_mm':max(1000*(now[sd+'-foot'].translation-orig[sd+'-foot'].translation).length for sd in 'lr'),'arm_length_error_mm':1000*abs((now['r-forearm'].translation-now['r-upper_arm'].translation).length-a),'forearm_length_error_mm':1000*abs((now['r-hand'].translation-now['r-forearm'].translation).length-b),'right_wrist_angle_deg':math.degrees((r.pose.bones['r-forearm'].tail-r.pose.bones['r-forearm'].head).angle(r.pose.bones['r-hand'].tail-r.pose.bones['r-hand'].head))}
if __name__=='__main__':
 s.render.resolution_x=360;s.render.resolution_y=640;s.render.resolution_percentage=100;s.cycles.samples=48;s.cycles.use_denoising=False;s.render.image_settings.file_format='PNG';s.render.use_sequencer=False
 # Some CPU builds lack OIDN; only actual Cycles samples, no enhancement.
 if not bpy.app.build_options.cycles:raise RuntimeError('Cycles unavailable')
 results=[]
 for ff in [28,43,64]:
  s.frame_set(ff);bpy.context.view_layer.update();s.render.filepath=str(P/f'original_{ff}.png');bpy.ops.render.render(write_still=True)
  data=pose(ff);sv,sf,*_=evaluated(proxy);pv,pf,*_=evaluated(cloth);bv,bf,*_=evaluated(shirt);hv,hf,*_=evaluated(hero);vv,ff0,*_=evaluated(body);sb=bvh(sv,sf);pb=bvh(pv,pf);bb=bvh(bv,bf);hb=bvh(hv,hf);data.update({'shirt_skin':len(bb.overlap(sb)),'pallu_skin':len(pb.overlap(sb)),'shirt_hero':len(bb.overlap(hb)),'pallu_hero':len(pb.overlap(hb)),'actor':len(bvh(vv,ff0).overlap(hb)),'shirt_self_local':self_local(bv,bf),'pallu_old_local':self_local(pv,pf),'pallu_new_roi':self_local(pv,pf,center=np.array([-.026,-.161,.918]),r=.085),'layer_local':count_pairs(pv,pf,bb)[1],'layer_global':len(pb.overlap(bb))});results.append(data);print('POSE',data,flush=True);(P/'stronger_pose_prototype.json').write_text(json.dumps(results,indent=2));s.render.filepath=str(P/f'stronger_{ff}.png');bpy.ops.render.render(write_still=True)
