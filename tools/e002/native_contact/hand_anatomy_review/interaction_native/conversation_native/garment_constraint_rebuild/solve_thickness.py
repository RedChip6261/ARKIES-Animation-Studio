import bpy,numpy as np,sys,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy import sparse
P=Path(__file__).resolve().parent
s=bpy.context.scene;CENTER=np.array([-.030133853,-.20927236,1.052572012])
src=(P/'solve_garment.py').read_text();exec(src[src.index('def evaluated('):src.index('frame=int(')])
shirt=bpy.data.objects['Coherent collision-constrained blouse'];cloth=bpy.data.objects['Coherent collision-constrained continuous pallu'];proxy=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));hero=next(o for o in s.objects if o.name.endswith('animated geometry'))
skin,sf,*_=evaluated(proxy);sb=bvh(skin,sf);cv,cf,*_=evaluated(cloth);cb=bvh(cv,cf);hv,hf,*_=evaluated(hero);hb=bvh(hv,hf)
v,f,*_=evaluated(shirt,-1);localized=np.array([.00868556,-.16915725,1.07597295]);r=np.linalg.norm(v-localized,axis=1);w=np.clip((.044-r)/.022,0,1);w=w*w*(3-2*w)
m=shirt.modifiers[0];g=shirt.vertex_groups.new(name='Coherent high curvature adaptive blouse thickness')
m.vertex_group=g.name;m.thickness_vertex_group=0.0
rows=[]
for fac in [0.80,0.60,0.45,0.35]:
 for i,q in enumerate(1-(1-fac)*w):g.add([i],float(q),'REPLACE')
 bpy.context.view_layer.update()
 a,af,*_=evaluated(shirt);a_b=bvh(a,af);st={'ratio':fac,'thickness_min_mm':1.8*fac,'skin':len(a_b.overlap(sb)),'hero':len(a_b.overlap(hb)),'self_local':self_local(a,af),'local_layer':count_pairs(cv,cf,a_b)[1],'global_layer':len(a_b.overlap(cb))}
 print(st,flush=True);rows.append(st)
 if not any(st[k]for k in ['skin','hero','self_local','local_layer']):break
(P/'adaptive_thickness_results.json').write_text(json.dumps(rows,indent=2))
if not any(st[k]for k in ['skin','hero','self_local','local_layer']):
 bpy.ops.wm.save_as_mainfile(filepath=str(P/'Coherent_Garment_Solver_F72_AdaptiveThickness.blend'))
 s.render.use_sequencer=False;s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100;s.cycles.samples=8;s.cycles.use_denoising=False;s.render.image_settings.file_format='PNG';s.render.filepath=str(P/'Coherent_Garment_F72_AdaptiveThickness.png');bpy.ops.render.render(write_still=True)
