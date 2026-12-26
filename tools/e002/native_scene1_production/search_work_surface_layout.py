"""Test coherent modest-height work surface; actual original table/leg meshes.
No hidden collisions or deep lean. Only static feasible reach is reported; release
and canonical full-source continuity require separate actual motion validation."""
import bpy,sys,math,json,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'motion/pour_contact'));from vessel_pose import *
from elder_native_pose import lean
s=bpy.context.scene;s.frame_set(96);bpy.context.view_layer.update()
r=bpy.data.objects['Lakshmi armature'];kr=bpy.data.objects['Krishna actual source native rig'];cup=bpy.data.objects['Buttermilk cup'];pot=bpy.data.objects['Pouring pitcher'];stool=bpy.data.objects['Buttermilk work stool'];milk=bpy.data.objects['Buttermilk inside cup'];lip=bpy.data.objects['Pitcher lip'];handle=bpy.data.objects['Pitcher handle'];legs=[o for o in s.objects if o.name.startswith('Stool leg')];body=bpy.data.objects['Lakshmi unique elderly female body'];proxy=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));shirt=next(o for o in s.objects if o.name.startswith('Lakshmi connected fitted blouse'));cloth=next(o for o in s.objects if o.name.startswith('Lakshmi continuous woven')and not o.hide_render);hero=next(o for o in s.objects if o.name.endswith('animated geometry'));orig=stool.matrix_world.translation.copy()
E=capture(r);eb=basis_capture(r);C0=cup.matrix_world.copy();P0=pot.matrix_world.copy();CG=C0.inverted()@E['l-hand'];PG=P0.inverted()@E['r-hand']
r.animation_data.action=None
for o in [cup,pot]:
 if o.animation_data:o.animation_data.action=None
def overlaps(A,B):
 av,af=A;bv,bf=B;mn=av.min(0)-1e-7;mx=av.max(0)+1e-7;q=bv[bf];f=bf[(q.max(1)>=mn).all(1)&(q.min(1)<=mx).all(1)];return len(bvh(av,af).overlap(bvh(bv,f)))if len(f)else 0
def mat(center,yaw):
 m=Quaternion(Vector((0,0,1)),math.radians(yaw)).to_matrix().to_4x4();m.translation=Vector(center);return m
def layout(cx,cy,top):
 dx,dy=cx-orig.x,cy-orig.y;dz=top-T[0][:,2].max()
 a=T[0]+np.array([dx,dy,dz]);geo=[(a,T[1])];maps={}
 for o,(v,f) in zip(legs,L):
  # Stretch each actual wooden leg from its original ground base to the new table underside.
  mi,ma=v[:,2].min(),v[:,2].max();new_end=ma+dz;factor=(new_end-mi)/(ma-mi);vv=v.copy();vv[:,:2]+=np.array([dx,dy]);vv[:,2]=mi+(vv[:,2]-mi)*factor;geo.append((vv,f));maps[o.name]=[float(factor),float(mi)]
 return geo,[dx,dy,dz],maps
T=mesh(stool);L=[mesh(o)for o in legs]
obs=[o for o in s.objects if o.name.startswith(('Water storage pot','Churning low stone support','Traditional buttermilk churn','Churn wooden spindle','Tulsi pot','Limewash plinth','Below veranda lower step','Continuous veranda masonry base'))]
static_obs=[(o.name,mesh(o))for o in [body,proxy,shirt,cloth,hero,cup,pot,lip,handle,milk]+obs]
cached_obs=[(n,bvh(*B),B[0].min(0),B[0].max(0))for n,B in static_obs]
layouts=[]
for x in [-.16,-.10,-.04,.02,.08]:
 for y in [-.45,-.51,-.57,-.63]:
  for top in [.74,.77,.80,.82]:
   G,d,m=layout(x,y,top)
   gt=[(bvh(*A),A[0].min(0),A[0].max(0)) for A in G]
   ov={n:sum(len(X.overlap(B)) for X,mi,ma in gt if (ma>=bmi).all() and (mi<=bma).all()) for n,B,bmi,bma in cached_obs}
   if not any(ov.values()):layouts.append({'x':x,'y':y,'top':top,'delta':d,'legmaps':m})
print('TABLE_STATIC_ZERO_LAYOUTS',len(layouts),layouts,flush=True)
(P/'work_surface_static_layouts.json').write_text(json.dumps(layouts,indent=2))
# Evaluate fixed-link held pose near each physically clean surface, no deep bend.
hidden={o.name:o.hide_viewport for o in s.objects}
for o in s.objects:
 if o.type not in ('ARMATURE','EMPTY'):o.hide_viewport=True
bpy.context.view_layer.update()
rank=[]
for bend in [0,8,14]:
 for direction in [(0,-1,0),(-.5,-1,0),(.5,-1,0)]:
  if bend==0 and direction!=(0,-1,0):continue
  restore(r,eb)
  if bend:lean(r,bend,Vector(direction))
  O=capture(r)
  for q in layouts:
   x,y,z=q['x'],q['y'],q['top'];cs=[];ps=[]
   # keep vessel and handle robust footprint clearance, and visible side-by-side.
   for xx in [x+.055,x+.105,x+.15]:
    for yy in [y-.057,y,y+.046]:
     for ca in [-60,-30,0,30,60]:
      C=mat((xx,yy,z+.028),ca);LR=solve_arm(r,'l',C@CG,O,limit=42)
      if LR:cs.append((C,LR))
   for xx in [x-.055,x-.105,x-.125]:
    for yy in [y-.045,y,y+.045]:
     for pa in [-180,-150,-120,-90]:
      V=mat((xx,yy,z+.028),pa);RR=solve_arm(r,'r',V@PG,O,limit=42)
      if RR:ps.append((V,RR))
   for C,LR in cs:
    for V,RR in ps:
     if (C.translation-V.translation).length<.172:continue
     score=bend*3+LR[1]+RR[1]+(C.translation-C0.translation).length*80+(V.translation-P0.translation).length*80+((x-orig.x)**2+(y-orig.y)**2)**.5*25+abs(z-.6525)*10
     rank.append((score,q,bend,direction,C,V,LR[1],RR[1]))
print('REACH',len(rank),flush=True);rank.sort(key=lambda a:a[0]);rows=[];seen=set()
# Actual deformed full actor/garment, table and vessels check at selected unique endpoints.
for o in [body,proxy,shirt,cloth,hero,cup,pot,lip,handle,milk]:o.hide_viewport=False
bpy.context.view_layer.update()
for a,q,bend,direction,C,V,lw,rw in rank:
 key=(q['x'],q['y'],q['top'],bend,round(C.translation.x,2),round(C.translation.y,2),round(V.translation.x,2),round(V.translation.y,2))
 if key in seen:continue
 seen.add(key);restore(r,eb)
 if bend:lean(r,bend,Vector(direction))
 O=capture(r);LR=solve_arm(r,'l',C@CG,O,limit=42);RR=solve_arm(r,'r',V@PG,O,limit=42)
 if not LR or not RR:continue
 apply_absolute(r,{**LR[0],**RR[0]});cup.matrix_world=C;pot.matrix_world=V;bpy.context.view_layer.update()
 B,Q,K,CL,SH,CM,PM,LM,HM,MM=[mesh(o)for o in [body,proxy,hero,cloth,shirt,cup,pot,lip,handle,milk]];G,d,m=layout(q['x'],q['y'],q['top'])
 ov={'actor':overlaps(B,K),'skin_pallu':overlaps(Q,CL),'skin_blouse':overlaps(Q,SH),'garment_hero':overlaps(CL,K)+overlaps(SH,K),'cup_elder':overlaps(CM,B),'pot_elder':overlaps(PM,B)+overlaps(LM,B)+overlaps(HM,B),'vessel_hero':sum(overlaps(X,K)for X in [CM,PM,LM,HM]),'vessel_vessel':overlaps(CM,PM)+overlaps(CM,LM)+overlaps(CM,HM),'vessel_cloth':sum(overlaps(X,Y)for X in [CM,PM,LM,HM]for Y in [CL,SH]),'table_actor':sum(overlaps(X,Y)for X in G for Y in [B,K,CL,SH]),'table_vessel':sum(overlaps(X,Y)for X in G for Y in [CM,PM,LM,HM]),'milk_actor':overlaps(MM,B)+overlaps(MM,K),'table_milk':sum(overlaps(X,MM)for X in G)}
 row={'layout':q,'bend':bend,'direction':direction,'cup':[list(v)for v in C],'pot':[list(v)for v in V],'wrist_deg':[lw,rw],'overlaps':ov,'sum':sum(ov.values()),'score':a}
 rows.append(row);print('ACTUAL_LAYOUT',len(rows),row,flush=True)
 if row['sum']==0 or len(rows)>=10:break
(P/'work_surface_reach_candidates.json').write_text(json.dumps(rows,indent=2));print('RESULT',len(rows),'clean',sum(x['sum']==0 for x in rows),flush=True)
