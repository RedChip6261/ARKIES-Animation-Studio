import bpy as b, math,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parent;s=b.context.scene;O=b.data.objects;a=O['Lakshmi armature'];p=a.pose.bones['l-forearm']
states={}
for f in [13,17]:
 s.frame_set(f);b.context.view_layer.update();old=p.matrix.copy();q=(p.tail-p.head).rotation_difference(Vector((.03,-.16,.10)))
 m=q.to_matrix().to_4x4()@old;m.translation=old.translation;p.matrix=m;b.context.view_layer.update()
 states[f]=p.matrix_basis.copy().decompose()
curves={(c.data_path,c.array_index):c for c in a.animation_data.action.fcurves};base='pose.bones["l-forearm"].'
for prop,n,j in [('location',3,0),('rotation_quaternion',4,1),('scale',3,2)]:
 for i in range(n):
  c=curves[(base+prop,i)]
  for f,st in states.items():
   hits=[k for k in c.keyframe_points if abs(k.co.x-f)<1e-5]
   if hits:hits[0].co.y=st[j][i]
   else:c.keyframe_points.insert(f,st[j][i],options={'FAST'})
  c.update()
s.frame_set(1);b.context.view_layer.update();b.ops.wm.save_as_mainfile(filepath=str(ROOT/'E002_S3_Opening_Stove_V4_Candidate.blend'))
def tree(o):
 d=b.context.evaluated_depsgraph_get();ob=o.evaluated_get(d);me=ob.to_mesh();me.calc_loop_triangles();vs=[ob.matrix_world@v.co for v in me.vertices];g=BVHTree.FromPolygons(vs,[tuple(t.vertices) for t in me.loop_triangles],all_triangles=True);ob.to_mesh_clear();return g,vs
names=['Lakshmi connected fitted blouse','Lakshmi continuous woven saree ribbon','E002 / 008 • animated geometry','Buttermilk cup','S3 brass milk vessel','S3 fitted trembling brass lid','S3 lid turned lifting knob']
data=json.loads((ROOT/'s2_terminal_state.json').read_text())
def md(x,y):
 from mathutils import Matrix
 y=Matrix(y);q=x.to_quaternion().rotation_difference(y.to_quaternion()).angle
 return {'mm':(x.translation-y.translation).length*1000,'deg':math.degrees(min(q,2*math.pi-q))}
report={'source':'E002_S3_Opening_Stove_V4_Candidate.blend','samples':[],'approved':False,'exact_cut':{},'scope':'actual sampled full proxy skin and object meshes; no-touch stove approach only; other gates remain red'}
for n,bones in data['rigs'].items():
 rig=O[n];r={k:md(rig.matrix_world@rig.pose.bones[k].matrix,v['world']) for k,v in bones.items()};report['exact_cut'][n]={'bones':len(r),'max_mm':max(v['mm'] for v in r.values()),'max_deg':max(v['deg'] for v in r.values())}
for n,v in data['cup'].items():report['exact_cut'][n]=md(O[n].matrix_world,v['world'])
for f in [1,5,7,9,10,11,12,13,14,15,16,17,18,19,20,21,23,25,29,33,43,57,73,89,105,153,205,220,273]:
 s.frame_set(f);b.context.view_layer.update();st,_=tree(O['Lakshmi master collision reference • full unmasked skin'])
 counts=[len(st.overlap(tree(O[n])[0])) for n in names];milkvs=tree(O['Buttermilk inside cup'])[1]
 d={'frame':f,'overlaps':dict(zip(names,counts)),'milk_plane_zspan_mm':(max(v.z for v in milkvs)-min(v.z for v in milkvs))*1000};report['samples'].append(d);print(d,flush=True)
 (ROOT/'opening_stove_v4_QA.json').write_text(json.dumps(report,indent=2))
