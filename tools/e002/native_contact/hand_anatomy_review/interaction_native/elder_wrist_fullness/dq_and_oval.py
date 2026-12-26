"""Localized wrist volume compensation and oval bangle fitting, based on actual pose surfaces."""
import bpy, numpy as np, math,json
from mathutils import Vector
from pathlib import Path
s=bpy.context.scene;r=bpy.data.objects['Lakshmi armature'];body=bpy.data.objects['Lakshmi unique elderly female body'];proxy=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'))
receipt=json.loads(Path('refine_receipt.json').read_text());co=np.array([v.co[:]for v in body.data.shape_keys.key_blocks['Basis'].data]);names={g.index:g.name for g in body.vertex_groups};maps=[{names[g.group]:g.weight for g in v.groups}for v in body.data.vertices]
def smooth(a,b,x):
 x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def evaluated(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();m.calc_loop_triangles();v=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',v);M=np.asarray(ev.matrix_world);v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3];f=np.empty(len(m.loop_triangles)*3,dtype=np.int32);m.loop_triangles.foreach_get('vertices',f);ev.to_mesh_clear();return v,f.reshape(-1,3)
mask=np.zeros(len(co))
for sd in 'lr':
 W=np.array(r.data.bones[sd+'-hand'].head_local);E=np.array(r.data.bones[sd+'-forearm'].head_local);F=(W-E)/np.linalg.norm(W-E);p=(co-W)@F
 own=np.array([sum(w for n,w in m.items() if n in (sd+'-forearm',sd+'-hand'))for m in maps]);digit=np.array([sum(w for n,w in m.items() if n.startswith(sd+'-finger-'))for m in maps])
 g=smooth(-.055,-.018,p)*(1-smooth(.008,.033,p))*smooth(.5,.95,own)*(1-smooth(.015,.13,digit))
 mask=np.maximum(mask,g)
mask*=.30 # restrained local correction; full DQ caused an outer wrist lump in the actual frame 82
ids=np.flatnonzero(mask>1e-6)
# Actual Blender dual-quaternion blend applied only at the flexing wrist seam;
# verify multi-modifier: EXACT original evaluated coordinates outside mask.
s.frame_set(82);bpy.context.view_layer.update();v0,_=evaluated(body)
for ob in (body,proxy):
 vg=ob.vertex_groups.new(name='Local wrist volume blend')
 for i in ids:vg.add([int(i)],float(mask[i]),'REPLACE')
 md=ob.modifiers.new('Preserve wrist volume locally','ARMATURE');md.object=r;md.use_deform_preserve_volume=True;md.use_multi_modifier=True;md.vertex_group=vg.name
bpy.context.view_layer.update();v1,_=evaluated(body);d=np.linalg.norm(v1-v0,axis=1);outside=float(np.max(d[mask<=1e-6]));print('DQ change',len(ids),float(d.max()*1000),outside*1000,flush=True)
assert outside<5e-6,'multi modifier affects vertices outside wrist region'
# Refit identical original gold toruses in an oriented oval. Select only the
# corresponding contiguous forearm near wrist; no other hand surface used to fit.
bang=[o for o in s.objects if 'aged brass bangle' in o.name];samples={o.name:[]for o in bang};face_masks={}
for o in bang:
 sd=o.name[0];W=np.array(r.data.bones[sd+'-hand'].head_local);E=np.array(r.data.bones[sd+'-forearm'].head_local);F=(W-E)/np.linalg.norm(W-E);p=(co-W)@F;own=np.array([sum(w for n,w in m.items()if n in (sd+'-forearm',sd+'-hand') or n.startswith(sd+'-finger-'))for m in maps]);face_masks[o.name]=(own>.30)&(p>-.08)&(p<.016)
def section(v,f,o,z0):
 M=np.asarray(o.matrix_world.inverted());p=v@M[:3,:3].T+M[:3,3];z=p[:,2]-z0;t=p[f];z=z[f];sel=(z.min(1)<=0)&(z.max(1)>=0);t=t[sel];z=z[sel];out=[]
 for i,j in [(0,1),(1,2),(2,0)]:
  yes=(z[:,i]*z[:,j]<=0)&(abs(z[:,i]-z[:,j])>1e-9);tt=z[yes,i]/(z[yes,i]-z[yes,j]);out.extend((t[yes,i]+tt[:,None]*(t[yes,j]-t[yes,i]))[:,:2])
 out=np.array(out);return out[np.linalg.norm(out,axis=1)<.06]if len(out)else np.empty((0,2))
for fr in sorted(set(list(range(1,145,12))+[49,64,82,96,108,125,144])):
 s.frame_set(fr);bpy.context.view_layer.update();v,f=evaluated(body)
 for o in bang:
  subset=f[np.all(face_masks[o.name][f],axis=1)];p=np.concatenate([section(v,subset,o,z)for z in [-.002,0,.002]])
  if len(p):samples[o.name].append(p)
out={}
for o in bang:
 pts=np.concatenate(samples[o.name]);# optimize oriented ellipse by searching orientations and center from extents
 best=None
 for deg in range(0,180,5):
  th=math.radians(deg);R=np.array([[math.cos(th),-math.sin(th)],[math.sin(th),math.cos(th)]])
  coord=pts@R;center=(coord.max(0)+coord.min(0))/2;half=np.ptp(coord,axis=0)/2
  radial=(coord-center)/half;scale=np.linalg.norm(radial,axis=1).max();inner=(half*scale)+.0012
  area=np.prod(inner)
  if best is None or area<best[0]:best=(area,R,center,inner,deg)
 _,R,center,a,deg=best;c=center@R.T
 # Translate mesh center in local plane: ring stays parented to forearm. Keep tube minor radius 3mm.
 # Reconstruct original centerline torus radius from previous isotropic growth.
 before=receipt['bangles'][o.name];grow=before['radial_growth_mm']/1000;orig=np.array([v.co[:]for v in o.data.vertices]);rad=np.linalg.norm(orig[:,:2],axis=1);theta=orig[:,:2]/rad[:,None];tube_offset=rad-(.027+grow)
 xy=((a+.003+tube_offset[:,None])*theta)@R.T+c
 for k,v in enumerate(o.data.vertices):v.co.x=xy[k,0];v.co.y=xy[k,1]
 o.data.update();out[o.name]={'inner_radii_mm':list(a*1000),'center_offset_mm':list(c*1000),'angle_deg':deg,'previous_circle_radius_mm':before['inner_radius_after_local_mm'],'sample_points':len(pts)}
s.frame_set(82);bpy.context.view_layer.update()
rec={'dq_mask_vertices':len(ids),'max_pose_displacement_mm':float(d.max()*1000),'outside_pose_displacement_mm':outside*1000,'oval_bangles':out}
Path('dq_oval_receipt.json').write_text(json.dumps(rec,indent=2));print('FIT',rec,flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'E002_Ammamma_Wrist_Organic_Volume_Candidate.blend'))
