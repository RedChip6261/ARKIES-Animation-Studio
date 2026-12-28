"""Native source role-specific relaxed reference-sheet stance. Never overwrite wardrobe data or locked originals."""
import bpy,numpy as np,pathlib,sys,math,json,hashlib
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
D=pathlib.Path('/tmp/cast_quality/fast');out=D/'relaxed_pose_v7';out.mkdir(exist_ok=True)
def audit(scene):
 d=bpy.context.evaluated_depsgraph_get();Ts={};fs={};objs=[o for o in scene.objects if o.type=='MESH'and not o.hide_render];skin=next(o for o in objs if 'integrated cc0 body' in o.name.lower()or 'connected cc0 body' in o.name.lower())
 garments=[o for o in objs if any(k in o.name.lower()for k in ['connected native woven skirt','continuous axial quad skirt','fitted choli','continuous fitted torso','exact-sheet independent bifurcating']) and not any(k in o.name.lower()for k in ['edging','sewn','trim'])]
 for o in [skin]+garments:
  ev=o.evaluated_get(d);m=ev.to_mesh();p=[ev.matrix_world@v.co for v in m.vertices];f=[tuple(x.vertices)for x in m.polygons];Ts[o.name]=BVHTree.FromPolygons(p,f,all_triangles=False,epsilon=0);fs[o.name]=[set(x)for x in f];ev.to_mesh_clear()
 r={}
 for a in garments:
  r[a.name+' BODY']=len(Ts[a.name].overlap(Ts[skin.name]));r[a.name+' SELF']=sum(i<j and not fs[a.name][i]&fs[a.name][j]for i,j in Ts[a.name].overlap(Ts[a.name]))
  for b in garments:
   if a.name<b.name:r[a.name+' '+b.name]=len(Ts[a.name].overlap(Ts[b.name]))
 return r
def run(role):
 source=D/'reference_wardrobe'/f'{role}_formula_final.blend' if role=='vishakha' else D/'wardrobe_v7_back'/f'{role}_formula_final.blend';bpy.ops.wm.open_mainfile(filepath=str(source));s=bpy.context.scene;arm=next(o for o in s.objects if o.type=='ARMATURE');s.frame_set(s.frame_start);bpy.context.view_layer.update();bs=[arm.pose.bones[x+'-upperarm'] for x in ('l','r')];orig=[b.matrix_basis.copy() for b in bs];rot=[b.rotation_mode for b in bs];base=audit(s);trials=[];deltas=[]
 for b in bs:
  actual=(b.tail-b.head).normalized();side=1 if actual.x>0 else -1;goal=Vector((side*.13,actual.y*.55,-1)).normalized();q=actual.rotation_difference(goal);r=b.bone.matrix_local.to_quaternion();deltas.append(r.inverted()@q@r)
 for f in [1,.80,.65,.50,.35,.20]:
  ok=True;steps=[]
  for t in [.25,.5,.75,1.0]:
   for b,m,q in zip(bs,orig,deltas):
    b.matrix_basis=m.copy();b.rotation_mode='QUATERNION';b.rotation_quaternion=m.to_quaternion()@Quaternion().slerp(q,f*t)
   bpy.context.view_layer.update();a=audit(s);bad={k:[base[k],a[k]]for k in base if a[k]>base[k]};steps.append({'ease_fraction':t,'bad':bad});ok &=not bad
  trials.append({'rotation_fraction':f,'steps':steps,'pass':bool(ok)})
  if ok:
   path=out/f'{role}_formula_final.blend';bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True);report={'role':role,'candidate_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'rotation_fraction':f,'scoped_native_principal_neutral_baseline':base,'trials':trials,'scope':'Actual native per-arm reference-sheet relaxed pose, four eased evaluations per candidate, core cloth-body/self counts nonincreasing. Motion animation and hand collision not independently cleared.'};json.dump(report,open(out/f'{role}_pose_QA.json','w'),indent=2);print(role,'PASS',f,flush=True);return
 print(role,'NO SAFE',flush=True)
for r in sys.argv[sys.argv.index('--')+1:]:
 try:run(r)
 except Exception as e:print(r,'ERROR',repr(e),flush=True)
