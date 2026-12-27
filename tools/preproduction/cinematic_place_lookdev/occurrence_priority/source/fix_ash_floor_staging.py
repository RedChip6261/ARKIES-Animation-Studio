"""Actual ash-powder circle staging correction: no plastic raised rings or mat overlap."""
import bpy,json,pathlib,hashlib,math,random
B=pathlib.Path(__file__).resolve().parents[2]/'occurrence_priority';R=B/'renders/E012_S1';q=json.loads((R/'QA.json').read_text());s=bpy.context.scene;mesh=json.loads((R/'ThreeMesh.json').read_text());rng=random.Random(1201)
prefix='DRESSING | E012_S1 | chalk'
for o in list(s.objects):
 if o.name.startswith(prefix):bpy.data.objects.remove(o,do_unlink=True)
mesh['meshes']=[g for g in mesh['meshes'] if not g['group'].startswith(prefix)]
mat=bpy.data.materials.new('Place PBR | powder_ash');mat.diffuse_color=(.49,.47,.42,1);mat.use_nodes=True;bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=mat.diffuse_color;bs.inputs['Roughness'].default_value=1.;bs.inputs['Specular IOR Level'].default_value=.10
v=[];fs=[];cx=-.25;cy=-1.82
for Rr in (.18,.33,.48):
 N=128;start=len(v)
 for i in range(N):
  a=math.tau*i/N;r=Rr+.004*math.sin(a*13)+rng.uniform(-.003,.003);w=.010+rng.uniform(-.003,.004)
  v.extend([(cx+(r-w)*math.cos(a),cy+(r-w)*math.sin(a),.224),(cx+(r+w)*math.cos(a),cy+(r+w)*math.sin(a),.224)])
 fs.extend((start+2*i,start+2*((i+1)%N),start+2*((i+1)%N)+1,start+2*i+1) for i in range(N))
 # physical sparse ash flecks at edges of matte powder line.
 for i in range(120):
  a=rng.uniform(0,math.tau);r=Rr+rng.uniform(-.024,.024);x=cx+r*math.cos(a);y=cy+r*math.sin(a);rr=rng.uniform(.001,.0035);start=len(v)
  v.extend([(x+rr*math.cos(j*math.tau/5),y+rr*math.sin(j*math.tau/5),.2245) for j in range(5)])
  fs.append(tuple(start+j for j in range(5)))
k='DRESSING | E012_S1 | powder_ash';me=bpy.data.meshes.new(k);me.from_pydata(v,[],fs);me.update();o=bpy.data.objects.new(k,me);bpy.context.collection.objects.link(o);me.materials.append(mat)
tri=[]
for p in fs:
 for j in range(1,len(p)-1):tri.extend((p[0],p[j],p[j+1]))
mesh['meshes'].append({'group':k,'material':'powder_ash','color':[round(x,4) for x in mat.diffuse_color[:3]],'vertices_mm':[round(x*1000) for xyz in v for x in xyz],'indices':tri})
c=s.camera;c.location=(0,-1.20,2.61);c.rotation_euler=(0,0,0);c.data.ortho_scale=4.10
q['scene_specific_director_proposal']['camera']={'location':list(c.location),'direction':'down -Z','ortho_scale':4.1}
(R/'ThreeMesh.json').write_text(json.dumps(mesh,separators=(',',':')));s.render.filepath=str(R/'Hero.png');bpy.ops.render.render(write_still=True)
q['prior_actual_render_sha256']=q['actual_render_sha256'];q['actual_render_sha256']=hashlib.sha256((R/'Hero.png').read_bytes()).hexdigest();q['vertices']=sum(len(m['vertices_mm'])//3 for m in mesh['meshes']);q['ash_correction_sha256']=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest();q['visual_correction']+=' Actual overhead inspection found perfectly white ring lines looked plastic and partly intersected mat footprint. Replaced with matte irregular ash powder mesh and small flecks, placed clear of mat and widened camera. Exact temple floor/actor route untouched.';(R/'QA.json').write_text(json.dumps(q,ensure_ascii=False,indent=2));s.render.filepath='//Hero.png';bpy.ops.wm.save_as_mainfile(filepath=str(R/'Occurrence.blend'),compress=True);print('ASH_FLOOR_SOURCE_FIX',flush=True)
