import bpy,sys,numpy as np,math,json
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'motion/pour_contact'));from vessel_pose import *
from native_krishna import get_components
s=bpy.context.scene;s.frame_set(198);bpy.context.view_layer.update();r=bpy.data.objects['Lakshmi armature'];e=bpy.data.objects['Lakshmi unique elderly female body'];h=next(o for o in s.objects if o.name.endswith('animated geometry'));pr=next(o for o in s.objects if o.name.startswith('Lakshmi master collision'));shirt=bpy.data.objects['Lakshmi connected fitted blouse'];cloth=bpy.data.objects['Lakshmi continuous woven saree ribbon'];v,f=mesh(h)
print('HAIRCOMP',[(i,len(ids),np.round(v[ids].min(0),3).tolist(),np.round(v[ids].max(0),3).tolist())for i,ids in enumerate(get_components(h,'01 krishna / portrait'))],flush=True)
print('ELDER',[(b.name,list(b.head))for b in r.pose.bones if b.name in ('r-upper_arm','r-forearm','r-hand')],flush=True)
