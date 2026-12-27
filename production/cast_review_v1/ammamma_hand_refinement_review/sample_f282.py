import bpy,numpy as np
from pathlib import Path
s=bpy.context.scene;s.frame_set(282);g=bpy.context.evaluated_depsgraph_get();o=bpy.data.objects['01 • Body and hands'].evaluated_get(g);p=np.empty((len(o.data.vertices),3),'f');o.data.vertices.foreach_get('co',p.ravel());p.tofile('finger282_actual_corrected.bin')
