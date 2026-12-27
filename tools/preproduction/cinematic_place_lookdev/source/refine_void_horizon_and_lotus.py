"""Second visual pass on seven visionary candidates: dense modeled terrain hills and carved lotus petals.
Preserve cloud plane and prior structural corrections; no external images or generated overlays."""
import bpy,json,hashlib,pathlib,sys,math,random
from mathutils import Vector
B=pathlib.Path(__file__).resolve().parents[1];fam=sys.argv[sys.argv.index('--')+1];assert fam in ('tower','ledge','lotus_stairs','summit','lotus_court','domains','city_bridge');R=B/'families'/fam
qa=json.loads((R/'QA.json').read_text());s=bpy.context.scene;meshdata=json.loads((R/'ThreeMesh.json').read_text());meta=json.loads((B.parent/'places_recovery/generated/metadata'/(qa['representative_occurrence']+'_Place.json')).read_text());f={i['id']:i for i in meta['layout']['features']};G={};rng=random.Random(int(hashlib.sha256((fam+'horizon2').encode()).hexdigest()[:8],16))
def pos(a):return a['x']+a['w']/2-6,4-a['y']-a['h']/2
def remove(prefix):
 for o in list(s.objects):
  if o.name.startswith(prefix):bpy.data.objects.remove(o,do_unlink=True)
 meshdata['meshes']=[g for g in meshdata['meshes'] if not g['group'].startswith(prefix)]
def add(k,m,v,fs):
 key=k+' | '+m;a,b=G.setdefault(key,[[],[]]);off=len(a);a.extend(v);b.extend(tuple(x+off for x in p) for p in fs)
def getmat(m):
 q=bpy.data.materials.get('Place PBR | '+m)
 if not q:
  q=bpy.data.materials.new('Place PBR | '+m);q.diffuse_color={'mist_far':(.39,.47,.57,1),'mist_mid':(.25,.33,.43,1),'mist_near':(.15,.23,.31,1),'petal':(.54,.50,.44,1),'petal_edge':(.66,.52,.26,1)}.get(m,(.3,.27,.22,1));q.use_nodes=True;bs=q.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=q.diffuse_color;bs.inputs['Roughness'].default_value=.92
 return q
remove('Visionary layered horizon')
# Dense heightfield ridge slopes in depth rather than cardboard vertical faces. Layer terrain
# has varying ridge crest widths, asymmetrical foothills, shallow erosion ribs and atmospheric colors.
for layer,(cy,amp,width,material) in enumerate(((28,5.2,5.0,'mist_far'),(21,4.5,4.4,'mist_mid'),(14.5,3.0,4.2,'mist_near'))):
 Nx,Ny=120,24;peaks=[]
 for j in range(11):
  xx=-30+j*6+rng.uniform(-1.8,1.8);h=rng.uniform(.35,1.0)*amp;wid=rng.uniform(1.25,3.7);peaks.append((xx,h,wid))
 v=[]
 for j in range(Ny+1):
  yy=cy-width+2*width*j/Ny;t=(yy-cy)/width
  for i in range(Nx+1):
   x=-33+66*i/Nx
   crest=sum(h*math.exp(-((x-px)/pw)**2) for px,h,pw in peaks)
   if layer==2 and abs(x)<5.5:crest*=.37+.09*abs(x)
   offset=.21*math.sin(x*.39+layer)+.08*math.sin(x*1.3)
   slope=max(0,1-abs(t+offset)**1.55)
   erosion=(.12*math.sin(x*2.7+yy*1.4)+.08*math.sin(x*5.9-yy*2.3)+.06*math.sin(x*.61+yy*3.2))*max(0,slope)
   z=-1.25+(crest+.45)*slope+erosion
   v.append((x,yy,z))
 fs=[(j*(Nx+1)+i,j*(Nx+1)+i+1,(j+1)*(Nx+1)+i+1,(j+1)*(Nx+1)+i) for j in range(Ny) for i in range(Nx)]
 add('Visionary modeled terrain ridge '+str(layer),material,v,fs)
 # physically shaded atmospheric colors, subtle graduated texture at distance.
 mat=getmat(material);mat.use_nodes=True;N=mat.node_tree.nodes;L=mat.node_tree.links;N.clear();out=N.new('ShaderNodeOutputMaterial');b=N.new('ShaderNodeBsdfPrincipled');L.new(b.outputs['BSDF'],out.inputs['Surface']);b.inputs['Roughness'].default_value=.97
 geo=N.new('ShaderNodeNewGeometry');noise=N.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=.36;noise.inputs['Detail'].default_value=2;L.new(geo.outputs['Position'],noise.inputs['Vector'])
 ramp=N.new('ShaderNodeValToRGB');c=mat.diffuse_color[:3];ramp.color_ramp.elements[0].color=tuple(k*.83 for k in c)+(1,);ramp.color_ramp.elements[1].color=tuple(min(1,k*1.14) for k in c)+(1,);L.new(noise.outputs['Fac'],ramp.inputs['Fac']);L.new(ramp.outputs['Color'],b.inputs['Base Color']);L.new(ramp.outputs['Color'],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=.10
if fam=='lotus_court':
 # More clearly sculpted radial leaf/petal forms, not plain oval disks. True curved outline
 # derived from teardrop shape with pointed tip, continuous narrow edge and carved midrib.
 for fid in ('P02','P03','P04','P05','P06'):
  remove(fid+' Sculpted attached lotus');remove(fid+' Lotus petal incised rib');a=f[fid];xx,yy=pos(a);central=fid=='P02';t=math.atan2(yy,xx) if not central else math.pi/2;N=72;outline=[]
  # local u is length from base to outer tip. Width function peaks near base and narrows at tip.
  # coordinate spans exactly .9 of original radius, so all petals remain inside approved draft footprints.
  for i in range(N):
   th=i*math.tau/N;u=math.cos(th)*a['w']*.46;cross=math.sin(th)*a['h']*.42*(.72-.28*math.cos(th))
   px=xx+u*math.cos(t)-cross*math.sin(t);py=yy+u*math.sin(t)+cross*math.cos(t)
   zz=.25+.055+.07*max(0,math.cos(th))**4+(a['height']*.14 if central else .02)
   outline.append((px,py,zz))
  # radial rings from center toward outline give curved petal crown and avoid flat fan.
  rings=5;v=[(xx,yy,.25+a['height']*.80)]
  for j in range(1,rings+1):
   q=j/rings
   for x,y,z in outline:
    zz=(.25+a['height']*.80)*(1-q*q)+z*q*q
    v.append((xx+(x-xx)*q,yy+(y-yy)*q,zz))
  v.extend((x,y,.25) for x,y,z in outline)
  fs=[(0,1+i,1+(i+1)%N) for i in range(N)]
  for j in range(rings-1):
   p=1+j*N;q=p+N;fs.extend((p+i,p+(i+1)%N,q+(i+1)%N,q+i) for i in range(N))
  p=1+(rings-1)*N;q=p+N;fs.extend((p+i,p+(i+1)%N,q+(i+1)%N,q+i) for i in range(N));fs.append(tuple(range(q,q+N)))
  add(fid+' Sculpted continuous lotus petal crown','petal',v,fs)
  # Narrow continuous brass-colored edge follows outer shape. True mesh strip, not pasted image.
  edge=[]
  for x,y,z in outline:edge.extend([(x,y,z+.003),(xx+(x-xx)*.96,yy+(y-yy)*.96,z+.011)])
  add(fid+' Lotus continuous inlaid edge','petal_edge',edge,[(2*i,2*((i+1)%N),2*((i+1)%N)+1,2*i+1) for i in range(N)])
  # Long carved center vein, follows crown height and actual surface direction.
  V=[]
  for j in range(31):
   u=-.86+1.72*j/30;qx=xx+u*a['w']*.46*math.cos(t);qy=yy+u*a['w']*.46*math.sin(t);z=.25+a['height']*.80-(a['height']*.80-.075)*u*u+.013
   V.extend([(qx-.013*math.sin(t),qy+.013*math.cos(t),z),(qx+.013*math.sin(t),qy-.013*math.cos(t),z)])
  add(fid+' Lotus carved central inlay','petal_edge',V,[(2*j,2*j+2,2*j+3,2*j+1) for j in range(30)])
 mat=getmat('petal');mat.diffuse_color=(.60,.54,.43,1);bs=mat.node_tree.nodes.get('Principled BSDF')
 if bs:bs.inputs['Base Color'].default_value=mat.diffuse_color;bs.inputs['Roughness'].default_value=.79
for k,(v,fs) in G.items():
 mat=getmat(k.split(' | ')[-1]);me=bpy.data.meshes.new(k);me.from_pydata(v,[],fs);me.update();o=bpy.data.objects.new(k,me);bpy.context.collection.objects.link(o);me.materials.append(mat)
 for p in me.polygons:p.use_smooth=True
 if 'ridge' in k:
  mod=o.modifiers.new('Terrain ridge thickness','SOLIDIFY');mod.thickness=.12
 elif 'crown' in k:
  mod=o.modifiers.new('Hand carved finishing','BEVEL');mod.width=.012;mod.segments=3
 tri=[]
 for p in fs:
  for j in range(1,len(p)-1):tri.extend((p[0],p[j],p[j+1]))
 meshdata['meshes'].append({'group':k,'material':k.split(' | ')[-1],'color':[round(x,4) for x in mat.diffuse_color[:3]],'vertices_mm':[round(q*1000) for xyz in v for q in xyz],'indices':tri})
(R/'ThreeMesh.json').write_text(json.dumps(meshdata,separators=(',',':')));s.render.filepath=str(R/'Hero.png');s.cycles.samples=8;s.cycles.use_denoising=True;bpy.ops.render.render(write_still=True)
qa['actual_render_sha256']=hashlib.sha256((R/'Hero.png').read_bytes()).hexdigest();qa['vertices']=sum(len(m['vertices_mm'])//3 for m in meshdata['meshes']);qa['prior_correction_script_sha256']=qa.get('correction_script_sha256');qa['correction_script_sha256']=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest();qa['correction']+=' Initial jagged low-detail stand-in ridge silhouettes replaced by dense smooth modeled terrain slopes with distinct foothills/erosion and atmospheric colors. Lotus court true curved low stone petals and continuous carved inlay edges; draft visionary architecture.'
(R/'QA.json').write_text(json.dumps(qa,indent=2));s.render.filepath='//Hero.png';bpy.ops.wm.save_as_mainfile(filepath=str(R/'Family.blend'),compress=True);print('VISIONARY_ART_FIX',fam,flush=True)
