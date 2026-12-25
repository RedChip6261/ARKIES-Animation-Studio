"""Actual evaluated E002 crossing surfaces and wrist angles; diagnostic only.
Usage: blender staged.blend -b -P master_surgical_cross_audit.py -- output source_start24 frame_offsets..."""
import bpy,sys,json,pathlib,math
from mathutils.bvhtree import BVHTree
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]
out=pathlib.Path(a[0]);out.mkdir(parents=True,exist_ok=True)
start=int(a[1]);offsets=[int(x) for x in a[2:]]
scene=bpy.context.scene
hero=next(o for o in scene.objects if o.name.endswith('animated geometry'))
rig=next(o for o in bpy.data.collections if o.name.startswith('Independent Lakshmi'))
arm=next(o for o in rig.objects if o.type=='ARMATURE')
surfaces=[o for o in scene.objects if o.type=='MESH' and not o.hide_render and any(o.name.startswith(name) for name in ('Lakshmi unique','Lakshmi connected fitted blouse','Lakshmi continuous waist shoulder pallu','Lakshmi waist wrap and gravity pleats'))]
assert len(surfaces)==4,[o.name for o in surfaces]
def worldmesh(o,dg):
    e=o.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles()
    v=[e.matrix_world@p.co for p in m.vertices];f=[tuple(t.vertices) for t in m.loop_triangles]
    e.to_mesh_clear()
    return v,f,BVHTree.FromPolygons(v,f,all_triangles=True,epsilon=0.)
def angle(side):
    fore=arm.pose.bones[f'{side}-forearm'];hand=arm.pose.bones[f'{side}-hand']
    x=(arm.matrix_world@fore.tail)-(arm.matrix_world@fore.head)
    y=(arm.matrix_world@hand.tail)-(arm.matrix_world@hand.head)
    return math.degrees(x.angle(y))
rows=[]
for k in offsets:
    f=k+1;scene.frame_set(f);bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    kv,kf,kb=worldmesh(hero,dg)
    item={'source_frame24':start+k,'time_s':(start+k)/24,'native_blender_frame':f,
          'wrist_deg':{'near':angle('l'),'far':angle('r')},'surfaces':{}}
    for o in surfaces:
        v,faces,b=worldmesh(o,dg);pairs=b.overlap(kb);points=[v[faces[i][0]] for i,j in pairs]
        item['surfaces'][o.name]={'triangle_overlap_pairs':len(pairs),'overlap_bbox_world_m':([min(p[c] for p in points) for c in range(3)],[max(p[c] for p in points) for c in range(3)]) if points else None}
    item['total_pairs']=sum(x['triangle_overlap_pairs'] for x in item['surfaces'].values())
    # Additional A and pouring checks: actual hand-weight subsets, not count proxies.
    body=next(o for o in surfaces if o.name.startswith('Lakshmi unique'))
    bv,bf,bb=worldmesh(body,dg)
    item['hand_to_garment']={}
    if len(bv)==len(body.data.vertices):
        for side in ('l','r'):
            groups={g.index for g in body.vertex_groups if g.name.startswith((side+'-hand',side+'-finger-'))}
            ids={v.index for v in body.data.vertices if any(g.group in groups and g.weight>.45 for g in v.groups)}
            hf=[f for f in bf if any(i in ids for i in f)]
            if not hf:continue
            hb=BVHTree.FromPolygons(bv,hf,all_triangles=True)
            item['hand_to_garment'][side]={o.name:len(hb.overlap(worldmesh(o,dg)[2])) for o in surfaces if o!=body}
    item['body_to_pitcher']={}
    for o in scene.objects:
        if o.type in ('MESH','CURVE') and not o.hide_render and o.name.startswith(('Pitcher handle','Pouring pitcher','Pitcher lip')):
            item['body_to_pitcher'][o.name]=len(bb.overlap(worldmesh(o,dg)[2]))
    item['body_to_cup']={o.name:len(bb.overlap(worldmesh(o,dg)[2])) for o in scene.objects if o.type=='MESH' and not o.hide_render and o.name.startswith('Buttermilk cup')}
    item['elder_environment_pairs']={}
    for o in scene.objects:
        if o.type not in ('MESH','CURVE') or o.hide_render or not o.name.startswith(('Seat platform','Seat front rim','Stool leg','Buttermilk work stool','Traditional buttermilk churn','Old clay stove hearth','Hearth mouth','Cooking vessel','Lid')):continue
        ob=worldmesh(o,dg)[2]
        item['elder_environment_pairs'][o.name]={q.name:len(worldmesh(q,dg)[2].overlap(ob)) for q in surfaces}
    rows.append(item);print(json.dumps(item),flush=True)
(out/'cross_character_and_wrist.json').write_text(json.dumps({'scope':'actual evaluated triangle surface intersection samples against unmodified masked Krishna and actual rig bone flex angles; not global certification','rows':rows},indent=2)+'\n')
# Render actual native sampled frames at three source-clock points, same camera.
for k in (offsets[0],offsets[len(offsets)//2],offsets[-1]):
    scene.frame_set(k+1);scene.render.filepath=str(out/f'native_f{start+k}.png')
    bpy.ops.render.render(write_still=True)
# Actual wider alternate view to reveal feet, skirt, stool and seat together.
if start<1200:
    k=offsets[len(offsets)//2];scene.frame_set(k+1)
    cam=scene.camera;cam.animation_data_clear();cam.data.animation_data_clear()
    cam.location=Vector((.94,-3.15,1.55));target=Vector((-.10,-.26,.88));cam.rotation_mode='QUATERNION';cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y');cam.data.sensor_fit='VERTICAL';cam.data.lens=38
    scene.render.filepath=str(out/f'wide_actual_f{start+k}.png');bpy.ops.render.render(write_still=True)
