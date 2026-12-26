import bpy,sys,os,json,math
import numpy as np
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene
r=bpy.data.objects['Lakshmi armature']; k=bpy.data.objects['Krishna actual source native rig']
a=bpy.data.objects['Lakshmi unique elderly female body']; h=next(o for o in bpy.data.objects if 'animated geometry' in o.name)
def vs(o):
 v=np.zeros(len(o.data.vertices)*3,dtype=np.float32);o.data.vertices.foreach_get('co',v);return v.reshape(-1,3).astype(float)
def ev(o):
 return o.evaluated_get(bpy.context.evaluated_depsgraph_get())
def pos(f):
 s.frame_set(f);bpy.context.view_layer.update()
def vv(x):
 return np.round(np.array(x),4)
