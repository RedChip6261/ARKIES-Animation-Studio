import bpy,sys,json,numpy as np
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;rig=next(o for o in s.objects if o.type=='ARMATURE');body=next(o for o in s.objects if o.name.startswith('Lakshmi unique'));B=rig.data.bones;co=np.array([v.co[:]for v in (body.data.shape_keys.key_blocks[0].data if body.data.shape_keys else body.data.vertices)]);edges=np.array([e.vertices[:]for e in body.data.edges]);out={}
def section(origin,axis,X,Z,radius,region=None):
 axis=axis/np.linalg.norm(axis);q=co-origin;d=q@axis;mask=(d[edges[:,0]]*d[edges[:,1]]<0.)
 if region is not None:mask &= np.all(np.isin(edges,region),axis=1)
 e=edges[mask];a=d[e[:,0]];b=d[e[:,1]];p=co[e[:,0]]+(co[e[:,1]]-co[e[:,0]])*(-a/(b-a))[:,None];p-=origin;p=p[np.linalg.norm(p,axis=1)<radius];x=p@X;z=p@Z
 if len(p)<4:return {'points':len(p),'width_mm':None,'depth_mm':None}
 return {'points':len(p),'width_mm':float((x.max()-x.min())*1000),'depth_mm':float((z.max()-z.min())*1000),'equivalent_diameter_mm':float(np.sqrt((x.max()-x.min())*(z.max()-z.min()))*1000)}
# Same digit surface IDs in both variants from actual baseline geometric map.
regions=json.load(open('hand_anatomy_review.json'))['regions']
for sd in 'lr':
 w=np.array(B[sd+'-hand'].head_local);m=np.array(B[sd+'-finger-3-1'].head_local);Y=m-w;L=np.linalg.norm(Y);Y/=L;X=np.array(B[sd+'-finger-2-1'].head_local-B[sd+'-finger-5-1'].head_local);X-=Y*X.dot(Y);X/=np.linalg.norm(X);Z=np.cross(X,Y);e=np.array(B[sd+'-forearm'].head_local);F=w-e;FL=np.linalg.norm(F);F/=FL;fx=X-F*X.dot(F);fx/=np.linalg.norm(fx);fz=np.cross(fx,F);st={};st['palm_mid']=section(w+Y*.46*L,Y,X,Z,.075);st['forearm_mid']=section(e+F*.55*FL,F,fx,fz,.07);st['wrist']=section(w-F*.006,F,fx,fz,.055)
 for f in range(1,6):
  for j in range(1,4):
   n=f'{sd}-finger-{f}-{j}';b=B[n];a=np.array(b.head_local);v=np.array(b.tail_local);d=v-a;ll=np.linalg.norm(d);Y0=d/ll;X0=np.array(b.matrix_local.to_3x3().col[0]);Z0=np.array(b.matrix_local.to_3x3().col[2]);st[f'digit{f}_{j}']=section(a+d*.55,Y0,X0,Z0,.025,regions[sd][str(f)] if j>=2 else None)
 out[sd]=st
Path(sys.argv[sys.argv.index('--')+1]).write_text(json.dumps(out,indent=2));print('MEASURED',out['l'],flush=True)
