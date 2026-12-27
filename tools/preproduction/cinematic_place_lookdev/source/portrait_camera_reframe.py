"""Find a camera angle that reads existing portrait and lamp without moving any prop."""
import bpy, pathlib, numpy as np, math, json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
B=pathlib.Path(__file__).resolve().parents[1];s=bpy.context.scene;s.frame_set(1);bpy.context.view_layer.update()
paint=bpy.data.objects['Exact inherited father portrait painting']
vertices=np.array([tuple(paint.matrix_world@v.co) for v in paint.data.vertices])
cen=vertices.mean(axis=0);_,_,vh=np.linalg.svd(vertices-cen,full_matrices=False);normal=vh[-1]
old=Vector((-.82,-1.50,1.05));center=Vector(cen);n=Vector(normal)
if n.dot(old-center)<0:n=-n
# Horizontal and vertical axes in the actual tilted portrait plane.
up=Vector((0,0,1));u=up.cross(n).normalized();v=n.cross(u).normalized()
pts=[Vector(q) for q in vertices];xs=[(p-center).dot(u) for p in pts];ys=[(p-center).dot(v) for p in pts]
samples=[]
for j in range(7):
 for i in range(5):
  a=min(xs)+(max(xs)-min(xs))*(.12+.76*i/4);b=min(ys)+(max(ys)-min(ys))*(.12+.76*j/6)
  samples.append((center+u*a+v*b+n*.004,j))
# Exact scene evaluated prop geometry, not approximate bounding boxes.
keys=('buttermilk cup','pouring pitcher','traditional buttermilk churn','churn wooden spindle','churn grip crossbar','water storage pot','scene2 small clay diya','churning low stone support','buttermilk work stool')
deps=bpy.context.evaluated_depsgraph_get();obs=[]
for o in s.objects:
 if o.type!='MESH' or o.hide_render or not any(k in o.name.lower() for k in keys):continue
 e=o.evaluated_get(deps);me=e.to_mesh();verts=[e.matrix_world@q.co for q in me.vertices];faces=[tuple(p.vertices) for p in me.polygons];tree=BVHTree.FromPolygons(verts,faces);obs.append((o.name,tree));e.to_mesh_clear()
def visibility(pos):
 good=0;face_good=0;occs={}
 for q,j in samples:
  d=q-pos;dist=d.length;d.normalize();hits=[]
  for name,bvh in obs:
   p,nn,fi,t=bvh.ray_cast(pos,d,max(.001,dist-.004))
   if p is not None:hits.append((t,name))
  if hits:
   name=min(hits)[1];occs[name]=occs.get(name,0)+1
  else:
   good+=1
   if j>=3:face_good+=1
 return good/len(samples),face_good/20,occs
old_vis=visibility(old);horizontal=Vector((n.x,n.y,0)).normalized();right=Vector((-horizontal.y,horizontal.x,0));candidates=[]
for angle in (-35,-28,-20,-12,0,12,20,28,35):
 for elevate in (10,15,20,25,30):
  a=math.radians(angle);dir=horizontal*math.cos(a)+right*math.sin(a)
  pos=center+dir*1.95+Vector((0,0,1.95*math.tan(math.radians(elevate))))
  cov,face,blocked=visibility(pos)
  # Prioritize face and full-panel readability while avoiding overhead distortion.
  score=.65*cov+.35*face-.0012*abs(angle)-.0015*abs(elevate-15)
  candidates.append((score,pos,cov,face,blocked,angle,elevate))
best=max(candidates,key=lambda z:z[0]);_,pos,cov,face,blocked,angle,elevate=best
print('Old visibility',old_vis,'best',cov,face,angle,elevate,list(pos),blocked,flush=True)
# Preserve lamp/portrait shared context; no change in prop location. Lens narrows to subject but shows nearby objects honestly.
cam=s.camera;cam.location=pos;target=center+Vector((0,0,-.01));cam.rotation_euler=(target-pos).to_track_quat('-Z','Y').to_euler();cam.data.lens=74;cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(center-pos).length;cam.data.dof.aperture_fstop=8.0
for marker in s.timeline_markers:marker.camera=None
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=12;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.render.resolution_x=640;s.render.resolution_y=390;s.render.resolution_percentage=100
out=B/'native'/'E002_S2_PortraitCamera_VisibilityCandidate.png';s.render.filepath=str(out);bpy.ops.render.render(write_still=True)
r={'old_camera_visibility':old_vis,'new_panel_visibility':cov,'new_face_region_visibility':face,'occluding_props':blocked,'candidate_angle_deg':angle,'elevation_deg':elevate,'new_pos':list(pos),'target':list(target),'sample_count':len(samples),'note':'Exact evaluated source prop mesh ray checks; no prop movement, no hidden original environment object, still review not visual approval.','image_sha256':hashlib.sha256(out.read_bytes()).hexdigest()}
(B/'qa'/'E002_S2_PortraitCamera_QA.json').write_text(json.dumps(r,indent=2))
s.render.filepath='//review.png';bpy.ops.wm.save_as_mainfile(filepath=str(B/'native'/'E002_S2_PortraitCamera_CANDIDATE.blend'),compress=True)
