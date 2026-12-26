"""Static seated coherent contact solve on exact prior native identity.
No disconnected panels, no projection against an unvalidated garment, no render unless all strict gates pass."""
import bpy,numpy as np,math,json,time
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy import sparse
from scipy.spatial import cKDTree
P=Path(__file__).resolve().parent;src=(P.parent/'conversation_native/garment_constraint_rebuild/solve_garment.py').read_text();CENTER=np.array([0,0,0]);exec(src[src.index('def evaluated('):src.index('frame=int(')])
s=bpy.context.scene;s.frame_set(32);bpy.context.view_layer.update()
r=bpy.data.objects['Lakshmi armature'];skin=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));body=bpy.data.objects['Lakshmi unique elderly female body'];cloth=bpy.data.objects['Seated coherent continuous garment control surface'];shirt=bpy.data.objects['Lakshmi connected fitted blouse'];seat=bpy.data.objects['Seated drape actual timber support'];legs=[o for o in s.objects if o.name.startswith('Seated drape actual stool leg')];floor=bpy.data.objects['Seated drape actual ground']
P0=np.array(r.pose.bones['pelvis'].head);sv,sf,*_=evaluated(skin);SB=bvh(sv,sf);seat_v,seat_f,*_=evaluated(seat);SE=bvh(seat_v,seat_f);legs_b=[bvh(*evaluated(o)[:2])for o in legs];FL=bvh(*evaluated(floor)[:2])
def selfpairs(v,f):
 b=bvh(v,f);q=np.array(b.overlap(b),dtype=np.int32).reshape(-1,2);q=q[q[:,0]<q[:,1]];a=f[q[:,0]];c=f[q[:,1]]
 return q[~np.any(a[:,:,None]==c[:,None,:],axis=(1,2))]
def metrics(v,f,layer=None):
 b=bvh(v,f);ret={'skin':len(b.overlap(SB)),'self':len(selfpairs(v,f)),'seat':len(b.overlap(SE)),'legs':sum(len(b.overlap(q))for q in legs_b),'floor':len(b.overlap(FL))}
 if layer is not None:ret['layer']=len(b.overlap(layer))
 return ret
def adjust_solve(base,start,ed,obs,w,steps=80,sm=.45,geom=.02,initial=35):
 A=adjacency(len(base),ed);roi=np.flatnonzero(w>1e-5);d=start-base;initial_d=d.copy()
 for k in range(initial):d+=.5*w[:,None]*(A@d-d);d[w==0]=initial_d[w==0]
 x=base+d
 for k in range(steps):
  corr=np.zeros_like(x)
  for ob,margin,limit,weight in obs:
   sd,p,n=signs(x[roi],ob);needed=np.maximum(0,margin-sd)
   if limit is not None:needed[np.linalg.norm(x[roi]-p,axis=1)>limit]=0
   if weight is not None:needed*=weight[roi]
   cur=corr[roi];extra=np.maximum(needed-np.einsum('ij,ij->i',cur,n),0);corr[roi]=cur+n*extra[:,None]
  for j in range(3):corr+=.43*w[:,None]*(A@corr-corr);corr[w==0]=0
  x+=.90*w[:,None]*corr;d=x-base;d+=sm*w[:,None]*(A@d-d);x=base+d
  if geom:x+=geom*w[:,None]*(A@x-x)
  x[w==0]=start[w==0]
 return x
def make_candidate(ob,data,v,thickness,offset,name):
 obj=bpy.data.objects.new(name,data.copy());s.collection.objects.link(obj);obj.matrix_world=ob.matrix_world.copy();mm=np.array(obj.matrix_world,dtype=float);p=(v-mm[:3,3])@np.linalg.inv(mm[:3,:3]).T;obj.data.vertices.foreach_set('co',p.astype(np.float32).ravel());obj.data.update()
 m=obj.modifiers.new('Real adaptive woven material thickness','SOLIDIFY');m.thickness=thickness;m.offset=offset;return obj
# Adaptive physical thickness in tight cloth curvature only. Keep actual material minimum.
def adaptive_thickness(obj,v,f,thickness,offset,base_metrics):
 finalv,ff,*_=evaluated(obj);bad=selfpairs(finalv,ff)
 if not len(bad):return metrics(finalv,ff)
 points=finalv[ff[np.unique(bad.ravel())]].reshape(-1,3);d,_=cKDTree(points).query(v)
 # Use small local geometric radius; retain >=0.65mm.
 w=np.clip((.016-d)/.009,0,1);w=w*w*(3-2*w)
 g=obj.vertex_groups.new(name='Actual high-curvature adaptive cloth thickness')
 m=obj.modifiers[-1];m.vertex_group=g.name;m.thickness_vertex_group=0
 best=None;vals=[]
 for factor in [.80,.60,.45,.38]:
  for i,q in enumerate(1-(1-factor)*w):g.add([i],float(q),'REPLACE')
  bpy.context.view_layer.update();fv,ff,*_=evaluated(obj);qa=metrics(fv,ff);qa['factor']=factor;vals.append(qa)
  if best is None or (qa['skin']+qa['seat']+qa['legs']+qa['floor'],qa['self'])<(best[0]['skin']+best[0]['seat']+best[0]['legs']+best[0]['floor'],best[0]['self']):best=(qa,factor)
  if not any(qa[k]for k in ('skin','self','seat','legs','floor')):break
 print('THICKNESS_TRIALS',obj.name,vals,flush=True)
 factor=best[1]
 for i,q in enumerate(1-(1-factor)*w):g.add([i],float(q),'REPLACE')
 bpy.context.view_layer.update()
 return best[0]
# First: reconstruct fitted blouse as coherent offset from smooth posed skin-fitted base, not broken old normal field.
b,f,n,e,data=evaluated(shirt,3,True);old,*_=evaluated(shirt,4);fv,ff,*_=evaluated(shirt);b_before=metrics(fv,ff);print('BLOUSE_BEFORE',b_before,flush=True)
b_trials=[]
for margin,sm,geom in [(.0045,.52,.02),(.006,.48,.02),(.007,.38,.05),(.0055,.30,.10)]:
 x=adjust_solve(b,old,e,[(SB,margin,None,None)],np.ones(len(b)),steps=100,sm=sm,geom=geom);q=metrics(x,f);print('BLOUSE_PRE',margin,sm,geom,q,flush=True)
 temp=make_candidate(shirt,data,x,.0018,1,'blouse coherent test');tv,tf,*_=evaluated(temp);a=metrics(tv,tf);print('BLOUSE_FINAL',a,flush=True);b_trials.append((q,a,x.copy(),(margin,sm,geom)));bpy.data.objects.remove(temp,do_unlink=True)
best=min(b_trials,key=lambda z:(z[1]['skin'],z[0]['self'],z[1]['self']));print('BLOUSE_BEST',best[:2],best[3],flush=True)
bl=make_candidate(shirt,data,best[2],.0018,1,'Seated coherent fitted maroon blouse')
bqa=adaptive_thickness(bl,best[2],f,.0018,1,best[0]);print('BLOUSE_ADAPT',bqa,flush=True)
# Exterior blouse surface, not inward faces of thick mesh.
BX=bvh(best[2],f);bv,bf,*_=evaluated(bl);BB=bvh(bv,bf)
# Second: continuous saree control surface; increase explicit outer overlap separation only where raw wrap overlap exists.
raw,rf,rn,re,_=evaluated(cloth,-1);rows0=np.repeat(np.arange(241),41);rr=raw-P0;rr[:,2]=0;rr/=np.maximum(np.linalg.norm(rr,axis=1,keepdims=True),1e-8)
# outer wrap rows 145..156 move outwards 5mm; preserve lower seam/tail.
u=np.clip((rows0-139)/8,0,1)*(rows0<157);u=u*u*(3-2*u);raw2=raw+rr*.005*u[:,None]
mm=np.array(cloth.matrix_world,dtype=float);local=(raw2-mm[:3,3])@np.linalg.inv(mm[:3,:3]).T;cloth.data.vertices.foreach_set('co',local.astype(np.float32).ravel());cloth.data.update();bpy.context.view_layer.update()
v,f,n,e,data=evaluated(cloth,0,True);row=np.empty(len(data.vertices),np.float32);data.attributes['source continuous row'].data.foreach_get('value',row)
lower_faces=f[np.all(row[f]<156.99,axis=1)];LB=bvh(v,lower_faces)
# Source upper strip starts from exact sewn waist tuck; let it fit over blouse and above earlier wrap.
# For lower torso waist skin and blouse contacts, correct the top band, not physical foot/hem.
up=np.clip((row-155.5)/4,0,1);up=up*up*(3-2*up);top=np.clip((v[:,2]-.53)/.055,0,1);top=top*top*(3-2*top)
w=np.maximum(up,top*(row<157)*.75)
# Use full fixed topological mask for upper and local clearance on lower contacts.
pairs=bvh(v,f).overlap(SB)
if pairs:
 pts=v[f[np.unique([i for i,j in pairs])]].reshape(-1,3);d,_=cKDTree(pts).query(v);ww=np.clip((.045-d)/.024,0,1);w=np.maximum(w,ww*ww*(3-2*ww))
# Use exact lower layer pre-thickness outward orientation. The pallu attached first few rows are exempt from separate layer.
upper_layer=np.clip((row-159)/4,0,1);upper_layer=upper_layer*upper_layer*(3-2*upper_layer)
blouse_mask=np.maximum(up,top*(row<157))
print('SAR_BASE',metrics(v,f,BB),flush=True)
# Coherent obstacle solve on whole relevant surface; prevent cloth from being folded by point projection.
p=adjust_solve(v,v,e,[(BX,.006,.045,blouse_mask),(LB,.0045,.032,upper_layer),(SE,.0035,.025,None),(SB,.0045,None,None)],w,steps=100,sm=.48,geom=.04,initial=0)
print('SAR_SOLVED_PRE',metrics(p,f,BB),flush=True)
# Systematic non-adjacent surface separation. Rows with deliberate overlap are ordered;
# upper or later wrap lies OUTSIDE lower/earlier layers. Coherent vector field and local laplacian relaxation.
A=adjacency(len(v),e)
def separate(p,iterations=12):
 x=p.copy()
 for k in range(iterations):
  bad=selfpairs(x,f)
  if not len(bad):break
  rmean=row[f].mean(1);delta=np.zeros_like(x);counts=np.zeros(len(x));local_mask=np.zeros(len(x))
  for i,j in bad:
   a,b0=f[i],f[j];ri,rj=rmean[i],rmean[j]
   if abs(ri-rj)>5:
    outer,inner=(a,b0)if ri>rj else (b0,a)
    pc=x[outer].mean(0);pi=x[inner].mean(0);n0=np.cross(x[inner[1]]-x[inner[0]],x[inner[2]]-x[inner[0]]);norm=np.linalg.norm(n0)
    if norm<1e-10:continue
    n0/=norm
    orient=pi-P0;orient[2]=0
    if np.dot(n0,orient)<0:n0=-n0
    # Outer rear tail displaced radially outward, not against the arm/seat.
    if row[outer].mean()>218:
     radial=pc-P0;radial[2]=0;radial/=max(np.linalg.norm(radial),1e-8);n0=(.65*n0+.35*radial);n0/=max(np.linalg.norm(n0),1e-8)
    delta[outer]+=n0*.0032;counts[outer]+=1;local_mask[outer]=1
   else:
    local_mask[np.r_[a,b0]]=1
  delta/=np.maximum(counts[:,None],1)
  # spatially coherent around actual intersecting topological vertices, not unrelated panels.
  m=local_mask.copy()
  for j in range(7):m=np.maximum(m,.92*(A@m));delta=.67*delta+.33*(A@delta)
  x+=delta*m[:,None]
  # localized curvature relaxation: no loss of global pleats.
  for j in range(5):x+=.16*m[:,None]*(A@x-x)
  # Explicit actual external obstacle protection with small local solve.
  wa=np.maximum(m,w*.65);x=adjust_solve(x,x,e,[(BX,.0055,.038,blouse_mask),(SE,.0035,.025,None),(SB,.0042,None,None)],wa,steps=12,sm=.35,geom=.01,initial=0)
  q=metrics(x,f,BB);print('SELF_SOLVE',k,q,flush=True)
  if q['self']==0 and q['skin']==0 and q['layer']==0 and not any(q[z]for z in ('seat','legs','floor')):break
 return x
p=separate(p,12);pre=metrics(p,f,BB);print('SAR_FINAL_PRE',pre,flush=True)
sa=make_candidate(cloth,data,p,.0018,0,'Seated coherent continuous saree surface')
vfin,ffin,*_=evaluated(sa);qfinal=metrics(vfin,ffin,BB);print('SAR_FINAL_THICK',qfinal,flush=True)
# Only if pre-surface self clear, adapt physical thickness locally; no hidden fabric.
if pre['self']==0 and qfinal['self']>0:
 adaptive_thickness(sa,p,f,.0018,0,pre);vfin,ffin,*_=evaluated(sa);qfinal=metrics(vfin,ffin,BB)
# Source objects preserved hidden in isolated diagnostic; actual derived surfaces visible only in this candidate.
cloth.hide_render=True;cloth.hide_viewport=True;shirt.hide_render=True;shirt.hide_viewport=True
result={'blouse_before':b_before,'blouse_trials':[{'pre':z[0],'final':z[1],'params':z[3]}for z in b_trials],'blouse_final':bqa,'saree_prethick':pre,'saree_final':qfinal}
(P/'seated_coherent_solver_qa.json').write_text(json.dumps(result,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(P/'Seated_Coherent_Garment_Solver_REVIEW.blend'))
print('RESULT',result,flush=True)
# Strict gate, no render if any visible-defect-related pair remains.
if not any(bqa[k]for k in ('skin','self','seat','legs','floor')) and not any(qfinal[k]for k in ('skin','self','seat','legs','floor','layer')):
 F=Vector((-.858,-.514,0)).normalized();L=Vector((0,0,1)).cross(F);U=Vector((0,0,1));pp=r.pose.bones['pelvis'].head.copy()
 s.cycles.samples=6;s.cycles.use_denoising=False;s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100;s.render.use_sequencer=False;s.render.image_settings.file_format='PNG'
 for a,name in [(28,'threequarter'),(86,'side'),(155,'rear')]:
  c=s.camera;c.animation_data_clear();d=F*math.cos(math.radians(a))+L*math.sin(math.radians(a));t=pp.copy();t.z=.63;t+=F*.08;c.location=t+d*2.6+U*.2;c.rotation_quaternion=(t-c.location).to_track_quat('-Z','Y');c.data.lens=40;s.render.filepath=str(P/f'Seated_Coherent_{name}.png');bpy.ops.render.render(write_still=True)
