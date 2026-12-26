import bpy,numpy as np,json,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy import sparse
P=Path(__file__).resolve().parent
src=(P.parent/'conversation_native/garment_constraint_rebuild/solve_garment.py').read_text()
CENTER=np.array([0,0,0])
exec(src[src.index('def evaluated('):src.index('frame=int(')])
s=bpy.context.scene;s.frame_set(32);bpy.context.view_layer.update()
r=bpy.data.objects['Lakshmi armature'];skin=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));body=bpy.data.objects['Lakshmi unique elderly female body'];shirt=bpy.data.objects['Lakshmi connected fitted blouse'];cloth=next(o for o in s.objects if o.name.startswith('Seated dedicated fabric'));frozen=next(o for o in s.objects if o.name.startswith('Seated cotton'))
seat=bpy.data.objects['Seated drape actual timber support'];legs=[o for o in s.objects if o.name.startswith('Seated drape actual stool leg')];floor=bpy.data.objects['Seated drape actual ground']
print('head gap',1000*(r.pose.bones['head'].head-r.pose.bones['neck'].tail).length,'head loc',list(r.pose.bones['head'].location),'pose',list(r.pose.bones['head'].rotation_quaternion),flush=True)
print('scene frame',s.frame_current,'rig bones',len(r.pose.bones),'body',len(body.data.vertices),'skin',len(skin.data.vertices),flush=True)
for o in (body,skin,shirt,cloth,frozen):
 print(o.name,'verts',len(o.data.vertices),'polys',len(o.data.polygons),'hidden',o.hide_viewport,o.hide_render,'mods',[(m.name,m.type,m.show_viewport,m.show_render)for m in o.modifiers],flush=True)
skin.hide_viewport=False;cloth.hide_viewport=False;shirt.hide_viewport=False;bpy.context.view_layer.update()
sv,sf,*_=evaluated(skin);sb=bvh(sv,sf);seat_b=bvh(*evaluated(seat)[:2]);flb=bvh(*evaluated(floor)[:2]);lbs=[bvh(*evaluated(x)[:2])for x in legs]
def selfcount(v,f):
 b=bvh(v,f);q=np.array(b.overlap(b),dtype=np.int32).reshape(-1,2);q=q[q[:,0]<q[:,1]];a=f[q[:,0]];c=f[q[:,1]];return int(np.sum(~np.any(a[:,:,None]==c[:,None,:],axis=(1,2))))
def counts(v,f,b):
 p=bvh(v,f).overlap(b)
 if not p:return {'n':0}
 pts=v[f[np.unique([a for a,b in p])]].reshape(-1,3)
 return {'n':len(p),'bbox_min':pts.min(0).tolist(),'bbox_max':pts.max(0).tolist(),'center':pts.mean(0).tolist()}
bv,bf,*_=evaluated(shirt);bb=bvh(bv,bf)
for o in (shirt,cloth,frozen):
 for i in [-1]+list(range(len(o.modifiers))):
  v,f,*_=evaluated(o,i);result={'ob':o.name,'stage':i,'verts':len(v),'faces':len(f),'skin':counts(v,f,sb),'self':selfcount(v,f),'seat':len(bvh(v,f).overlap(seat_b)),'floor':len(bvh(v,f).overlap(flb)),'legs':sum(len(bvh(v,f).overlap(x))for x in lbs)}
  if o!=shirt:result['blouse']=counts(v,f,bb)
  print('STAGE',result,flush=True)
