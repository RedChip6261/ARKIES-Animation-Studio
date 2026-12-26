"""Essential 5 native key stills only, source/reopen prop geometry QA. No movie or full render."""
import bpy,sys,json,numpy as np
from pathlib import Path
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'motion/pour_contact'));from vessel_pose import mesh,bvh
s=bpy.context.scene;h=next(o for o in s.objects if o.name.endswith('animated geometry'));e=bpy.data.objects['Lakshmi unique elderly female body'];proxy=next(o for o in s.objects if o.name.startswith('Lakshmi master collision'));cloth=bpy.data.objects['Lakshmi continuous woven saree ribbon'];shirt=bpy.data.objects['Lakshmi connected fitted blouse'];cup=bpy.data.objects['Buttermilk cup'];pot=bpy.data.objects['S3 brass milk vessel'];lid=bpy.data.objects['S3 fitted trembling brass lid'];support=bpy.data.objects['S3 plastered support plinth'];stoves=[o for o in s.objects if o.type=='MESH' and o.name.startswith(('S3 plastered support','S3 clay stove','S3 soot recess','S3 brass milk vessel','S3 fitted trembling'))];shrines=[o for o in s.objects if o.type=='MESH' and o.name.startswith(('Scene2 heirloom portrait','Scene2 shrine','Scene2 father portrait','Scene2 teak frame','Exact inherited father portrait painting','Portrait wooden rear stay','Scene2 small clay diya','Scene2 diya oil'))]
rows=[]
for frame in [1,89,220,470,651,925,1000,1190]:
 s.frame_set(frame);bpy.context.view_layer.update();obs=list(dict.fromkeys([h,e,proxy,cloth,shirt,cup]+stoves+shrines));bs={o.name:bvh(*mesh(o))for o in obs}
 def ov(x,y):return len(bs[x.name].overlap(bs[y.name]))
 row={'frame':frame,'camera':s.camera.name,'stove_actor':sum(ov(a,b)for a in stoves for b in [e,h]),'stove_cloth':sum(ov(a,b)for a in stoves for b in [cloth,shirt]),'stove_cup':sum(ov(a,cup)for a in stoves),'shrine_actor':sum(ov(a,b)for a in shrines for b in [h,e]),'shrine_cloth':sum(ov(a,b)for a in shrines for b in [cloth,shirt]),'shrine_cup':sum(ov(a,cup)for a in shrines),'stove_shrine':sum(ov(a,b)for a in stoves for b in shrines)};row['pass']=all(v==0 for k,v in row.items()if k not in ('frame','camera','pass'));rows.append(row);print('S3_LAYOUT_QA',row,flush=True);(P/'scene3_layout_samples.json').write_text(json.dumps(rows,indent=2))
print('S3_LAYOUT_QA_TOTAL',sum(q['pass']for q in rows),len(rows),flush=True)
s.render.resolution_x=180;s.render.resolution_y=320;s.render.resolution_percentage=100;s.render.use_sequencer=False;s.render.image_settings.file_format='PNG';s.cycles.samples=3;s.cycles.use_denoising=False
# Only key stills for composition; exclude failed shots; no full motion render.
for f in [1,89,220,1000]:
 q=next((q for q in rows if q['frame']==f),None)
 if not(q and q['pass']):continue
 s.frame_set(f);s.render.filepath=str(P/f'Layout_S3_F{f:04}.png');bpy.ops.render.render(write_still=True);print('S3_LAYOUT_STILL',f,flush=True)
