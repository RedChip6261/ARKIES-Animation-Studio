"""Native open wrap, retain irregular hem/overlapping seam with actual layer spacing."""
import bpy,numpy as np,sys,pathlib,json,math
from mathutils import Vector
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from contact_helpers import geom,tree,selfpairs,proj,lapfun
a=sys.argv[sys.argv.index('--')+1:];root=pathlib.Path(a[0]);out=pathlib.Path(a[1]);sel=[int(x)for x in a[2].split(',')];s=bpy.context.scene
body=next(o for o in s.objects if o.type=='MESH'and('connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower())))
outer=next(o for o in s.objects if o.type=='MESH'and'open single outer robe wrap'in o.name.lower());cuffs=[o for o in s.objects if o.type=='MESH'and'gathered lower dhoti fabric cuff'in o.name.lower()]
s.frame_set(1);bpy.context.view_layer.update();V,F,E=geom(outer);R=V.reshape(88,190,3);FS=[set(x)for x in F];lap=lapfun(E,len(V));D=R[:,:,:2]-R[:,:,:2].mean(1)[:,None,:];ref_angle=np.unwrap(np.arctan2(D[:,:,1],D[:,:,0]),axis=1);span=np.clip(ref_angle[:,-1]-ref_angle[:,0],5.8,6.9)
for i in range(5):span[1:-1]=.65*span[1:-1]+.175*(span[:-2]+span[2:])
vg={g.index:g.name.lower()for g in body.vertex_groups};mask=np.array([sum(w.weight for w in v.groups if any(k in vg.get(w.group,'')for k in ('pelvis','spine','thigh','shin','foot','toe')))>0.5 for v in body.data.vertices])
rows=[]
for f in sel:
 s.frame_set(f);bpy.context.view_layer.update();B,BF,BE=geom(body);bt=tree(B,BF);G=np.load(root/f'layer_qa_f{f:03}.npz');Q=G['layer_2'].astype(float);C=[G['layer_'+str(i)]for i in range(2)];CF=[geom(o)[1]for o in cuffs];ct=[tree(v,fs)for v,fs in zip(C,CF)]
 support=tree(B,[x for x in BF if all(mask[i]for i in x)])
 def count(W):
  t=tree(W,F);p=[set(t.overlap(bt))]+[set(t.overlap(v))for v in ct]+[selfpairs(t,FS)];return [len(x)for x in p],p
 old,p=count(Q);best=(sum(old),Q.copy(),old,None)
 for zblend in [.3,.7,1.]:
  W=Q.reshape(88,190,3).copy();center=W[:,:,:2].mean(1);dd=W[:,:,:2]-center[:,None,:];r=np.linalg.norm(dd,axis=2);theta=np.arctan2(dd[:,:,1],dd[:,:,0]);a0=np.linspace(0,1,190)[None,:]*span[:,None];ph=np.unwrap(np.angle(np.mean(np.exp(1j*(theta-a0)),axis=1)))
  for _ in range(8):ph[1:-1]=.6*ph[1:-1]+.2*(ph[:-2]+ph[2:])
  A=ph[:,None]+a0;z=W[:,:,2];mean=z.mean(1);z=mean[:,None]+(z-mean[:,None])*(1-zblend)
  for i in range(87):z[i+1]+=np.maximum(0,z[i]+.00025-z[i+1])
  # Actual source radius, smoothly clear the cuff/body hull, retain length.
  required=np.zeros_like(r)
  for i in range(88):
   for j in range(190):
    x,y=math.cos(A[i,j]),math.sin(A[i,j]);c=center[i];hits=[]
    for T in [support]+ct:
     hit,no,k,d=T.ray_cast(Vector((c[0]+.61*x,c[1]+.61*y,z[i,j])),Vector((-x,-y,0)),1.22)
     if hit is not None:hits.append((hit.x-c[0])*x+(hit.y-c[1])*y)
    if hits:required[i,j]=max(0,max(hits)+.007-r[i,j])
  delta=required.copy()
  for _ in range(5):
   v=delta.copy();v[:,1:-1]=.55*delta[:,1:-1]+.225*(delta[:,:-2]+delta[:,2:]);v[1:-1]=.65*v[1:-1]+.175*(v[:-2]+v[2:]);delta=np.maximum(required,v)
  r+=delta
  # At intentional seam overlap, outer edge must always be radially above first layer.
  for i in range(88):
   for j in np.where(a0[i]>2*math.pi)[0]:
    k=np.clip(np.interp(a0[i,j]-2*math.pi,a0[i],np.arange(190)),0,189);v=np.interp(k,np.arange(190),r[i]);r[i,j]=max(r[i,j],v+.009)
  W[:,:,:2]=center[:,None,:]+r[:,:,None]*np.stack((np.cos(A),np.sin(A)),axis=2);W[:,:,2]=z;W=W.reshape(-1,3)
  for it in range(48):
   c,p=count(W);score=sum(c)
   if score<best[0]:best=(score,W.copy(),c,[zblend,it])
   if not score:break
   for T,pp in zip([bt]+ct,p[:-1]):
    if pp:W=proj(W,F,E,T,pp,clear=.005,spread=4)
   if p[-1]:
    m=np.zeros(len(W))
    for j,k in p[-1]:m[list(F[j])+list(F[k])]=1
    for _ in range(3):m=np.maximum(m,.7*lap(np.repeat(m[:,None],3,axis=1))[:,0])
    W+=.16*(lap(W)-W)*m[:,None]
  if not best[0]:break
 score,W,c,params=best
 row={'frame':f,'before':old,'after':c,'max_shift_mm':float(np.linalg.norm(W-Q,axis=1).max()*1000),'params':params};print(row,flush=True);rows.append(row)
 np.savez_compressed(out.parent/f'layer_qa_f{f:03}.npz',layer_0=C[0],layer_1=C[1],layer_2=W.astype('f'))
out.write_text(json.dumps({'frames':rows,'layer_names':[x.name for x in cuffs]+[outer.name],'scope':'actual open robe overlap, body, cuffs, self; visual review required'},indent=2))
