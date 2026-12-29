"""Audit actual evaluated armature-driven cloth meshes over deliberate stress poses.
No save, no claim of motion approval. Counts exact non-neighbor BVH overlaps."""
import bpy,sys,pathlib,json,math,hashlib
from mathutils import Euler,Matrix,Vector
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(args[0]);role=args[1]
o=[o for o in bpy.context.scene.objects if o.type=='MESH' and not o.hide_render]
body=next((x for x in o if 'connected cc0 body' in x.name.lower() or ('integrated' in x.name.lower() and 'body' in x.name.lower()) or '01 • body and hands' in x.name.lower()),None)
a=next((x for x in bpy.context.scene.objects if x.type=='ARMATURE'),None)
if body is None or a is None:raise RuntimeError('No actual humanoid rig')
def principal(x):
 n=x.name.lower()
 if any(k in n for k in ['hair','head','bangle','wrist','face','brow','eye','lash','trim','edge','decorations','buckle','bundle','bead','emblem','woven border','woven edging','collar seam','mango weave','hem weave','gold chest','shoulder piece']):return False
 return any(k in n for k in ['connected native woven skirt','continuous fitted torso','fitted choli','smoothly tailored collar','bifurcating tailored dhoti','physically separated leg fabric','flared continuous woven tunic','single lower robe circumference','continuous axial quad skirt','independent bifurcating trousers','pallu','wrapped pleats','02 • choli','shoulder attached flowing cloth','open single outer robe wrap','single continuous shoulder-to-back'])
clothes=[x for x in o if principal(x)];assert clothes
def geom(x):
 ev=x.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();v=[ev.matrix_world@p.co for p in m.vertices];f=[tuple(p.vertices)for p in m.polygons];t=BVHTree.FromPolygons(v,f,all_triangles=False,epsilon=0);ev.to_mesh_clear();return t,[set(p)for p in f]
def measure():
 T,F=geom(body);trees={x.name:geom(x)for x in clothes}
 b={};s={};c={}
 for name,(t,f) in trees.items():
  b[name]=len(t.overlap(T));s[name]=sum(i<j and not f[i]&f[j]for i,j in t.overlap(t))
 for i,(n,(t,f))in enumerate(trees.items()):
  for nn,(tt,ff)in list(trees.items())[i+1:]:c[n+' | '+nn]=len(t.overlap(tt))
 return {'body':b,'self':s,'cloth_pair':c}
def bone(n): return a.pose.bones.get(n) or a.pose.bones.get(n.replace('upperarm','upper_arm'))
base={b.name:b.matrix_basis.copy()for b in a.pose.bones}
tests={'neutral':{},'left_stride':{'l-thigh':(14,0,0),'r-thigh':(-10,0,0),'l-shin':(-14,0,0),'r-shin':(-5,0,0),'r-upperarm':(8,0,0)},'right_stride':{'r-thigh':(14,0,0),'l-thigh':(-10,0,0),'r-shin':(-14,0,0),'l-shin':(-5,0,0),'l-upperarm':(8,0,0)},'reach':{'l-upperarm':(28,0,10),'l-forearm':(35,0,0),'r-upperarm':(-7,0,-5),'r-forearm':(10,0,0)},'turn':{'pelvis':(0,12,0),'head':(0,-10,0),'r-upperarm':(12,0,7),'r-forearm':(15,0,0)}}
r={}
for label,pose in tests.items():
 for b in a.pose.bones:b.matrix_basis=base[b.name]
 for n,rot in pose.items():
  b=bone(n);assert b is not None,n
  b.matrix_basis=base[b.name]@Euler(tuple(math.radians(v)for v in rot),'XYZ').to_matrix().to_4x4()
 bpy.context.view_layer.update();r[label]=measure();print(role,label,{k:sum(v.values())for k,v in r[label].items()},flush=True)
out.write_text(json.dumps({'role':role,'source':bpy.data.filepath,'poses':r,'scope':'sampled stress poses, not an animation or proof of all motions'},indent=2))
