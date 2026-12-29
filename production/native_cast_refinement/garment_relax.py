"""Native cloth relaxation with existing body/rig, dependent trim transport, and collision audit.
No changes to topology, face/skin/head geometry, or original files."""
import bpy,numpy as np, pathlib,sys,math,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:]; dest=pathlib.Path(args[0]);role=args[1]
source=pathlib.Path(bpy.data.filepath); H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();srcsha=H(source)
objs=[o for o in bpy.context.scene.objects if o.type=='MESH' and not o.hide_render]
def kind(o):
 n=o.name.lower()
 if role=='lakshmi':
  if '031 • pallu' in n:return 'drape'
  if '032 • wrapped pleats' in n:return 'lower'
  if '02 • choli' in n:return None
  if 'mango weave' in n or 'hem weave' in n:return 'trim'
  return None
 if any(x in n for x in ['bangle','hair','wrist','head cloth','headwrap','crown','turban','face','sunforge','body','skin','anklet','jewel','bundle','scroll case','pouch','registration tag','burn line']):return None
 if any(x in n for x in ['sewn edge','woven border','woven edging','waist edging','collar and sleeve trim','decorations','hand-sewn','placket','boundary edge','hem trim','collar trim','sleeve trim','actual-boundary','stripe','leg hem','quilted','shoulder piece','fastening seam','collar seam','soft woven wrap edge','woven seam','vest seam','chest collar cord','gold bead','emblem edging']):return 'trim'
 if 'connected native woven skirt' in n:return None # handled by exact grid refitter
 if any(x in n for x in ['fitted cloth belt','woven continuous sash','waist sash','tied sash tail']):return 'belt'
 if any(x in n for x in ['bifurcating tailored dhoti','physically separated leg fabric','exact-sheet independent bifurcating trousers','continuous axial quad skirt','flared continuous woven tunic','single lower robe circumference','open single outer robe wrap','gathered lower dhoti fabric cuff','lower leg cotton']):return 'lower'
 if any(x in n for x in ['continuous fitted torso','fitted choli/tunic','smoothly tailored collar and sleeves','fitted torso','woven bodice','blouse','fitted vest']):return 'upper'
 if any(x in n for x in ['shoulder-to-waist cotton sash','shoulder attached flowing cloth','single continuous shoulder-to-back drape','continuous shoulder and rear fabric','angavastram drape','broad diagonal blue-black cloak closure','broad lapel','folded collar','folded cloth collar','scarf fold','scarf layer','embroidered court lapel','under collar lapel','inner cloth overlap','inner asymmetric vest opening','dhoti tuck','shoulder tie knot']):return 'drape'
 return None
body=next((o for o in objs if 'connected cc0 body' in o.name.lower() or ('integrated' in o.name.lower() and 'body' in o.name.lower()) or '01 • body and hands' in o.name.lower()),None)
assert body is not None
typ={o.name:kind(o) for o in objs};main=[o for o in objs if typ[o.name] in ('upper','lower','belt','drape')];trim=[o for o in objs if typ[o.name]=='trim']
assert main,role
def pos(o):return np.array([v.co[:] for v in o.data.vertices],dtype=np.float64)
P={o.name:pos(o) for o in objs};S=body.name
f={o.name:[set(x.vertices)for x in o.data.polygons]for o in main+trim}
def tree(o,p):return BVHTree.FromPolygons(p.tolist(),[tuple(x.vertices)for x in o.data.polygons],all_triangles=False,epsilon=0)
def selfpairs(n,T):return {(i,j)for i,j in T.overlap(T)if i<j and not f[n][i]&f[n][j]}
fixed=[o for o in objs if role=='lakshmi' and '02 • choli' in o.name]
T={o.name:tree(o,P[o.name])for o in [body]+main+trim+fixed}; pairs=[(o.name,S)for o in main]+[(a.name,b.name)for a in main for b in main if a.name<b.name]+[(o.name,o.name)for o in main]+[(a.name,b.name)for a in main for b in fixed]
def audit(t):return {(a,b):(selfpairs(a,t[a]) if a==b else set(t[a].overlap(t[b])))for a,b in pairs}
base=audit(T)
def sm(a,b,x):
 u=np.clip((x-a)/(b-a),0,1);return u*u*(3-2*u)
D={};A={};quality={};boundary={}
for o in main:
 n=o.name;q=P[n];edges=np.array([e.vertices[:] for e in o.data.edges],dtype=int);a,b=edges.T
 ii=np.r_[a,b];jj=np.r_[b,a];degree=np.bincount(ii,minlength=len(q));euc=np.linalg.norm(q[a]-q[b],axis=1)
 def avg(x):
  return np.column_stack([np.bincount(ii,weights=x[jj,k],minlength=len(q))for k in range(3)])/np.maximum(degree[:,None],1)
 # Taubin relaxation removes short-interval ripples without collapsing natural broad folds.
 # Smooth along native adjacency, not by copying Krishna's geometry.
 v=q.copy()
 counts={}
 for p0 in o.data.polygons:
  ids=list(p0.vertices)
  for x,y in zip(ids,ids[1:]+ids[:1]):
   k=tuple(sorted((x,y)));counts[k]=counts.get(k,0)+1
 bd={v for edge,nc in counts.items() if nc==1 for v in edge};boundary[n]=bd
 pin=np.ones(len(q));pin[list(bd)]=.30
 its=12 if typ[n]=='upper' else 25
 for k in range(its):
  v+=.49*(avg(v)-v)*pin[:,None]
  v-=.265*(avg(v)-v)*pin[:,None]
 d=v-q
 # For waist fabrics, use actual torso support, remove floating rigid belt geometry.
 if typ[n]=='belt':
  # Two broad curved overlap folds across the real sash width, with slightly
  # asymmetric angle and tension. This is geometry, not a painted waist line.
  zz=q[:,2]; t=(zz-zz.min())/max(.001,zz.max()-zz.min())
  cy=float(np.median(q[:,1])); rad=np.column_stack([q[:,0],q[:,1]-cy,np.zeros(len(q))])
  rad/=np.maximum(np.linalg.norm(rad,axis=1)[:,None],1e-8)
  theta=np.arctan2(rad[:,0],-rad[:,1])
  fold=(np.exp(-((t-.33-.06*np.sin(theta))/.12)**2)+.75*np.exp(-((t-.72+.04*np.sin(theta))/.14)**2))*.0028*np.sin(np.pi*t)
  d+=rad*fold[:,None]
  d[:,2]+=.0035*np.sin(theta+.45)*np.sin(np.pi*t)
 if typ[n]=='belt' or ('flared continuous woven tunic' in n.lower()):
  z=q[:,2];z0,z1=z.min(),z.max(); h=(z-z0)/max(.001,z1-z0)
  for i,rr in enumerate(q):
   if typ[n]!='belt' and h[i]<.72:continue
   x,y,zz=rr;cy=float(np.median(P[S][(P[S][:,2]>zz-.05)&(P[S][:,2]<zz+.05)&(abs(P[S][:,0])<.18),1]))
   if not np.isfinite(cy):continue
   r=math.hypot(x,y-cy)
   if r<.03:continue
   dx,dy=x/r,(y-cy)/r; hits=[]
   for ob in [body]+[a for a in main if typ[a.name]=='upper']:
    hit,_,_,_=T[ob.name].ray_cast(Vector((dx*.25,cy+dy*.25,zz)),Vector((-dx,-dy,0)),.50)
    if hit is not None:
     rho=hit.x*dx+(hit.y-cy)*dy
     if rho>0:hits.append(rho)
   if hits:
    gap=r-max(hits)
    pull=min(.014,max(0,gap-.009)*.58)*(1 if typ[n]=='belt' else sm(.72,.99,h[i]))
    d[i,:2]-=np.array([dx,dy])*pull
 # local displacement cap and no modification of noncloth.
 mag=np.linalg.norm(d,axis=1);cap=.012 if typ[n]=='upper' else .025
 d*=np.minimum(1,cap/np.maximum(mag,1e-9))[:,None]
 D[n]=d;A[n]=[set()for _ in q]
 for x,y in edges:A[n][x].add(y);A[n][y].add(x)
 quality[n]={'kind':typ[n],'vertices':len(q),'initial_laplacian_mm':float(np.mean(np.linalg.norm(avg(q)-q,axis=1))*1000),'median_edge_mm':float(np.median(euc)*1000)}
# transport sewn trim exact spatial support in edited garments (no texture/geometry substitutes)
support={}
for o in trim:
 n=o.name;q=P[n];d=np.zeros_like(q);support[n]=[]
 for i,v in enumerate(q):
  best=None
  for ob in main:
   hit,_,j,dist=T[ob.name].find_nearest(Vector(v),.055)
   if hit is not None and (best is None or dist<best[0]):best=(dist,ob.name,j,hit)
  if best:
   dist,on,j,hit=best;inds=np.array(list(f[on][j]));w=1/(np.linalg.norm(P[on][inds]-np.array(hit),axis=1)+.00015);w/=w.sum();support[n].append((i,on,inds,w,float(dist)))
fac={n:np.ones(len(P[n]))for n in D}
attempts=[]
for it in range(18):
 work={n:P[n]+D[n]*fac[n][:,None]for n in D}; tt={**T,**{o.name:tree(o,work[o.name])for o in main}}
 cur=audit(tt);bad={};extra_count=0
 for (a,b),old in base.items():
  extra=cur[a,b]-old;extra_count+=len(extra)
  for i,j in extra:
   if a in fac:bad.setdefault(a,set()).update(f[a][i])
   if b in fac:bad.setdefault(b,set()).update(f[b][j])
 attempts.append({'iteration':it,'new_forbidden_pairs':extra_count,'raw_core_pairs':sum(map(len,cur.values()))})
 if not bad:break
 for n,s in bad.items():
  near=set().union(*(A[n][i]for i in s))
  fac[n][list(s)]*=.35
  if it>=8:fac[n][list(s)]=0
  if near-s:fac[n][list(near-s)]*=.8
else:
 # Let the unaffected cloth panels proceed; local conservative fallback below.
 work={n:P[n].copy() for n in D};tt=dict(T);cur=base
# Transport trim with local interpolated movement; prevent new contact when initially clean.
for o in trim:
 n=o.name;delta=np.zeros_like(P[n]);maxerr=0
 for i,on,inds,w,dist in support[n]:
  delta[i]=((work[on][inds]-P[on][inds])*w[:,None]).sum(0)
 candidate=P[n]+delta
 def fit(q):
  newt=tree(o,q)
  for b in main:
   if not T[n].overlap(T[b.name]) and newt.overlap(tt[b.name]):return False
  distances=[]
  for i,on,inds,w,dist in support[n]:
   hit,_,_,d=tt[on].find_nearest(Vector(q[i]),.075);distances.append(abs(float(d)-dist) if hit is not None else .075)
  return not distances or (np.percentile(distances,95)<=.002 and max(distances)<=.008)
 if fit(candidate):work[n]=candidate
 else:
  # Revert the supported garment deformation if trim no longer fits; never leave dangling trim.
  for _,on,_,_,_ in support[n]:
   work[on]=P[on].copy()
  work[n]=P[n].copy()
# Final recheck after any support revert: if it creates new cross-pairs, restore offending principal.
for it in range(len(main)+1):
 tt={**T,**{o.name:tree(o,work[o.name]) for o in main}}
 cur=audit(tt);bad={a for (a,b),old in base.items() if cur[a,b]-old and a in work}|{b for (a,b),old in base.items() if cur[a,b]-old and b in work}
 if not bad:break
 for n in bad:work[n]=P[n].copy()
else:raise RuntimeError('unresolved contact')
# Recalculate dependent trim transport after any revert, preserving exact original if unchanged.
for o in trim:
 n=o.name;delta=np.zeros_like(P[n])
 for i,on,inds,w,_ in support[n]:delta[i]=((work[on][inds]-P[on][inds])*w[:,None]).sum(0)
 q=P[n]+delta; nt=tree(o,q)
 if any(not T[n].overlap(T[b.name]) and nt.overlap(tt[b.name]) for b in main):q=P[n].copy()
 work[n]=q
# If broad relaxation had to be reverted, do a localized interior-only
# recovery. Protect all actual attachment regions (including existing layer
# contacts), not arbitrary whole garments, and positively require geometry changes.
if not any(np.max(np.linalg.norm(work[o.name]-P[o.name],axis=1))>.0008 for o in main):
 work={o.name:P[o.name].copy() for o in main+trim}
 protected={n:set() for n in D}
 for on,rows in support.items():
  for _,n,inds,_,_ in rows:protected[n].update(map(int,inds))
 for (a,b),pair in base.items():
  for i,j in pair:
   if a in protected:protected[a].update(f[a][i])
   if b in protected:protected[b].update(f[b][j])
 for n in protected:protected[n].update(boundary[n])
 for o in main:
  n=o.name;mask=np.ones(len(P[n]));front=set(protected[n]);seen=set(front);mask[list(front)]=0
  for i in range(1,7):
   new=set().union(*(A[n][v]for v in front))-seen if front else set()
   if not new:break
   mask[list(new)]=float(sm(0,7,i));seen|=new;front=new
  # Apply one component at a time with an actual contact test and conservative
  # backtracking; never transfer error elsewhere.
  proposed=D[n]*mask[:,None]
  for amp in (1.,.65,.4,.2,.1):
   candidate=P[n]+proposed*amp
   if np.max(np.linalg.norm(candidate-P[n],axis=1))<.0008:continue
   tmp={**T,**{b.name:tree(b,work[b.name])for b in main}}
   tmp[n]=tree(o,candidate); new=audit(tmp)
   if any(new[k]-base[k]for k in base):continue
   if any(not T[t.name].overlap(T[n]) and T[t.name].overlap(tmp[n])for t in trim):continue
   work[n]=candidate;break
 tt={**T,**{o.name:tree(o,work[o.name])for o in main}};cur=audit(tt)
 assert not any(cur[k]-base[k]for k in base)
# Convert render geometry only, preserving all other bytes of source scene data in memory.
changes=[]
for o in main+trim:
 n=o.name;q=work[n];d=q-P[n];mag=np.linalg.norm(d,axis=1)
 if mag.max()<=1e-6:continue
 if o.data.shape_keys:
  for k in o.data.shape_keys.key_blocks:
   a0=np.array([v.co[:] for v in k.data]);k.data.foreach_set('co',(a0+d).astype('f').ravel())
 o.data.vertices.foreach_set('co',q.astype('f').ravel());o.data.update()
 changes.append({'mesh':n,'kind':typ[n],'vertices':len(q),'moved_vertices':int((mag>.0001).sum()),'mean_movement_mm':float(mag.mean()*1000),'max_movement_mm':float(mag.max()*1000)})
assert sum(x['moved_vertices']for x in changes)>0,role+' no actual garment change'
# Repair duplicate eye binding if present, using exact authored original pigment.
eye_fixes=[]
for o in objs:
 if 'source fitted' not in o.name.lower() or 'paint' not in o.name.lower():continue
 if o.data.color_attributes.get('ARKIES_tint'):continue
 a=o.data.color_attributes.get('ARKIESTint');b=o.data.color_attributes.get('ARKIES_sRGB')
 if not (a and b and a.domain==b.domain and len(a.data)==len(b.data)):continue
 if not all(max(abs(x-y)for x,y in zip(v.color,w.color))<1e-7 for v,w in zip(a.data,b.data)):continue
 # Only when the material explicitly references missing spelling.
 if not any(n.type=='VERTEX_COLOR' and n.layer_name=='ARKIES_tint' for m in o.data.materials if m and m.node_tree for n in m.node_tree.nodes):continue
 new=o.data.color_attributes.new(name='ARKIES_tint',type=a.data_type,domain=a.domain);a=o.data.color_attributes['ARKIESTint']
 for x,y in zip(new.data,a.data):x.color=y.color
 eye_fixes.append(o.name)
bpy.context.view_layer.update();dest.parent.mkdir(parents=True,exist_ok=True);bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);assert H(source)==srcsha
r={'role':role,'source_sha256':srcsha,'derived_sha256':H(dest),'source_unchanged':True,'geometry_changed':True,'changes':changes,'core_pairs_before':{a+' | '+b:len(x)for (a,b),x in base.items()},'core_pairs_after':{a+' | '+b:len(x)for (a,b),x in cur.items()},'new_core_intersection_pairs':sum(len(cur[k]-base[k])for k in base),'attempts':attempts,'eye_material_bindings_fixed':eye_fixes,'scope':'neutral candidate; movement and artistic approval not established'}
dest.with_suffix('.json').write_text(json.dumps(r,indent=2));print('PASS',role,len(changes),'objects',sum(x['moved_vertices']for x in changes),'moved; new contact',r['new_core_intersection_pairs'],flush=True)
