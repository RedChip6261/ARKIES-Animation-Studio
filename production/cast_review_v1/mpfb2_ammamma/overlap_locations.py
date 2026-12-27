import bpy,json,collections,pathlib
from mathutils.bvhtree import BVHTree
D=pathlib.Path(__file__).resolve().parent
o=next(x for x in bpy.data.objects if x.name.startswith('ONE continuous'))
v=[p.co.copy() for p in o.data.vertices];f=[tuple(p.vertices) for p in o.data.polygons];b=BVHTree.FromPolygons(v,f)
names=sum(([n]*k for n,k in [('waist_hem_wrap',115),('tucked_front_pleats',64),('gathered_hip_transition',38),('hip_tuck_to_pallu',12),('cross_chest_pallu',71),('shoulder_roll_front',22),('shoulder_roll_back',22),('hanging_pallu_end',68)]),[])
c=collections.Counter()
for a,z in b.overlap(b):
 if a<z and not set(f[a]).intersection(f[z]):c[' <-> '.join(sorted((names[a//38],names[z//38])))]+=1
report=json.loads((D/'Ammamma_NATIVE_Drape_Report.json').read_text());report['self_overlap_locations']=dict(c);report['visual_QA']={'front':'V2 no pasted gold waist strip; actual old gold pallu and hem edges remain but artificial front pleats, flat face, abrupt tucked geometry and stiff pose.','threequarter':'Visible waist breaks / excessively compressed folds; cut-off face silhouette and short sparse helmet-like grey hair.','side':'Back pallu drapes off shoulder and bulges, skirt follows knee contours mechanically; face silhouette unconvincing.','gate':'RED_REJECTED_NATIVE_STYLE_AND_SELF_OVERLAP','motion':'Not run; cloth animation not verified.'}
(D/'Ammamma_NATIVE_Drape_Report.json').write_text(json.dumps(report,indent=2));print(c)
