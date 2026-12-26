"""Localized connected elder hand/wrist/forearm sculpt and digit binding.
Preserves existing CC0 topology, hand stature, joints, approved face/body/saree.
No generated geometry pieces or animation; this is a rest/pose review candidate.
"""
import bpy,math,numpy as np
from mathutils import Vector

def smooth(a,b,t):
 t=max(0.,min(1.,(t-a)/(b-a)));return t*t*(3-2*t)
def mix(a,b,t):return a*(1-t)+b*t

def anatomy_maps(body,rig):
 B=rig.data.bones;co=np.array([v.co[:]for v in body.data.vertices]);names={g.index:g.name for g in body.vertex_groups};old=[{names[g.group]:float(g.weight)for g in v.groups if names[g.group] in B}for v in body.data.vertices];delta=np.zeros_like(co);maps=[dict(w)for w in old];stats={};regions={}
 for sd in 'lr':
  W=np.array(B[sd+'-hand'].head_local);M=np.array(B[sd+'-finger-3-1'].head_local);Y=M-W;L=np.linalg.norm(Y);Y/=L;X=np.array(B[sd+'-finger-2-1'].head_local-B[sd+'-finger-5-1'].head_local);X-=Y*X.dot(Y);X/=np.linalg.norm(X);Z=np.cross(X,Y);axis=np.array([X,Y,Z]);P=(co-W)@axis.T
  E=np.array(B[sd+'-forearm'].head_local);fa=W-E;FL=np.linalg.norm(fa);F=fa/FL;fp=(co-E)@F;fp0=E+fp[:,None]*F;fr=co-fp0
  relevant=np.array([sum(x for n,x in w.items()if n.startswith(sd+'-finger-')or n in (sd+'-hand',sd+'-forearm')) for w in old]);ids=np.flatnonzero((relevant>.65)&(np.abs(co[:,0])>.285));fore=np.flatnonzero((relevant>.65)&(fp>.22*FL)&(fp<FL+.008)&(P[:,1]<.015)&(np.linalg.norm(fr,axis=1)<.075))
  # Native rest chain geometry: nearest own phalanx centerlines determine
  # digit membership. Existing weight is used only to break near-web ties.
  starts=[];ends=[];lens=[];axes=[]
  for fi in range(1,6):
   for j in range(1,4):
    b=B[f'{sd}-finger-{fi}-{j}'];a=np.array(b.head_local);e=np.array(b.tail_local);d=e-a;length=np.linalg.norm(d);starts.append(a);ends.append(e);lens.append(length);axes.append(d/length)
  starts=np.array(starts);lens=np.array(lens);axes=np.array(axes);p=co[:,None,:]-starts[None,:,:];prof=(p*axes).sum(2);closest=starts[None,:,:]+np.clip(prof,0,lens)[...,None]*axes[None,:,:];dist=np.linalg.norm(co[:,None,:]-closest,axis=2);scores=dist.copy()
  for f in range(1,6):
   oldmass=np.array([sum(x for n,x in w.items()if n.startswith(f'{sd}-finger-{f}-'))for w in old]);scores[:,(f-1)*3:f*3]-=.0025*oldmass[:,None]
  idx=scores.argmin(1);digit=idx//3+1;seg=idx%3;arc=np.zeros(len(co));cum=np.zeros((5,4));cum[:,1:]=np.cumsum(lens.reshape(5,3),axis=1)
  for k in ids:
   j=idx[k];f=digit[k];g=seg[k];arc[k]=cum[f-1,g]+prof[k,j]
  # Continuous tapered forearm (not upper-arm or skin under sleeve).
  for k in fore:
   t=fp[k]/FL;fade=smooth(.22,.45,t)*(1-smooth(.965,1.06,t));scale=.11*fade*(1-.42*smooth(.8,1.,t));delta[k]+=fr[k]*scale
  # Decompose actual palm/wrist skin into transverse and depth axes;
  # make the thenar/hypothenar pads fuller, keep MCP roots and hand length.
  digitids={f:[]for f in range(1,6)};changed_weights=0
  for k in ids:
   q=P[k];j=idx[k];f=int(digit[k]);g=int(seg[k]);length=cum[f-1,-1];u=arc[k];digit_start=cum[f-1,1] if f==1 else 0.
   # Keep little-finger web and thumb metacarpal palm continuity. Distal
   # digits entirely transition from old mixed-neighbor weights to their own chain.
   alpha=smooth(digit_start+.002,digit_start+.018,u) if dist[k,j]<.026 else 0.
   if f!=1 and q[1]<.055:alpha*=smooth(.045,.07,q[1])
   if f==1:alpha*=smooth(.02,.035,q[1])
   palm=(1-alpha)*smooth(-.012,.02,q[1])*(1-smooth(.09,.115,q[1]));
   # Smooth flesh expansion at palm, narrower wrist held by original bangle.
   delta[k]+=palm*(X*q[0]*.045+Z*q[2]*.13)
   # Radial finger shape sculpt in each actual phalange frame. Preserve axial length;
   # modest extra flex-pad/knuckle fullness, avoid cylindrical replacement fingers.
   if alpha>0:
    radial=co[k]-(starts[j]+prof[k,j]*axes[j]);u0=max(0,min(length,u));joint_dist=min(abs(u0-x)for x in cum[f-1,1:3]);joint_full=.035*math.exp(-(joint_dist/.0045)**2)
    gain=({1:.10,2:.17,3:.20,4:.18,5:.14}[f]+joint_full)*(1-.22*smooth(.72,1.,u0/length));delta[k]+=radial*gain*alpha
   # Preserve the existing approved longitudinal bone blend. Remove only
   # clearly erroneous *other digit* contribution from own-dominant distal
   # skin; do not rebuild MCP/PIP weight transitions from nearest segment.
   masses={f0:sum(x for n,x in old[k].items()if n.startswith(f'{sd}-finger-{f0}-'))for f0 in range(1,6)}
   own_mass=masses[f];other_mass=sum(masses.values())-own_mass
   if own_mass>.70 and own_mass==max(masses.values()) and other_mass>.015:
    w=smooth(digit_start+.018,digit_start+.042,u)*.85
    if w>1e-6:
     merged=dict(old[k]);removed=0.
     for n,x in old[k].items():
      if n.startswith(sd+'-finger-') and not n.startswith(f'{sd}-finger-{f}-'):
       removed+=x*w;merged[n]=x*(1-w)
     for n,x in old[k].items():
      if n.startswith(f'{sd}-finger-{f}-'):merged[n]+=removed*x/own_mass
     maps[k]={n:x/sum(merged.values())for n,x in merged.items()if x>1e-6};changed_weights+=1
   if alpha>.96:digitids[f].append(int(k))
  regions[sd]={f:digitids[f]for f in digitids};stats[sd]={'palm_axis_length_mm':float(L*1000),'forearm_axis_length_mm':float(FL*1000),'distal_digits_by_count':{str(f):len(x)for f,x in digitids.items()},'weight_adjusted_vertices':changed_weights,'forearm_morph_vertices':len(fore)}
 # Normalize weight sums exactly after thresholding; preserve all unedited maps.
 for k,w in enumerate(maps):
  total=sum(w.values());
  if total>0:maps[k]={n:x/total for n,x in w.items()}
 return co,delta,old,maps,regions,stats

def apply_anatomy(body,rig,proxy=None):
 co,delta,old,maps,regions,stats=anatomy_maps(body,rig);changed=np.linalg.norm(delta,axis=1)>1e-8;weight_changed=[k for k,(a,b)in enumerate(zip(old,maps)) if any(abs(a.get(n,0)-b.get(n,0))>1e-4 for n in set(a)|set(b))]
 for ob in (body,proxy):
  if ob is None:continue
  assert len(ob.data.vertices)==len(co),'Collision skin topology mismatch'
  assert np.max(np.linalg.norm(np.array([v.co[:]for v in ob.data.vertices])-co,axis=1))<1e-7,'Collision skin baseline differs'
  # Keep same facial shape keys, every basis-relative delta preserved.
  if ob.data.shape_keys:
   for key in ob.data.shape_keys.key_blocks:
    for i in np.flatnonzero(changed):key.data[int(i)].co+=Vector(delta[i])
  else:
   for i in np.flatnonzero(changed):ob.data.vertices[int(i)].co+=Vector(delta[i])
  for i in weight_changed:
   v=ob.data.vertices[i]
   for g in list(v.groups):
    if ob.vertex_groups[g.group].name in rig.data.bones:ob.vertex_groups[g.group].remove([i])
   for n,x in maps[i].items():
    g=ob.vertex_groups.get(n)
    if g and x>0:g.add([i],float(x),'REPLACE')
  ob.data.update()
 return {'changed_vertices':int(changed.sum()),'changed_binding_vertices':len(weight_changed),'max_mesh_delta_mm':float(np.linalg.norm(delta,axis=1).max()*1000),'outside_unchanged':int((~changed).sum()),'stats':stats,'regions':regions}
