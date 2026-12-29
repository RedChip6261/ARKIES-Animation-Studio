"""Actual native hand contact repair: evaluate modest natural joint angles, choose
the smoothest contact-free sequence, preserve foot matrices, reopen all 49."""
import bpy,numpy as np,sys,pathlib,json,math,hashlib,itertools
from mathutils import Matrix
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from contact_helpers import geom,tree,selfpairs
a=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(a[0]);dest=pathlib.Path(a[1]);role=a[2];s=bpy.context.scene
arm=next(o for o in s.objects if o.type=='ARMATURE');body=next(o for o in s.objects if o.type=='MESH'and('connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower())))
cloths={o.get('coherent_role'):o for o in s.objects if o.get('coherent_role') and not o.hide_render};assert 'lower'in cloths
feet=[arm.pose.bones[n]for n in ('l-foot','r-foot')]
sides=['r'] if role=='kalanemi' else ['r','l']
names={h:[h+'-palm']+[h+f'-finger-{i}-2' for i in (3,4,5)] for h in sides};bones={h:[arm.pose.bones[n]for n in ns]for h,ns in names.items()}
original={};ori_feet={}
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();original[f]={h:[b.matrix_basis.copy()for b in bs]for h,bs in bones.items()};ori_feet[f]=[b.matrix.copy()for b in feet]
# Same gait repeats every 24 frames, solve each unique window independently.
windows={'r':list(range(10,21)) if role=='kalanemi' else list(range(11,21))}
if role!='kalanemi':windows['l']=list(range(19,25))+[25,26,27]
candidates=[('X',0,0)]+[(ax,p,g)for ax in 'XYZ' for p in (-25,-20,-15,-10,10,15,20,25)for g in (0,p*.5,p)]
# Only actual evaluated contacts decide feasibility, never mask any skin.
def apply(h,f,c):
 ax,pa,fi=c
 for i,(b,M) in enumerate(zip(bones[h],original[f][h])):b.matrix_basis=M@Matrix.Rotation(math.radians(pa if i==0 else fi),4,ax)
def cost(c,d):
 a=np.zeros(6);b=np.zeros(6);i='XYZ'.index(c[0]);j='XYZ'.index(d[0]);a[i]=c[1];a[i+3]=c[2];b[j]=d[1];b[j+3]=d[2];return np.linalg.norm(a-b)**2
chosen={}
for h,fs in windows.items():
 allstates=[]
 for f0 in fs:
  f=(f0-1)%24+1;s.frame_set(f);bpy.context.view_layer.update()
  obs=[tree(v,F)for o in cloths.values()for v,F,e in [geom(o)]]
  def cnt(c):
   apply(h,f,c);bpy.context.view_layer.update();V,F,E=geom(body);bt=tree(V,F);return sum(len(t.overlap(bt))for t in obs)
  scores=[]
  zero=cnt(candidates[0]);scores.append((zero,candidates[0]))
  if zero:
   for c in candidates[1:]:scores.append((cnt(c),c))
   bestn=min(v for v,c in scores);scores=sorted(scores,key=lambda x:(x[0],abs(x[1][1])+abs(x[1][2])))[:20]
  else:
   # Nearby moderate poses can bridge a contact-free frame without jitter.
   for c in candidates[1:]:
    if abs(c[1])<=15 and c[0]=='X':scores.append((cnt(c),c))
   bestn=0
  allstates.append(scores);apply(h,f,candidates[0]);bpy.context.view_layer.update()
  print('SEARCH',h,f,zero,bestn,len(scores),flush=True)
 # Viterbi over measured candidates, prefer clearance then gentle continuous articulation.
 prev={c:(10000*n+.02*(c[1]**2+c[2]**2)+.5*cost(c,candidates[0]),[c])for n,c in allstates[0]}
 for scores in allstates[1:]:
  nxt={}
  for n,c in scores:
   old,path=min((v+.5*cost(c,d),p)for d,(v,p)in prev.items())
   nxt[c]=(old+10000*n+.02*(c[1]**2+c[2]**2),path+[c])
  prev=nxt
 _,seq=min((v+.5*cost(c,candidates[0]),p)for c,(v,p)in prev.items())
 chosen[h]={str((f-1)%24+1):c for f,c in zip(fs,seq)}
 print('SEQUENCE',h,chosen[h],flush=True)
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update()
 for h,bs in bones.items():
  c=chosen[h].get(str((f-1)%24+1),candidates[0]);apply(h,f,c)
  for b in bs:
   b.keyframe_insert('rotation_quaternion' if b.rotation_mode=='QUATERNION' else 'rotation_euler',frame=f);b.keyframe_insert('location',frame=f);b.keyframe_insert('scale',frame=f)
s.frame_set(1);bpy.context.view_layer.update();src=pathlib.Path(bpy.data.filepath);sha=hashlib.sha256(src.read_bytes()).hexdigest();bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True);assert hashlib.sha256(src.read_bytes()).hexdigest()==sha
bpy.ops.wm.open_mainfile(filepath=str(dest));s=bpy.context.scene;arm=next(o for o in s.objects if o.type=='ARMATURE');body=next(o for o in s.objects if o.type=='MESH'and('connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower())))
cloths={o.get('coherent_role'):o for o in s.objects if o.get('coherent_role') and not o.hide_render};feet=[arm.pose.bones[n]for n in ('l-foot','r-foot')]
rows=[];maxfeet=0
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();maxfeet=max(maxfeet,max(float(np.max(np.abs(np.array(b.matrix)-np.array(M))))for b,M in zip(feet,ori_feet[f])))
 B,BF,_=geom(body);bt=tree(B,BF);data={k:geom(o)for k,o in cloths.items()};ts={k:tree(v,F)for k,(v,F,e)in data.items()};p={}
 for k,(v,F,e)in data.items():
  p[k+'/body']=len(ts[k].overlap(bt));p[k+'/self']=len(selfpairs(ts[k],[set(x)for x in F]))
  if k!='lower':p[k+'/lower']=len(ts[k].overlap(ts['lower']))
 for i,k in enumerate(cloths):
  if k=='lower':continue
  for l in list(cloths)[i+1:]:
   if l!='lower':p[k+'/'+l]=len(ts[k].overlap(ts[l]))
 r={'frame':f,'contacts':p};rows.append(r);print('REOPEN',r,flush=True)
out.write_text(json.dumps({'frames':rows,'chosen':chosen,'max_foot_matrix_delta_all49':maxfeet,'scope':'native hand pose and actual garment reopening, not production approval'},indent=2))
