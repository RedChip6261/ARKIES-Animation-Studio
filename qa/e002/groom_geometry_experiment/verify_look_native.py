import bpy,sys,pathlib,hashlib,json,struct
D=pathlib.Path(__file__).parent
tag=sys.argv[sys.argv.index('--')+1]
def seqhash(seq):
 h=hashlib.sha256()
 for val in seq:h.update(repr(val).encode('utf8'))
 return h.hexdigest()
def action(a):
 if not a:return None
 return seqhash((f.data_path,f.array_index,[(tuple(k.co),tuple(k.handle_left),tuple(k.handle_right),k.interpolation) for k in f.keyframe_points]) for f in a.fcurves)
def mesh(o):
 out={'base_geometry':seqhash((tuple(v.co),tuple((g.group,g.weight) for g in v.groups)) for v in o.data.vertices),'topology':seqhash(tuple(p.vertices) for p in o.data.polygons)}
 k=o.data.shape_keys
 if k:
  out['shape_keys']=seqhash((q.name,seqhash(tuple(v.co) for v in q.data)) for q in k.key_blocks)
  out['shape_action']=action(k.animation_data.action if k.animation_data else None)
 return out
s=bpy.context.scene;objects={}
for o in s.objects:
 if o.type=='MESH':objects[o.name]=mesh(o)
 if o.type=='ARMATURE':objects[o.name]={'rest_bones':seqhash((b.name,tuple(tuple(row) for row in b.matrix_local)) for b in o.data.bones)}
 if o.animation_data and o.animation_data.action:objects.setdefault(o.name,{})['object_action']=action(o.animation_data.action)
report={'objects':objects,'actions':{a.name:action(a) for a in bpy.data.actions},'camera':s.camera.name,'frame_range':[s.frame_start,s.frame_end]}
(D/('native_identity_'+tag+'.json')).write_text(json.dumps(report,indent=2))
