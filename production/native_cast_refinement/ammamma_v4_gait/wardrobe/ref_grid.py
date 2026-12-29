import bpy,numpy as np,sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).parent.parent/'native_tests'))
from contact_helpers import geom
s=bpy.context.scene;s.frame_set(1);bpy.context.view_layer.update();arm=next(o for o in s.objects if o.type=='ARMATURE');p=arm.pose.bones['pelvis'];P=np.array(arm.matrix_world@p.matrix)
o=next(o for o in s.objects if o.name.startswith('032 •'));V,F,E=geom(o);R=V.reshape(420,75,3).transpose(1,0,2);print('z bottom/top', R[:,:,2].mean(1)[[0,-1]],np.min(R[:,:,2]),np.max(R[:,:,2]),'increasing',np.mean(np.diff(R[:,:,2].mean(1))>0));np.savez_compressed(str(pathlib.Path(__file__).parent/'reference.npz'),V=V,P=P)
