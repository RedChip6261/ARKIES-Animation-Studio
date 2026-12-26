import bpy,sys,json,hashlib
from pathlib import Path
s=bpy.context.scene
root=Path.cwd()
data=bpy.data
def group(types):return sorted({o.name for o in s.objects if o.type in types})
def find(words):return sorted(o.name for o in s.objects if any(w in o.name.lower() for w in words))
paths=set(bpy.utils.blend_paths(absolute=True,packed=False))
history={bpy.path.abspath(i.library_weak_reference.filepath) for coll in (data.objects,data.meshes,data.materials,data.armatures,data.actions,data.collections,data.images,data.node_groups,data.curves,data.worlds,data.cameras,data.lights,data.shape_keys,data.textures) for i in coll if getattr(i,'library_weak_reference',None)}
live={bpy.path.abspath(i.filepath) for coll in (data.libraries,data.images,data.sounds,data.movieclips,data.fonts,data.cache_files,data.volumes) for i in coll if i.filepath and i.filepath!='<builtin>' and not getattr(i,'packed_file',None)}
resolved=[];missing=[];ignored=[]
for p in sorted(paths|live):
 if p in history and p not in live:ignored.append(Path(p).name);continue
 q=Path(p).resolve()
 if q.name=='Conversation_D01_D02_Original_PCM.wav':q=root/'source'/q.name
 if not q.is_file() or not q.is_relative_to(root):missing.append(q.name)
 else:resolved.append(str(q.relative_to(root)))
r={'hash':hashlib.sha256(Path(data.filepath).read_bytes()).hexdigest(),'engine':s.render.engine,'blender':bpy.app.version_string,'seed':s.cycles.seed,'animated_seed':s.cycles.use_animated_seed,'links':[i.name for i in data.libraries],'files':resolved,'unresolved':missing,'weak_append_only':ignored,'frame_range':[s.frame_start,s.frame_end],'fps':s.render.fps,'camera':s.camera.name,'rig':group({'ARMATURE'}),'cloth':find(['pallu','saree','dhoti','blouse']),'prop':find(['cup','pitcher','milk','thread','portrait']),'characters':find(['krishna','lakshmi','ammamma']),'set':find(['courtyard','brick','step','wall']),'lights':group({'LIGHT'}),'actions':len(data.actions),'meshes':len(data.meshes)}
Path(sys.argv[-1]).write_text(json.dumps(r,indent=2))
