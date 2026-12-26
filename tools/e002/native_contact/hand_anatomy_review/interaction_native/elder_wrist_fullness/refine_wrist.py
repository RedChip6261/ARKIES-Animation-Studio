"""Localized organic distal forearm and wrist correction.
Input: exact E002_V11_Krishna_Wrist_Yarn_Candidate.blend.
No bone length, finger weights/digits, motion, face, costume, hero or source topology changes.
"""
import bpy,numpy as np,json,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
s=bpy.context.scene;r=bpy.data.objects['Lakshmi armature'];body=bpy.data.objects['Lakshmi unique elderly female body'];proxy=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'))
co=np.array([v.co[:]for v in body.data.shape_keys.key_blocks['Basis'].data]);pc=np.array([v.co[:]for v in proxy.data.vertices]);assert np.max(np.linalg.norm(co-pc,axis=1))<1e-6
names={g.index:g.name for g in body.vertex_groups};maps=[{names[g.group]:g.weight for g in v.groups}for v in body.data.vertices];delta=np.zeros_like(co);sections={};allowed={}
def smooth(a,b,x):
 x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
for sd in 'lr':
 B=r.data.bones;W=np.array(B[sd+'-hand'].head_local);E=np.array(B[sd+'-forearm'].head_local);F=W-E;L=np.linalg.norm(F);F/=L;X=np.array(B[sd+'-finger-2-1'].head_local-B[sd+'-finger-5-1'].head_local);X-=X.dot(F)*F;X/=np.linalg.norm(X);Z=np.cross(X,F)
 q=co-W;p=q@F;xx=q@X;zz=q@Z
 own=np.array([sum(w for n,w in m.items() if n in (sd+'-forearm',sd+'-hand'))for m in maps]);dig=np.array([sum(w for n,w in m.items() if n.startswith(sd+'-finger-'))for m in maps])
 # Distal forearm has a gradual human taper: ~59mm mid-distal to ~56mm wrist,
 # increased soft tissue in depth rather than an inflated cylindrical arm.
 # Base of palm follows new wrist smoothly, tapering to EXACT original digits.
 gain=smooth(-.147,-.052,p)*(1-smooth(.008,.041,p))
 gain*=smooth(.40,.95,own)*(1-smooth(.02,.18,dig))
 eligible=(np.hypot(xx,zz)<.075)&(p<.041)&(p>-.147)
 xgain=(.065+.245*smooth(-.075,-.015,p))*gain;zgain=(.075+.385*smooth(-.075,-.015,p))*gain
 # At the middle of the forearm taper softly; preserve elbow and blouse geometry.
 # Recenter expansion around slightly offset organic cross-section, not the bone axis.
 cx=-.0018;cz=-.0014*(1 if sd=='l' else -1)
 dd=(xx-cx)[:,None]*X*xgain[:,None]+(zz-cz)[:,None]*Z*zgain[:,None];dd[~eligible]=0
 delta+=dd;allowed[sd]=np.flatnonzero(np.linalg.norm(dd,axis=1)>1e-8).tolist()
 def measure(v):
  t=v-W;vals=[]
  for loc in [-.10,-.075,-.06,-.04,-.025,-.015,-.005,.005,.015,.025]:
   sel=(own>.52)&(np.hypot(xx,zz)<.09)&(abs(p-loc)<.007)
   vals.append({'p_mm':1000*loc,'count':int(sel.sum()),'width_mm':float(np.ptp((t@X)[sel])*1000) if sel.any() else None,'depth_mm':float(np.ptp((t@Z)[sel])*1000) if sel.any() else None})
  return vals
 sections[sd]={'before':measure(co),'after':measure(co+dd)}
changed=np.flatnonzero(np.linalg.norm(delta,axis=1)>1e-8)
for key in body.data.shape_keys.key_blocks:
 for i in changed:key.data[int(i)].co+=Vector(delta[i])
for i in changed:proxy.data.vertices[int(i)].co+=Vector(delta[i])
body.data.update();proxy.data.update()
# Fit existing rigid bangle mesh (not redesigned) to actual cross-sections
# across extreme pose samples. Preserve thickness of its metal tubing.
bang=[o for o in s.objects if 'aged brass bangle' in o.name]
# A rigid bangle should ride just proximal to the flexing wrist crease.
# Shift the pair 12mm up forearm while keeping its existing design and spacing.
for o in bang:o.location.y-=.012
def evaluated(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();m.calc_loop_triangles()
 v=np.array([(ev.matrix_world@v.co)[:] for v in m.vertices]);f=np.array([t.vertices[:]for t in m.loop_triangles]);ev.to_mesh_clear();return v,f
def section_triangles(v,f,o,offset=0):
 # Find skin triangle intersections with the bangle's local plane.
 M=np.asarray(o.matrix_world.inverted());p=v@M[:3,:3].T+M[:3,3];z=p[:,2]-offset;t=p[f];z=z[f];sel=(z.min(1)<=0)&(z.max(1)>=0);t=t[sel];z=z[sel];out=[]
 for i,j in [(0,1),(1,2),(2,0)]:
  ok=(z[:,i]*z[:,j]<=0)&(np.abs(z[:,i]-z[:,j])>1e-9)
  T=z[ok,i]/(z[ok,i]-z[ok,j]);out.extend((t[ok,i]+T[:,None]*(t[ok,j]-t[ok,i]))[:,:2])
 out=np.array(out)
 # Filter other body sections far from ring.
 return out[np.linalg.norm(out,axis=1)<.065] if len(out) else np.empty((0,2))
# Initial existing metal ring profile. Grow radius physically not thickening tube.
# Compute max skin coverage footprint relative to rigid ring local center.
samples={o.name:[]for o in bang}
for fr in range(1,145,6):
 s.frame_set(fr);bpy.context.view_layer.update();v,f=evaluated(body)
 for o in bang:
  sd=o.name[0]; own=np.array([sum(w for n,w in m.items()if n in (sd+'-forearm',sd+'-hand') or n.startswith(sd+'-finger-'))for m in maps]); W=np.array(r.data.bones[sd+'-hand'].head_local);E=np.array(r.data.bones[sd+'-forearm'].head_local);F=(W-E)/np.linalg.norm(W-E);ax=(co-W)@F;mask=(own>.30)&(ax>-.08)&(ax<.016);specific=f[np.all(mask[f],axis=1)]
  pts=np.concatenate([section_triangles(v,specific,o,z)for z in [-.002,0,.002]])
  if len(pts):samples[o.name].append(np.linalg.norm(pts,axis=1).max())
fits={}
for o in bang:
 orig=np.array([v.co[:]for v in o.data.vertices]);rad=np.linalg.norm(orig[:,:2],axis=1);inner=rad.min();outer=rad.max();assert inner>0.015
 # fixed rigid gold jewellery: actual maximum skin radius + 1.1mm clearance
 req=max(samples[o.name])+0.0011;grow=max(0,req-inner)
 for i,v in enumerate(o.data.vertices):
  xy=orig[i,:2];v.co.x=xy[0]*(1+grow/rad[i]);v.co.y=xy[1]*(1+grow/rad[i])
 o.data.update();fits[o.name]={'inner_radius_before_local_mm':float(inner*1000),'max_skin_section_local_mm':float(max(samples[o.name])*1000),'inner_radius_after_local_mm':float((inner+grow)*1000),'tube_radius_mm':float((outer-inner)*500),'radial_growth_mm':float(grow*1000)}
s.frame_set(82)
receipt={'changed_vertices':len(changed),'total_vertices':len(co),'untouched_vertices':len(co)-len(changed),'max_delta_mm':float(np.max(np.linalg.norm(delta,axis=1))*1000),'sections':sections,'bangles':fits,'changed_ids':changed.tolist(),'finger_dom_vertices_changed':int(sum(any(n.startswith(('l-finger-','r-finger-'))and w>.18 for n,w in maps[i].items())for i in changed))}
Path('refine_receipt.json').write_text(json.dumps(receipt,indent=2));print('RECEIPT',json.dumps({k:v for k,v in receipt.items()if k!='changed_ids'}),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'E002_Ammamma_Wrist_Fullness_Candidate.blend'))
