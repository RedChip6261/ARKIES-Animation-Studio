"""Fit original metal band geometry to natural neutral/curved static arm surfaces.
No action changed; future object interactions need re-authoring after approval."""
import bpy,numpy as np,math,json,sys
from mathutils import Vector
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from static_natural_poses import capture,restore,controlled
s=bpy.context.scene;r=bpy.data.objects['Lakshmi armature'];body=bpy.data.objects['Lakshmi unique elderly female body'];co=np.array([v.co[:]for v in body.data.shape_keys.key_blocks['Basis'].data]);names={g.index:g.name for g in body.vertex_groups};maps=[{names[g.group]:g.weight for g in v.groups}for v in body.data.vertices];bang=[o for o in s.objects if 'aged brass bangle' in o.name];cap=capture(r);masks={}
# Keep the original gold mesh, tube and pair spacing. Shift pair only modestly
# proximal to the actual flexion joint; solve ring ellipse, not oversized circle.
for o in bang:
 o.location.y-=.006;sd=o.name[0];W=np.array(r.data.bones[sd+'-hand'].head_local);E=np.array(r.data.bones[sd+'-forearm'].head_local);F=(W-E)/np.linalg.norm(W-E);p=(co-W)@F;own=np.array([sum(w for n,w in m.items()if n in (sd+'-forearm',sd+'-hand') or n.startswith(sd+'-finger-'))for m in maps]);masks[o.name]=(own>.35)&(p>-.065)&(p<.017)
def mesh():
 ev=body.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();m.calc_loop_triangles();v=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',v);f=np.empty(len(m.loop_triangles)*3,dtype=np.int32);m.loop_triangles.foreach_get('vertices',f);ev.to_mesh_clear();return v.reshape(-1,3),f.reshape(-1,3)
def slice_(v,f,o,z0):
 M=np.asarray(o.matrix_world.inverted());p=v@M[:3,:3].T+M[:3,3];z=p[:,2]-z0;t=p[f];z=z[f];sel=(z.min(1)<=0)&(z.max(1)>=0);t=t[sel];z=z[sel];out=[]
 for i,j in [(0,1),(1,2),(2,0)]:
  yes=(z[:,i]*z[:,j]<=0)&(abs(z[:,i]-z[:,j])>1e-9);u=z[yes,i]/(z[yes,i]-z[yes,j]);out.extend((t[yes,i]+u[:,None]*(t[yes,j]-t[yes,i]))[:,:2])
 out=np.array(out);return out[np.linalg.norm(out,axis=1)<.06]if len(out)else np.empty((0,2))
samples={o.name:[]for o in bang}
for pose in ['neutral','flexed']:
 controlled(r,pose);v,f=mesh()
 for o in bang:
  subset=f[np.all(masks[o.name][f],axis=1)];p=np.concatenate([slice_(v,subset,o,z)for z in [-.002,0,.002]])
  if len(p):samples[o.name].append(p)
res={}
for o in bang:
 pts=np.concatenate(samples[o.name]);best=None
 for deg in range(0,180,5):
  a=math.radians(deg);R=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]]);q=pts@R;center=(q.min(0)+q.max(0))/2;half=np.ptp(q,axis=0)/2;inner=half*np.linalg.norm((q-center)/half,axis=1).max()+.0015
  if best is None or np.prod(inner)<best[0]:best=(np.prod(inner),R,center,inner,deg)
 _,R,c,inner,deg=best
 orig=np.array([v.co[:]for v in o.data.vertices]);rad=np.linalg.norm(orig[:,:2],axis=1);theta=orig[:,:2]/rad[:,None];tube=rad-.027
 xy=((inner+.003+tube[:,None])*theta)@R.T+c@R.T
 for i,v in enumerate(o.data.vertices):v.co.x=xy[i,0];v.co.y=xy[i,1]
 o.data.update();res[o.name]={'inner_radii_mm':list(inner*1000),'center_offset_mm':list(c@R.T*1000),'angle_deg':deg,'retained_tube_radius_mm':3.}
restore(r,cap);s.frame_set(82);bpy.context.view_layer.update()
Path('natural_bangle_receipt.json').write_text(json.dumps(res,indent=2));print('FIT',res,flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'E002_Ammamma_Organic_Arm_Review_Candidate.blend'))
