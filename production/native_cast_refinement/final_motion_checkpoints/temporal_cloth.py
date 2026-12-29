"""Actual native cloth temporal refinement, preserve body/outer clearances.
Operate on evaluated mesh caches in pelvis-relative coordinates and independently
reopen each corrected pose; no alteration to rig or hidden geometry."""
import bpy,numpy as np,sys,pathlib,json,hashlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from contact_helpers import geom,tree,selfpairs,proj,lapfun
a=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(a[0]);dest=pathlib.Path(a[1]);s=bpy.context.scene
body=next(o for o in s.objects if o.type=='MESH'and('connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower())))
lower=next(o for o in s.objects if o.get('coherent_role')=='lower'and not o.hide_render);outer=[o for o in s.objects if o.get('coherent_role','').startswith('outer') and not o.hide_render];arm=next(o for o in s.objects if o.type=='ARMATURE');pelvis=arm.pose.bones['pelvis']
raw=[];pels=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();p=np.array(arm.matrix_world@pelvis.head);V,F,E=geom(lower);raw.append(V-p);pels.append(p)
raw=np.array(raw);pels=np.array(pels);FS=[set(x)for x in F];lap=lapfun(E,len(raw[0]));R=raw.reshape(49,88,168,3)
# Native wrap is a single angular turn per row. Smooth actual angular phase,
# radius and row centers, not arbitrary unrelated Cartesian points.
cent=R[:,:,:,:2].mean(2);D=R[:,:,:,:2]-cent[:,:,None,:];r=np.linalg.norm(D,axis=3);th=np.arctan2(D[:,:,:,1],D[:,:,:,0])
sign=np.sign(np.median(np.angle(np.exp(1j*(np.roll(th,-1,2)-th)))));k=np.arange(168)*sign*2*np.pi/168
phase=np.unwrap(np.angle(np.mean(np.exp(1j*(th-k[None,None,:])),axis=2)),axis=0)
def filt(x):
 base=x[:24];return .08*np.roll(base,2,0)+.24*np.roll(base,1,0)+.36*base+.24*np.roll(base,-1,0)+.08*np.roll(base,-2,0)
cf=filt(cent);rf=filt(r);pf=filt(phase);zf=filt(R[:,:,:,2])
for _ in range(4):rf[:,1:-1]=.68*rf[:,1:-1]+.16*(rf[:,:-2]+rf[:,2:])
# preserve true fitted waist beneath its existing outer garment.
m=np.clip((86-np.arange(88))/15,0,1);m=m*m*(3-2*m);m=np.repeat(m,168)
rows=[];new=[]
for f in range(1,50):
 i=f-1;j=i%24;s.frame_set(f);bpy.context.view_layer.update()
 P=R[i].copy();A=pf[j,:,None]+k[None,:];P[:,:,:2]=cf[j,:,None,:]+rf[j,:,:,None]*np.stack((np.cos(A),np.sin(A)),2);P[:,:,2]=zf[j]
 V=raw[i]+pels[i];target=P.reshape(-1,3)+pels[i];target=V+(target-V)*m[:,None]
 B,BF,_=geom(body);bt=tree(B,BF);obs=[bt]+[tree(q,ff)for o in outer for q,ff,e in [geom(o)]]
 def count(Q):
  t=tree(Q,F);p=[set(t.overlap(v))for v in obs]+[selfpairs(t,FS)];return [len(x)for x in p],p
 old,_=count(V);best=(0.0,V.copy(),old,0,0) # original known scoped contact pass
 for strength in (1.,.82,.65,.45,.25):
  Q=V+(target-V)*strength
  for it in range(18):
   c,p=count(Q)
   if not sum(c):
    score=float(np.linalg.norm(Q-target,axis=1).mean());best=(score,Q.copy(),c,strength,it);break
   for T,pp in zip(obs,p[:-1]):
    if pp:Q=proj(Q,F,E,T,pp,clear=.002,spread=3)
   if p[-1]:
    mm=np.zeros(len(Q))
    for x,y in p[-1]:mm[list(F[x])+list(F[y])]=1
    for _ in range(3):mm=np.maximum(mm,.6*lap(np.repeat(mm[:,None],3,axis=1))[:,0])
    Q+=.20*(lap(Q)-Q)*mm[:,None]
  if best[3]:break
 Q=best[1];new.append(Q-pels[i]);rec={'frame':f,'before':old,'after':best[2],'strength':best[3],'iterations':best[4],'max_move_mm':float(np.linalg.norm(Q-V,axis=1).max()*1000)}
 rows.append(rec);print(rec,flush=True)
# Assign all absolute native key positions only after computing the independent target sequence.
for f,Q in enumerate(new,1):
 name='Basis'if f==1 else f'Native cloth pose {f:03}';lower.data.shape_keys.key_blocks[name].data.foreach_set('co',(Q+pels[f-1]).astype('f').ravel())
lower.data.update();s.frame_set(1);bpy.context.view_layer.update();src=pathlib.Path(bpy.data.filepath);sha=hashlib.sha256(src.read_bytes()).hexdigest();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);assert hashlib.sha256(src.read_bytes()).hexdigest()==sha
# Independently reopen: no hidden skin and actual native geometry checked.
bpy.ops.wm.open_mainfile(filepath=str(dest));s=bpy.context.scene;body=next(o for o in s.objects if o.type=='MESH'and('connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower())));lower=next(o for o in s.objects if o.get('coherent_role')=='lower'and not o.hide_render);outer=[o for o in s.objects if o.get('coherent_role','').startswith('outer') and not o.hide_render]
after=[];last=None
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();B,BF,_=geom(body);V,F,E=geom(lower);bt=tree(B,BF);t=tree(V,F);c={'lower/body':len(t.overlap(bt)),'lower/self':len(selfpairs(t,[set(x)for x in F]))}
 for i,o in enumerate(outer):
  q,ff,e=geom(o);T=tree(q,ff);c[f'outer_{i}/body']=len(T.overlap(bt));c[f'outer_{i}/lower']=len(T.overlap(t));c[f'outer_{i}/self']=len(selfpairs(T,[set(x)for x in ff]))
 x=V-pels[f-1];r={'frame':f,'contacts':c}
 if last is not None:r['p99_mm']=float(np.percentile(np.linalg.norm(x-last,axis=1),99)*1000)
 last=x;after.append(r);print('REOPEN',r,flush=True)
out.write_text(json.dumps({'frames':rows,'reopened':after,'scope':'actual lower temporal refinement, all reopened body/outer/self checks'},indent=2))
