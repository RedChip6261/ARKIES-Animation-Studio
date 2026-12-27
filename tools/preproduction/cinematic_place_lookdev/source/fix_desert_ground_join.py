"""Remove actual black coplanar terrain join in desert visual QA by stitching the context dune field to original world grid."""
import bpy,bmesh,json,hashlib,pathlib,sys,math,bisect
B=pathlib.Path(__file__).resolve().parents[1];fam=sys.argv[sys.argv.index('--')+1];assert fam in ('desert','desert_camp','desert_shrine');R=B/'families'/fam;qa=json.loads((R/'QA.json').read_text());s=bpy.context.scene;meshdata=json.loads((R/'ThreeMesh.json').read_text())
o=next(o for o in s.objects if o.name.startswith('WORLD | continuous terrain'));verts=[tuple(o.matrix_world@v.co) for v in o.data.vertices];yrow=min(set(y for x,y,z in verts),key=lambda y:abs(y-7.7));row=sorted((x,z) for x,y,z in verts if abs(y-yrow)<1e-4);assert len(row)>=20
def height(x):
 xs=[q[0] for q in row];j=bisect.bisect_left(xs,x)
 if j==0:return row[0][1]
 if j==len(row):return row[-1][1]
 a,b=row[j-1],row[j];return a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])
# Exact grid original world triangles/quad topology truncated at the shared boundary. No overlap.
bm=bmesh.new();bm.from_mesh(o.data)
faces=[f for f in bm.faces if all((o.matrix_world@v.co).y>=yrow-1e-4 for v in f.verts)]
bmesh.ops.delete(bm,geom=faces,context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
def update_group(prefix,ob):
 g=next(g for g in meshdata['meshes'] if g['group'].startswith(prefix));g['vertices_mm']=[round(q*1000) for v in ob.data.vertices for q in tuple(ob.matrix_world@v.co)];tri=[]
 for p in ob.data.polygons:
  q=tuple(p.vertices)
  for j in range(1,len(q)-1):tri.extend((q[0],q[j],q[j+1]))
 g['indices']=tri
update_group('WORLD | continuous terrain',o)
d=next(o for o in s.objects if o.name.startswith('Desert continuous distant aeolian ridge field'));N,M=160,56;v=[]
# Use exact original row coordinates across x; extend outside it with no visible crossing.
xs=[x for x,z in row];extra=[-32+i*(xs[0]+32)/10 for i in range(10)]+xs+[xs[-1]+(32-xs[-1])*i/10 for i in range(1,11)]
Nx=len(extra)-1
for j in range(M+1):
 y=yrow+(31.7-yrow)*j/M
 for x in extra:
  z=0
  for k in range(4):
   center=11.0+k*4.8+1.45*math.sin(x*.18+k*.8)+.58*math.sin(x*.49+2*k)
   t=y-center;prof=math.exp(-abs(t/(1.75 if t>0 else 3.65))**1.55);crest=(1.15+.28*k)*(.65+.24*math.sin(x*.34+k)+.13*math.sin(x*.73+k*1.3));z+=prof*crest
  a=min(1,max(0,(y-yrow)/1.2));z=z*a+height(x)*(1-a)+.025*math.sin(x*1.8+y*1.25)*a
  v.append((x,y,z))
fs=[(j*(Nx+1)+i,j*(Nx+1)+i+1,(j+1)*(Nx+1)+i+1,(j+1)*(Nx+1)+i) for j in range(M) for i in range(Nx)]
old=d.data;me=bpy.data.meshes.new(d.name+' stitched');me.from_pydata(v,[],fs);me.update();d.data=me;me.materials.append(bpy.data.materials.get('Place PBR | sand'))
for p in me.polygons:p.use_smooth=True
if old.users==0:bpy.data.meshes.remove(old)
update_group('Desert continuous distant aeolian ridge field',d)
(R/'ThreeMesh.json').write_text(json.dumps(meshdata,separators=(',',':')));s.render.filepath=str(R/'Hero.png');s.cycles.samples=8;s.cycles.use_denoising=True;bpy.ops.render.render(write_still=True)
qa['actual_render_sha256']=hashlib.sha256((R/'Hero.png').read_bytes()).hexdigest();qa['vertices']=sum(len(m['vertices_mm'])//3 for m in meshdata['meshes']);qa['prior_correction_script_sha256']=qa.get('correction_script_sha256');qa['correction_script_sha256']=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest();qa['correction']+=' Actual dark ground-overlap seam fixed by trimming original mesh at exact y grid boundary, stitching new dune field along all original row vertex heights, and matching x coordinates. No foreground layout change.'
(R/'QA.json').write_text(json.dumps(qa,indent=2));s.render.filepath='//Hero.png';bpy.ops.wm.save_as_mainfile(filepath=str(R/'Family.blend'),compress=True);print('DESERT_STITCH_FIX',fam,'row',yrow,'vertices',len(row),flush=True)
