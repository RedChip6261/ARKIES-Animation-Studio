import bpy,numpy as np,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy import sparse
P=Path(__file__).resolve().parent;src=(P.parent/'conversation_native/garment_constraint_rebuild/solve_garment.py').read_text();CENTER=np.array([0,0,0]);exec(src[src.index('def evaluated('):src.index('frame=int(')])
s=bpy.context.scene;s.frame_set(32);bpy.context.view_layer.update();r=bpy.data.objects['Lakshmi armature'];skin=next(o for o in s.objects if o.name.startswith('Lakshmi master collision reference'));cloth=bpy.data.objects['Seated coherent continuous saree surface'];ctrl=bpy.data.objects['Seated coherent continuous garment control surface']
sv,sf,*_=evaluated(skin);v,f,*_=evaluated(cloth,-1);row=np.empty(len(v),np.float32);cloth.data.attributes['source continuous row'].data.foreach_get('value',row)
ctrl.hide_viewport=False;att=ctrl.data.attributes.get('source continuous column')or ctrl.data.attributes.new(name='source continuous column',type='FLOAT',domain='POINT');att.data.foreach_set('value',np.tile(np.arange(41,dtype=np.float32),241));bpy.context.view_layer.update();_,_,_,_,d=evaluated(ctrl,0,True);co=np.empty(len(v),np.float32);d.attributes['source continuous column'].data.foreach_get('value',co)
F=np.array([-.858,-.514,0.]);F/=np.linalg.norm(F);L=np.cross([0,0,1],F);P0=np.array(r.pose.bones['pelvis'].head);origin=P0.copy()
theta=np.arctan2((v-origin)@L,(v-origin)@F)
for rr in [157,160,164,168,172,176,180,184,188,192]:
 vals=[]
 for cc in [0,10,20,30,40]:
  i=np.argmin((row-rr)**2+(co-cc)**2);vals.append([round(float(row[i]),2),round(float(co[i]),2),round(float(theta[i]*180/np.pi),1),round(float(v[i,2]),3),np.round(v[i],3).tolist()])
 print('STRIP',rr,vals,flush=True)
G={g.index:g.name for g in skin.vertex_groups};fore=np.array([sum(w.weight for w in vv.groups if G[w.group].startswith('r-forearm'))>.2 for vv in skin.data.vertices]);pp=sv[fore];print('FOREARM_BOUNDS',pp.min(0),pp.max(0),'theta',np.percentile(np.arctan2((pp-origin)@L,(pp-origin)@F)*180/np.pi,[0,25,50,75,100]),'z',np.percentile(pp[:,2],[0,25,50,75,100]),flush=True)
