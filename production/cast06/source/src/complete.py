# Executed in the sculpt module namespace after definitions are loaded
def build(src,save=True):
 global role,body,parts,rig,sc,bones,h,loom,add,skin,org,ink,gold,lady,age,W,jaw,op,tilt,pitch,noseval,smile,S,basey,zc,style,E,NT,M,speak,blink,paintset,part,T
 role=src.stem;spec=specs[role]
 assert role not in ['krishna','shiva','lakshmi']
 add=[];bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False)
 sc=bpy.context.scene;sc.frame_set(1);sc.render.fps=24;sc.render.fps_base=1
 rig=next(o for o in sc.objects if o.type=='ARMATURE');bones={canon(b.name):b for b in rig.data.bones}
 parts=[o for o in sc.objects if o.type=='MESH' and not o.hide_render]
 body=next(o for o in parts if re.search('CC0|Body and hands|organic remeshed',o.name))
 h=spec['target_height_cm']*.01;loom=shader()
 ink=col('24131b');gold=col('d9a348')
 seq=[l.split('|') for l in (root/'src/character_notes.txt').read_text().splitlines()]
 part=next(i for i,l in enumerate(seq,1) if l[0]==role)
 paintset=[col(k) for k in seq[part-1][2].split()]
 lady=role in ('ila','vishakha','child','mother','sister','healer','family_a','family_c')
 speak=[(1,0),(14,0),(19,.72),(23,.16),(29,1),(33,.29),(39,0),(51,0),(58,.66),(64,.1),(69,.54),(77,0),(120,0)]
 blink=[(1,0),(26,0),(28,1),(29,1),(32,0),(64,0),(66,1),(69,0),(120,0)]
 if role!='chinni':
  age,W,jaw,op,tilt,pitch,noseval,smile,d,S=map(float,profiles[role][:-1]);style=profiles[role][-1]
  _,basey,zc=point('neck')
  E=.456 if age>=14 else .433 if age>8 else .412
  NT=E-.144 if age>=14 else E-.124;M=NT-.116 if age>=14 else NT-.103
  q=verts(body);basey=np.median(q[(abs(q[:,2]-zc)<.015)&(abs(q[:,0])<.046),1])
  org=np.array([0,basey-.009-(.010 if role=='tata' else 0),zc+d])
  clean();neck();head();expression();beard()
  if 'hair' in globals():hair()
  if 'tailor' in globals():tailor()
 elif 'monkey' in globals():monkey()
 sc.frame_set(1);bpy.context.view_layer.update()
 dg=bpy.context.evaluated_depsgraph_get();lo=999;hi=-999
 for ob in sc.objects:
  if ob.type!='MESH' or ob.hide_render:continue
  o=ob.evaluated_get(dg);ps=verts(o);lo=min(lo,ps[:,2].min());hi=max(hi,ps[:,2].max())
 holder=bpy.data.objects.new('Portrait study • height lock',None);sc.collection.objects.link(holder)
 for o in list(sc.objects):
  if o.parent is None and o.type in ['MESH','ARMATURE','EMPTY'] and o!=holder:o.parent=holder
 holder.scale=(1/(hi-lo),)*3;holder.location.z=-lo*h/(hi-lo)
 holder['role']=role;holder["concept_page"]=part;holder['design_target_cm']=spec['target_height_cm'];holder['approved']=False
 sc.frame_set(1);bpy.context.view_layer.update()
 for screen in bpy.data.screens:
  for area in screen.areas:
   if area.type=='VIEW_3D':
    area.spaces.active.shading.type='SOLID';area.spaces.active.shading.color_type='VERTEX'
    area.spaces.active.overlay.show_overlays=False
    reg=area.spaces.active.region_3d;reg.view_location=(0,0,h*.5);reg.view_distance=h*1.22;reg.view_rotation=(.70710678,.70710678,0,0);reg.view_perspective='ORTHO'
 bpy.ops.object.select_all(action='DESELECT')
 bpy.context.preferences.filepaths.save_version=0
 file=root/'models'/(role+'.blend')
 if save:
  bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True,copy=True)
  bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False)
 info=export_scene(role,[1],root/'cache'/(role+'.arc'))
 info.update(source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),role=role,reference_sha256=spec['reference_sha256'],target_cm=h*100,
             bones=len(bones),new_or_refined=add,full_approval=False)
 if save:info.update(native_sha256=hashlib.sha256(file.read_bytes()).hexdigest())
 (root/'qa'/(role+'.json')).write_text(json.dumps(info,indent=1))
 print('SAVED',role,info['height'],info['vertices'],info['triangles'],len(bones),flush=True)
if __name__=='__main__':
 a=sys.argv[sys.argv.index('--')+1:];src=Path(a[0]).absolute();where=a[1:] or list(profiles)
 for folder in ['cache','models','qa']:(root/folder).mkdir(exist_ok=True)
 for r in where:build(src/(r+'.blend'))
