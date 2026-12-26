"""Refine the independent elderly original connected hand: joint contour, tendon,
palm pads/creases and natural nail beds on its actual mesh. No replacement parts.
Retain exact underlying bones, existing approved face and sari.
"""
import bpy,numpy as np,math,json
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;r=bpy.data.objects['Lakshmi armature'];body=bpy.data.objects['Lakshmi unique elderly female body'];proxy=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));B=r.data.bones
co=np.array([v.co[:]for v in body.data.shape_keys.key_blocks['Basis'].data]);names={g.index:g.name for g in body.vertex_groups};weights=[{names[g.group]:g.weight for g in v.groups}for v in body.data.vertices];assert np.max(np.linalg.norm(co-np.array([v.co[:]for v in proxy.data.vertices]),axis=1))<1e-6
delta=np.zeros_like(co);crease=np.zeros(len(co));nail=np.zeros(len(co));tendon=np.zeros(len(co));regions={}
def smooth(a,b,x):
 x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def unit(a):return a/max(1e-9,np.linalg.norm(a))
for sd in 'lr':
 W=np.array(B[sd+'-hand'].head_local);M=np.array(B[sd+'-finger-3-1'].head_local);I=np.array(B[sd+'-finger-2-1'].head_local);L=np.array(B[sd+'-finger-5-1'].head_local);Y=unit(M-W);X=unit((I-L)-Y*np.dot(I-L,Y));Z=np.cross(X,Y);T=np.array(B[sd+'-finger-1-3'].tail_local);P=Z*(1 if (T-W).dot(Z)>0 else -1);D=-P
 p=co-W;px=p@X;py=p@Y;pz=p@D;own=np.array([sum(v for n,v in w.items()if n==sd+'-hand' or n.startswith(sd+'-finger-'))for w in weights]);dm=np.array([[sum(v for n,v in w.items()if n.startswith(f'{sd}-finger-{f}-'))for f in range(1,6)]for w in weights]);di=dm.argmax(1)+1;dsum=dm.sum(1);elig=(own>.65)&(abs(co[:,0])>.28)
 # Palm surface is a real connected part, with raised dorsal tendons and a gently
 # rounded thenar/hypothenar pad. Small age appropriate signs, not exaggerated veins.
 pm=elig*smooth(.005,.025,py)*(1-smooth(.072,.092,py))*(1-smooth(.20,.60,dsum))
 upper=pm*smooth(.006,.018,pz);lower=pm*smooth(.006,.018,-pz)
 dorsal_ridge=np.zeros(len(co))
 for f in range(2,6):
  root=np.array(B[f'{sd}-finger-{f}-1'].head_local)-W;rx=root@X;ry=root@Y
  xline=rx*(.30+.70*np.clip(py/max(.05,ry),0,1))
  ridge=np.exp(-((px-xline)/.0045)**2)*smooth(.018,.036,py)*(1-smooth(ry-.012,ry+.002,py))
  dorsal_ridge=np.maximum(dorsal_ridge,ridge)
  # Distinct MCP ridge; real bone-led flesh, not attached geometric beads.
  knuckle=np.exp(-((px-rx)/.0075)**2-((py-ry)/.0085)**2)
  delta+=D[None,:]*(.00085*upper*knuckle)[:,None]
 delta+=D[None,:]*(upper*(.00110*dorsal_ridge-.00025))[:,None];tendon=np.maximum(tendon,upper*dorsal_ridge)
 # The thenar pad stays convex, the central palm slightly recessed at organic
 # flexion lines. Full palm shape remains age-appropriate and not inflamed.
 thenar=np.exp(-((px-.023)/.019)**2-((py-.034)/.024)**2)
 hypo=np.exp(-((px+.025)/.018)**2-((py-.028)/.021)**2)
 delta+=P[None,:]*(lower*(.0011*thenar+.0008*hypo))[:,None]
 heart=np.exp(-((py-(.068-.16*px))/.0026)**2)*smooth(-.038,-.023,px)*(1-smooth(.021,.035,px))
 head=np.exp(-((py-(.047+.24*px))/.0028)**2)*smooth(-.030,-.018,px)*(1-smooth(.024,.039,px))
 lifex=.012+.023*((py-.031)/.046)**2;life=np.exp(-((px-lifex)/.0028)**2)*smooth(.012,.024,py)*(1-smooth(.061,.077,py))
 palmar_line=np.maximum.reduce([heart,head,life])*lower
 delta-=P[None,:]*(.00055*palmar_line)[:,None];crease=np.maximum(crease,palmar_line*.85)
 # Fingers retain their own authored joint chains and axial lengths.
 # Subtle asymmetric joint widths, dorsal knuckles, and normal tapered distal beds.
 for f in range(1,6):
  starts=np.array([B[f'{sd}-finger-{f}-{j}'].head_local[:]for j in (1,2,3)]);ends=np.array([B[f'{sd}-finger-{f}-{j}'].tail_local[:]for j in (1,2,3)]);lens=np.linalg.norm(ends-starts,axis=1);axes=(ends-starts)/lens[:,None];cum=np.concatenate([[0.],np.cumsum(lens)])
  q=co[:,None,:]-starts[None,:,:];pr=(q*axes).sum(2);cl=starts[None,:,:]+np.clip(pr,0,lens)[...,None]*axes[None,:,:];dist=np.linalg.norm(co[:,None,:]-cl,axis=2);seg=dist.argmin(1);score=dm[:,f-1];membership=elig&(di==f)&(score>.26)
  for k in np.flatnonzero(membership):
   j=seg[k];t=pr[k,j];u=cum[j]+t;fade=float(smooth(.006,.018,u))*float(smooth(.26,.80,score[k]))
   if fade<1e-7:continue
   axis=axes[j];rad=co[k]-(starts[j]+t*axis);nr=np.linalg.norm(rad)
   if nr<1e-7:continue
   d=unit(D-axis*np.dot(axis,D));palm=-d;side=unit(np.cross(axis,d));rd=np.dot(rad,d);rn=rad/nr
   jointdist=min(abs(u-x)for x in cum[1:3]);joint=math.exp(-(jointdist/.0045)**2)
   shaft=1-joint;delta[k]+=rad*(.075*joint-.025*shaft)*fade
   # Knuckle crest and real crease compression in the same continuous skin.
   top=float(smooth(.1,.75,np.dot(rn,d)));bottom=float(smooth(.1,.75,np.dot(rn,palm)))
   delta[k]+=d*(.00075*joint*top-.00025*joint*bottom)*fade
   crease[k]=max(crease[k],joint*bottom*fade*.65)
   if j==2:
    t0=t/lens[j];width=abs(np.dot(rad,side))/max(.004,nr);ndot=np.dot(rn,d)
    bed=smooth(.22,.40,t0)*(1-smooth(.82,.96,t0))*smooth(.40,.82,ndot)*(1-smooth(.65,.86,width))*fade
    # The distal top skin itself becomes the gently flattened nail plate.
    # No mesh is pasted or floating and no material change reaches the face.
    nail[k]=max(nail[k],bed)
    delta[k]-=d*(.00028*bed)
    # retain a softly rounded tip rather than a squared-off geometric cap
    delta[k]-=rad*.018*smooth(.74,.98,t0)*fade
 regions[sd]={'hand_eligible':int(elig.sum()),'palm_effect_vertices':int((pm>1e-7).sum()),'nail_vertices':int(((nail>.06)&elig).sum()),'knuckle_crease_vertices':int(((crease>.05)&elig).sum())}
changed=np.flatnonzero(np.linalg.norm(delta,axis=1)>1e-8)
for ob in (body,proxy):
 if ob.data.shape_keys:
  for key in ob.data.shape_keys.key_blocks:
   for i in changed:key.data[int(i)].co+=Vector(delta[i])
 else:
  for i in changed:ob.data.vertices[int(i)].co+=Vector(delta[i])
 ob.data.update()
# Original body already uses point-domain painted skin color. Subtle age and
# natural nail tones are actual material attributes on the same topology.
attr=body.data.color_attributes.get('Lakshmi painted skin and blouse');assert attr and attr.domain=='POINT'
painted=[]
for i in np.flatnonzero((crease>.001)|(nail>.001)|(tendon>.001)):
 base=np.array(attr.data[int(i)].color);rgb=base[:3].copy();rgb*=1-.085*crease[i]
 rgb=rgb*(1-.10*nail[i])+(base[:3]+np.array([.065,.035,.035]))*.10*nail[i]
 # Slightly opaque warm nail tone; not a white painted fingernail.
 rgb+=np.array([.036,.026,.030])*nail[i]
 rgb+=np.array([-.003,.003,.002])*tendon[i]
 attr.data[int(i)].color=(*np.clip(rgb,0,1),float(base[3]));painted.append(int(i))
s.frame_set(82);bpy.context.view_layer.update()
res={'sculpt_vertices':len(changed),'material_vertices':len(painted),'max_mesh_delta_mm':float(np.linalg.norm(delta,axis=1).max()*1000),'regions':regions,'sculpt_ids':changed.tolist(),'paint_ids':painted}
Path('organic_surface_receipt.json').write_text(json.dumps(res,indent=2));print('SCULPT',json.dumps({k:v for k,v in res.items()if not k.endswith('_ids')}),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'E002_Ammamma_Organic_Arm_Static_Candidate.blend'))
