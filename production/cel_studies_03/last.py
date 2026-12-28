from math import sin,cos
import bpy as b,os,math
from mathutils import Vector
s=b.context.scene;c=s.camera;rig=next(o for o in s.objects if o.type=='ARMATURE')
s.frame_set(1);s.render.use_persistent_data=True
bone=rig.pose.bones.get;K=False;L=True;z=1.575;path=os.path.abspath('final/r3/lakshmi')
src=open('correct.py').read()
exec(src[src.index('def cam('):src.index('cam((0,0,z*.5)')]+src[src.index('for i,a in enumerate([0,35'):])
