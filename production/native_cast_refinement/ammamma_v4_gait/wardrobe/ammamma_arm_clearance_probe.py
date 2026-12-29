"""Test graceful elder arm clearance using original skin and choli, in derived gait only."""
import bpy,numpy as np,sys,pathlib,json,math
from mathutils import Matrix
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from contact_helpers import geom,tree,selfpairs
a=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(a[0]);s=bpy.context.scene;arm=next(o for o in s.objects if o.type=='ARMATURE')
body=next(o for o in s.objects if o.type=='MESH'and o.name.startswith('01 •'));upper=next(o for o in s.objects if o.type=='MESH'and o.name.startswith('02 •'));pallu=next(o for o in s.objects if o.get('coherent_role')=='pallu');lower=next(o for o in s.objects if o.get('coherent_role')=='lower')
rows=[]
for f in (1,7,21):
 s.frame_set(f);bpy.context.view_layer.update()
 bones=[arm.pose.bones[k]for k in ['l-upper_arm','r-upper_arm']];base=[b.matrix.copy()for b in bones]
 for angle in (0,3,5,8,12):
  for b,m in zip(bones,base):
   sign=-1 if m.translation.x>0 else 1;new=Matrix.Rotation(math.radians(sign*angle),4,'Y')@m;new.translation=m.translation;b.matrix=new
  bpy.context.view_layer.update();B,BF,_=geom(body);U,UF,_=geom(upper);P,PF,_=geom(pallu);L,LF,_=geom(lower);bt=tree(B,BF);ut=tree(U,UF);pt=tree(P,PF);lt=tree(L,LF)
  r={'frame':f,'arm_angle':angle,'choli_body':len(ut.overlap(bt)),'choli_self':len(selfpairs(ut,[set(x)for x in UF])),'pallu_body':len(pt.overlap(bt)),'pallu_upper':len(pt.overlap(ut)),'lower_body':len(lt.overlap(bt))};rows.append(r);print(r,flush=True)
 for b,m in zip(bones,base):b.matrix=m
out.write_text(json.dumps(rows,indent=2))
