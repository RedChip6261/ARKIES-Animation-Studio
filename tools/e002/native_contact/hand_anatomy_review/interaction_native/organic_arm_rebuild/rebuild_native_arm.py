"""Rebind actual CC0 elderly arm to anatomical adjacent joint chains.
Restore real rigid segment behavior with gradual elbow/wrist axes, localized DQ.
Do not alter Krishna, facial/costume geometry or original skeleton/actions.
Static candidate only; original contact animation requires later reauthoring.
"""
import bpy,numpy as np,math,json
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;r=bpy.data.objects['Lakshmi armature'];body=bpy.data.objects['Lakshmi unique elderly female body'];proxy=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'))
B=r.data.bones;co=np.array([v.co[:]for v in body.data.shape_keys.key_blocks['Basis'].data]);pc=np.array([v.co[:]for v in proxy.data.vertices]);assert np.max(np.linalg.norm(co-pc,axis=1))<1e-6
names={g.index:g.name for g in body.vertex_groups};old=[{names[g.group]:g.weight for g in v.groups}for v in body.data.vertices];new=[dict(w)for w in old];dq=np.zeros(len(co));delta=np.zeros_like(co);protected=np.ones(len(co),bool);stats={}
def smooth(a,b,t):
 t=np.clip((t-a)/(b-a),0,1);return t*t*(3-2*t)
def unit(a):return a/np.linalg.norm(a)
for sd in 'lr':
 upper=sd+'-upper_arm';fore=sd+'-forearm';hand=sd+'-hand';ft=sd+'-finger-';tags=(upper,fore,hand,ft)
 S=np.array(B[upper].head_local);E=np.array(B[fore].head_local);W=np.array(B[hand].head_local);M=np.array(B[sd+'-finger-3-1'].head_local);U=unit(E-S);F=unit(W-E);H=unit(M-W);EB=unit(U+F);WB=unit(F+H)
 pu=(co-S)@U;pe=(co-E)@EB;pw=(co-W)@WB;pf=(co-E)@F;L=np.linalg.norm(W-E)
 own=np.array([sum(v for n,v in w.items()if n.startswith(tags))for w in old]);digi=np.array([sum(v for n,v in w.items()if n.startswith(ft))for w in old]);arms=np.array([w.get(upper,0)+w.get(fore,0)for w in old]);arm_region=(own>.25)&(np.abs(co[:,0])>.17)
 # Blend shoulder only near the actual shoulder joint; elbow/wrist transitions
 # belong to adjacent bones and do not influence the entire forearm.
 sh=smooth(.018,.075,pu);sh[pe>-.075]=1
 alpha=smooth(.30,.89,own)*sh;alpha[~arm_region]=0
 elbow=smooth(-.055,.050,pe)
 wrist=smooth(-.043,.032,pw)
 # High finger dominance preserves existing longitudinal phalanx weights and
 # adjacent finger joint blends; upstream arm influence removed from true palm.
 for k in np.flatnonzero(alpha>1e-7):
  hbits={n:v for n,v in old[k].items()if n==hand or n.startswith(ft)};hs=sum(hbits.values())
  if hs<1e-7:hbits={hand:1.};hs=1.
  target={upper:(1-elbow[k])*(1-wrist[k]),fore:elbow[k]*(1-wrist[k])}
  # Near wrist only hand, not far finger influence. Reintroduce original
  # fingers gradually beyond palm heel.
  digfade=float(smooth(.02,.060,pw[k]))
  for n,w in hbits.items():
   part=w/hs*wrist[k];target[n]=target.get(n,0)+part*(digfade if n.startswith(ft) else 1.)
   if n.startswith(ft):target[hand]=target.get(hand,0)+part*(1-digfade)
  # Do not change distal finger binding when already fully hand-local.
  if digi[k]>.35 and pw[k]>.050:
   upstream=sum(v for n,v in old[k].items()if n in (upper,fore))
   if upstream<1e-4:target=dict(old[k])
  keys=set(old[k])|set(target);blend=alpha[k]*.62;merged={n:(1-blend)*old[k].get(n,0)+blend*target.get(n,0)for n in keys};total=sum(merged.values());new[k]={n:x/total for n,x in merged.items()if x>1e-8}
  protected[k]=False
 # Smooth DQ over entire arm rather than a sudden wrist-only bump. The original
 # LBS continues outside this actual arm region. Real elbow bends preserve volume.
 dq=np.maximum(dq,alpha*.88)
 # Restore natural radial wrist fullness modestly. Prior oversized geometry
 # and large bangles were rejected. Straight segment behavior comes from weights.
 p=(co-W)@F;rad=co-W-p[:,None]*F;local=(smooth(-.052,-.017,p)*(1-smooth(.006,.037,p))*smooth(.48,.94,own)*(1-smooth(.08,.25,digi)));local[~arm_region]=0
 X=np.array(B[sd+'-finger-2-1'].head_local-B[sd+'-finger-5-1'].head_local);X=unit(X-X.dot(F)*F);Z=np.cross(X,F);xx=(co-W)@X;zz=(co-W)@Z
 delta+=X[None,:]*(xx[:,None]*local[:,None]*.055)+Z[None,:]*(zz[:,None]*local[:,None]*.095)
 # Audit stationary middle segment old vs new unrelated influence.
 fore_mid=(pf>.062)&(pf<L-.055)&(np.linalg.norm(co-(E+pf[:,None]*F),axis=1)<.065)&(own>.72)&(pe>.042)&(pw<-.050)
 k=np.flatnonzero(fore_mid)
 stats[sd]={'forearm_middle_vertices':len(k),'old_forearm_weight_mean':float(np.mean([old[i].get(fore,0)for i in k])),'new_forearm_weight_mean':float(np.mean([new[i].get(fore,0)for i in k])),'old_hand_weight_mean':float(np.mean([old[i].get(hand,0)for i in k])),'new_hand_weight_mean':float(np.mean([new[i].get(hand,0)for i in k]))}
changed=np.flatnonzero(np.linalg.norm(delta,axis=1)>1e-8);wc=[i for i,(a,b)in enumerate(zip(old,new))if any(abs(a.get(n,0)-b.get(n,0))>1e-5 for n in set(a)|set(b))]
for ob in (body,proxy):
 if ob.data.shape_keys:
  for key in ob.data.shape_keys.key_blocks:
   for i in changed:key.data[int(i)].co+=Vector(delta[i])
 else:
  for i in changed:ob.data.vertices[int(i)].co+=Vector(delta[i])
 for i in wc:
  for g in list(ob.data.vertices[i].groups):
   name=ob.vertex_groups[g.group].name
   if name in B:ob.vertex_groups[g.group].remove([i])
  for n,x in new[i].items():
   if n in B:
    ob.vertex_groups[n].add([i],float(x),'REPLACE')
 vg=ob.vertex_groups.new(name='Anatomical arm volume blend')
 for i in np.flatnonzero(dq>1e-7):vg.add([int(i)],float(dq[i]),'REPLACE')
 md=ob.modifiers.new('Adjacent arm chain volume preservation','ARMATURE');md.object=r;md.use_deform_preserve_volume=True;md.use_multi_modifier=True;md.vertex_group=vg.name;ob.data.update()
s.frame_set(82);bpy.context.view_layer.update()
out={'sculpt_vertices':len(changed),'weight_changed_vertices':len(wc),'volume_mask_vertices':int((dq>1e-7).sum()),'max_rest_delta_mm':float(np.linalg.norm(delta,axis=1).max()*1000),'weights':stats,'sculpt_ids':changed.tolist(),'binding_ids':wc,'volume_ids':np.flatnonzero(dq>1e-7).tolist()}
Path('soft_rebuild_receipt.json').write_text(json.dumps(out,indent=2));print('BIND',json.dumps({k:v for k,v in out.items()if not k.endswith('_ids')}),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'E002_Ammamma_Soft_Arm_Bind_Candidate.blend'))
