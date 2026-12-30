import bpy,numpy as np,sys,pathlib,json,hashlib,math
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
dest=pathlib.Path(sys.argv[-1]);s=bpy.context.scene;arm=next(o for o in s.objects if o.type=='ARMATURE');body=next(o for o in s.objects if 'continuous organic' in o.name)
def coords(o):
 M=np.array(o.matrix_world);q=np.array([v.co[:]for v in o.data.vertices]);return q@M[:3,:3].T+M[:3,3]
def setcoords(o,Q):
 I=np.array(o.matrix_world.inverted());o.data.vertices.foreach_set('co',(Q@I[:3,:3].T+I[:3,3]).astype('f').ravel());o.data.update()
P=coords(body);F=[list(p.vertices)for p in body.data.polygons];bt=BVHTree.FromPolygons([Vector(v)for v in P],F,all_triangles=False)
def front_y(p):
 hit,no,i,d=bt.ray_cast(Vector((p[0],-.22,p[2])),Vector((0,1,0)),.4)
 return float(hit.y) if hit is not None else None
nose=next(o for o in s.objects if 'nose and smile' in o.name);V=coords(nose);W=V.copy()
# Seat the actual nose and lower lip meshes onto the new macaque muzzle with bounded thickness, no separate floating tip.
# Shape source surfaces together, preserving local relief measured in each source component: frontmost surface at most 1.8mm from native muzzle.
for lo,hi in ((0,342),(342,646),(646,950),(950,1398),(1398,1846)):
 q=V[lo:hi];depth=np.ptp(q[:,1]);center=np.median(q[:,1])
 for j,p in enumerate(q):
  y=front_y(p)
  if y is not None:
   off=np.clip((center-p[1])*.32+(.0010 if lo<950 else .00055),-.00035,.0020 if lo<950 else .00105)
   W[lo+j,1]=y-off
setcoords(nose,W)
# Old tiny pelt nubs rejected visually. Three longer fur blades plus side parting, root broad, lie on actual native crown surface.
for o in s.objects:
 if o.type=='MESH' and 'sculpted juvenile macaque pelt' in o.name:o.hide_render=True;o.hide_viewport=True
# Restore original cheek pelt and seat it on new skull with small common transform; not a human bangs layer.
cheek=next(o for o in s.objects if 'cheek fur tufts' in o.name);cheek.hide_render=False;cheek.hide_viewport=False
# Main three crest blades + two short supports: natural broad silhouette following the spirit-cub sheet.
spec=[(-.022,-.021,.406,.024,.0105),(-.002,-.024,.421,.027,.0120),(.020,-.019,.407,.023,.0100),(-.038,-.001,.395,.015,.008),(.039,-.001,.396,.015,.008)]
verts=[];faces=[];cols=[]
for idx,(x,y,z,L,width) in enumerate(spec):
 guide=np.array([x,y,z]);p,no,fi,dd=bt.find_nearest(Vector(guide));p=np.array(p);n=np.array(no);n/=np.linalg.norm(n)
 t=np.array([-.12 if idx==0 else .16 if idx==2 else 0.,.92,.12]);t-=n*np.dot(t,n);t/=np.linalg.norm(t);b=np.cross(n,t);b/=np.linalg.norm(b)
 off=len(verts);J=14;K=12
 for j,u in enumerate(np.linspace(0,1,J)):
  # Root region clings to crown, larger broad stylized fur blade grows backward and lifts at trailing tip.
  cand=p+t*L*u
  hit,no2,fi,d=bt.find_nearest(Vector(cand));c=np.array(hit);nn=np.array(no2);nn/=np.linalg.norm(nn)
  lift=.0015+(.008 if idx<3 else .0045)*(u**1.35)
  c+=nn*lift;rr=max(.00013,width*((1-u)**.86));hh=max(.00013,(.00045+.0046*np.sin(np.pi*u)**1.2)*(1-u)**.5)
  # actual root embedded, tip pointed, softly curved width section, no separate bead.
  if j==0:c-=nn*.0016
  for a in np.arange(K)*2*np.pi/K:
   q=c+rr*np.cos(a)*b+hh*np.sin(a)*nn;verts.append(q.tolist())
   f=(.05+.22*u+.07*max(0,np.sin(a)));col=np.array([.53,.128,.024])*(1-f)+np.array([.74,.239,.055])*f;cols.append([*col,1])
 for j in range(J-1):
  for k in range(K):faces.append([off+j*K+k,off+j*K+(k+1)%K,off+(j+1)*K+(k+1)%K,off+(j+1)*K+k])
 faces+=[list(range(off+K-1,off-1,-1)),list(range(off+(J-1)*K,off+J*K))]
m=bpy.data.meshes.new('Native broad fur crest');m.from_pydata(verts,[],faces);m.update();o=bpy.data.objects.new('Chinni • five broad swept ember fur crest blades',m);s.collection.objects.link(o);m.materials.append(body.data.materials[0]);attr=m.color_attributes.new(name='ARKIES_sRGB',type='FLOAT_COLOR',domain='POINT');attr.data.foreach_set('color',np.asarray(cols,np.float32).ravel());vg=o.vertex_groups.new(name='head');vg.add(list(range(len(verts))),1.,'REPLACE');mod=o.modifiers.new('Native head attachment','ARMATURE');mod.object=arm
for p in m.polygons:p.use_smooth=True
# Add subtle directional native fur pigmentation, retain source cream muzzle/chest and body colors. No image filter or texture dependency.
attr=body.data.color_attributes[0]
for i,v in enumerate(P):
 col=np.array(attr.data[i].color[:]);x,y,z=v
 # taper variation near face and hands; coat hues retain source identity.
 fur=max(0,min(1,(col[0]-col[1])/.28))*max(0,min(1,(col[0]-.18)/.4))
 f=.045*math.sin(170*x+29*z+15*y)*math.sin(39*z+13*y)+.023*math.sin(420*x+36*y+60*z)
 if z>.26 and y<-.06:fur*=.18
 col[:3]=np.clip(col[:3]*(1+fur*f),0,1);attr.data[i].color=col
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
dest.with_suffix('.json').write_text(json.dumps({'native_sha':hashlib.sha256(dest.read_bytes()).hexdigest(),'nose_max_move_mm':float(np.linalg.norm(W-V,axis=1).max()*1000),'crest_vertices':len(verts),'original_shapes_retained_hidden':True},indent=2))
