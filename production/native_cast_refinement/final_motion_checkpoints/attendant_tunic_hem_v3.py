import bpy,numpy as np,sys,pathlib,json,math,hashlib
from mathutils import Vector
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'));from contact_helpers import geom,tree,selfpairs,proj,lapfun
s=bpy.context.scene;body=next(o for o in s.objects if o.type=='MESH'and'integrated cc0 body'in o.name.lower());objs={o.get('coherent_role'):o for o in s.objects if o.get('coherent_role')and not o.hide_render};pants,tunic,hem=[objs[k]for k in ('layer_0','layer_1','hem')];a=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(a[0]);dest=pathlib.Path(a[1])
s.frame_set(1);bpy.context.view_layer.update();V,F,E=geom(tunic);H,HF,HE=geom(hem);P=V.reshape(27,96,3);HP=H.reshape(192,7,3)
# Match each original closed hem loop to actual native sewn tunic row and cyclic offset.
centers=HP.mean(1).reshape(2,96,3);maps=[]
for k,C in enumerate(centers):
 scores=[(np.linalg.norm(C-np.roll(row,q,axis=0),axis=1).mean(),i,q)for i,row in enumerate(P[:6])for q in range(96)]
 _,i,q=min(scores);maps.append((i,q));print('hem map',k,i,q,flush=True)
FS=[set(x)for x in F];HS=[set(x)for x in HF];lap=lapfun(E,len(V))
rows=[];qc=[];hc=[];grp={x.index:x.name.lower()for x in body.vertex_groups};leg=np.array([sum(w.weight for w in v.groups if any(t in grp.get(w.group,'')for t in ('thigh','shin','pelvis','hip','leg','foot')))>0.5 for v in body.data.vertices])
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();V,F,E=geom(tunic);H,HF,HE=geom(hem);B,BF,_=geom(body);PV,PF,_=geom(pants);obs=[tree(B,BF),tree(PV,PF)];P=V.reshape(27,96,3);c=P[:,:,:2].mean(1);D=P[:,:,:2]-c[:,None,:];r=np.linalg.norm(D,axis=2);th=np.arctan2(D[:,:,1],D[:,:,0]);sign=np.sign(np.median(np.angle(np.exp(1j*(np.roll(th,-1,axis=1)-th)))));k=np.arange(96)*sign*2*np.pi/96;ph=np.unwrap(np.angle(np.mean(np.exp(1j*(th-k[None,:])),axis=1)));A=ph[:,None]+k[None,:];U=np.stack((np.cos(A),np.sin(A)),axis=2)
 def check(Q):
  T=tree(Q,F);p=[set(T.overlap(t))for t in obs]+[selfpairs(T,FS)];return [len(x)for x in p],p
 old,_=check(V);S=P.copy();m=np.clip((17-np.arange(27))/6,0,1);m=m*m*(3-2*m);S[:,:,:2]=P[:,:,:2]*(1-m[:,None,None])+(c[:,None,:]+r[:,:,None]*U)*m[:,None,None];S[:,:,2]=P[:,:,2]*(1-.65*m[:,None])+P[:,:,2].mean(1)[:,None]*(.65*m[:,None]);legtree=tree(B,[p for p in BF if any(leg[x]for x in p)])
 # Ensure physical support from actual thigh and inner trousers hull; preserve existing silhouette.
 h=r.copy()
 for i in range(17):
  for j in range(96):
   dx,dy=U[i,j];x,y=c[i];z=S[i,j,2];rho=r[i,j]
   for dz in (-.006,0,.006):
    for t in [legtree,obs[1]]:
     hit,_,_,_=t.ray_cast(Vector((x+.8*dx,y+.8*dy,z+dz)),Vector((-dx,-dy,0)),.8)
     if hit is not None:rho=max(rho,(hit.x-x)*dx+(hit.y-y)*dy+.007)
   h[i,j]=rho
 for _ in range(4):
  sm=.5*h+.25*np.roll(h,1,1)+.25*np.roll(h,-1,1);sm[1:-1]=.6*sm[1:-1]+.2*(sm[:-2]+sm[2:]);h[:17]=np.maximum(h[:17],sm[:17])
 h[:4]+=.0015
 S[:,:,:2]=P[:,:,:2]*(1-m[:,None,None])+(c[:,None,:]+h[:,:,None]*U)*m[:,None,None];Q=S.reshape(-1,3);after,p=check(Q)
 best=(sum(after),Q.copy(),after)
 for _ in range(28):
  if not sum(after):break
  for T,pp in zip(obs,p):
   if pp:Q=proj(Q,F,E,T,pp,clear=.004,spread=3)
  if p[-1]:
   mask=np.zeros(len(Q))
   for x,y in p[-1]:mask[list(F[x])+list(F[y])]=1
   for j in range(3):mask=np.maximum(mask,.65*lap(np.repeat(mask[:,None],3,axis=1))[:,0])
   Q+=.3*(lap(Q)-Q)*mask[:,None]
  after,p=check(Q)
  if sum(after)<best[0]:best=(sum(after),Q.copy(),after)
 _,Q,after=best;S=Q.reshape(27,96,3);W=np.zeros((2,96,7,3));oldH=H.reshape(2,96,7,3)
 for l,(i,q) in enumerate(maps):
  # Exact attached seam curve, preserve gold material and thickness. Offset outside tunic.
  C=np.roll(S[i],q,axis=0);d=C[:,:2]-C[:,:2].mean(0);d/=np.maximum(np.linalg.norm(d,axis=1),1e-9)[:,None]
  C[:,:2]+=d*.0038
  for j in range(96):
   tangent=C[(j+1)%96]-C[(j-1)%96];tangent/=max(np.linalg.norm(tangent),1e-9);x=np.r_[d[j],0.];x-=tangent*np.dot(x,tangent);x/=max(np.linalg.norm(x),1e-9);y=np.cross(tangent,x);rad=min(.0018,.19*min(np.linalg.norm(C[j]-C[(j-1)%96]),np.linalg.norm(C[j]-C[(j+1)%96])));ang=np.arange(7)*2*np.pi/7;W[l,j]=C[j]+rad*(np.cos(ang)[:,None]*x+np.sin(ang)[:,None]*y)
 W=W.reshape(-1,3);HT=tree(W,HF);ha=[len(HT.overlap(t))for t in obs]+[len(selfpairs(HT,HS))]
 for step in range(5):
  if not sum(ha):break
  for t in obs:
   p0=HT.overlap(t)
   if p0:W=proj(W,HF,HE,t,p0,clear=.001,spread=2)
  HT=tree(W,HF);ha=[len(HT.overlap(t))for t in obs]+[len(selfpairs(HT,HS))]
 row={'frame':f,'before':old,'after':after,'hem':ha,'max_move_mm':float(np.linalg.norm(Q-V,axis=1).max()*1000)};rows.append(row);qc.append(Q);hc.append(W);print(row,flush=True)

for f,(Q,W) in enumerate(zip(qc,hc),1):
 name='Basis'if f==1 else f'Native cloth pose {f:03}'
 for o,Z in [(tunic,Q),(hem,W)]:o.data.shape_keys.key_blocks[name].data.foreach_set('co',Z.astype('f').ravel());o.data.update()
s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
bpy.ops.wm.open_mainfile(filepath=str(dest));s=bpy.context.scene;body=next(o for o in s.objects if o.type=='MESH'and'integrated cc0 body'in o.name.lower());objs={o.get('coherent_role'):o for o in s.objects if o.get('coherent_role')and not o.hide_render};qa=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();B,BF,_=geom(body);bt=tree(B,BF);data={k:geom(o)for k,o in objs.items()};ts={k:tree(v,F)for k,(v,F,e)in data.items()};p={}
 for k,(v,F,e)in data.items():p[k+'/body']=len(ts[k].overlap(bt));p[k+'/self']=len(selfpairs(ts[k],[set(x)for x in F]))
 p['pants/tunic']=len(ts['layer_0'].overlap(ts['layer_1']));p['pants/hem']=len(ts['layer_0'].overlap(ts['hem']));qa.append({'frame':f,'contacts':p});print('REOPEN',qa[-1],flush=True)
out.write_text(json.dumps({'map':maps,'repairs':rows,'frames':qa},indent=2))
