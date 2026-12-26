import bpy,numpy as np,json,sys,time,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy import sparse
from scipy.spatial import cKDTree
P=Path(__file__).resolve().parent
src=(P/'solve_garment.py').read_text();exec(src[:src.index('frame=int(')])
anchors=[15,72,128,129,146,191,192,198,216]
control=next(o for o in s.objects if o.name.startswith(shirt.name)and 'local authored collision correction vectors' in o.name)
keys=control.data.shape_keys.key_blocks
last=shirt.modifiers.find('Coherent anchored local collision displacement before thickness')
def geom_audit():
 bv,bf,*_=evaluated(shirt);pv,pf,*_=evaluated(cloth);skin,sf,*_=evaluated(proxy);hv,hf,*_=evaluated(hero)
 skin_b=bvh(skin,sf);hero_b=bvh(hv,hf);b_b=bvh(bv,bf);p_b=bvh(pv,pf)
 return {'shirt_skin':len(b_b.overlap(skin_b)),'pallu_skin':len(p_b.overlap(skin_b)),'shirt_hero':len(b_b.overlap(hero_b)),'pallu_hero':len(p_b.overlap(hero_b)),'shirt_self_local':self_local(bv,bf),'pallu_self_local':self_local(pv,pf),'layer_local':count_pairs(pv,pf,b_b)[1],'layer_global':len(p_b.overlap(b_b))}
def score(a):return (a['shirt_skin']+a['pallu_skin']+a['shirt_hero']+a['pallu_hero'],a['shirt_self_local']+a['pallu_self_local']+a['layer_local'])
def patch_for_pairs(v,f,ed,sb,pairs,margin,radius):
 ix=np.unique(f[np.unique([a for a,b in pairs])].ravel())
 pts=v[ix];d,_=cKDTree(pts).query(v);w=np.clip((radius-d)/(radius*.65),0,1);w=w*w*(3-2*w)
 roi=np.flatnonzero(w>1e-6);A=adjacency(len(v),ed);x=v.copy()
 for k in range(35):
  sd,p,n=signs(x[roi],sb);corr=np.zeros_like(x);corr[roi]=np.maximum(0,margin-sd)[:,None]*n
  for j in range(4):corr+=.4*w[:,None]*(A@corr-corr);corr[w==0]=0
  x+=.85*w[:,None]*corr
  u=x-v;u+=.5*w[:,None]*(A@u-u);x=v+u
  x[w==0]=v[w==0]
 return x-v,pts
logs=[]
for frame in anchors:
 s.frame_set(frame);bpy.context.view_layer.update();base=geom_audit()
 if not base['shirt_skin']:continue
 v,f,n,ed,_=evaluated(shirt,last);skin,sf,*_=evaluated(proxy);sb=bvh(skin,sf);pairs=bvh(v,f).overlap(sb);print('ANCHOR FAIL',frame,base,'pre pairs',len(pairs),flush=True)
 if not pairs:continue
 key=keys[f'Coherent collision solve {frame:04}'];d0=np.empty((len(key.data),3),np.float32);key.data.foreach_get('co',d0.ravel())
 mat=np.array(shirt.matrix_world,dtype=float);mi=np.linalg.inv(mat[:3,:3]).T
 trials=[];states=[]
 for m,r in [(.003,.025),(.004,.035),(.005,.045),(.006,.055)]:
  delta,pts=patch_for_pairs(v,f,ed,sb,pairs,m,r);d=d0+delta@mi;key.data.foreach_set('co',d.astype(np.float32).ravel());control.data.update();control.data.shape_keys.update_tag();s.frame_set(frame);bpy.context.view_layer.update()
  q=geom_audit();q.update({'radius':r,'margin':m,'disp_mm':float(np.max(np.linalg.norm(delta,axis=1))*1000),'bad_center':pts.mean(0).tolist()});print('TRIAL',frame,q,flush=True);trials.append(q);states.append(d.astype(np.float32))
  if not any(score(q)):break
 best=min(range(len(trials)),key=lambda i:score(trials[i]));keep=score(trials[best])<score(base)
 key.data.foreach_set('co',(states[best] if keep else d0).ravel());control.data.update();control.data.shape_keys.update_tag();s.frame_set(frame);bpy.context.view_layer.update();logs.append({'frame':frame,'before':base,'trials':trials,'kept':keep,'result':geom_audit()});print('KEPT',frame,keep,logs[-1]['result'],flush=True)
(P/'refined_anchor_trials.json').write_text(json.dumps(logs,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(P/'E002_Coherent_Armpit_Anchored_Refined_REVIEW.blend'))
qa=[]
for frame in anchors+[28,50,100,155,176,207,1]:
 s.frame_set(frame);bpy.context.view_layer.update();st=geom_audit();st['frame']=frame;print('FINAL_REFINED',st,flush=True);qa.append(st)
(P/'anchored_refined_geometry.json').write_text(json.dumps(qa,indent=2))
s.render.use_sequencer=False;s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100;s.cycles.samples=8;s.cycles.use_denoising=False;s.render.image_settings.file_format='PNG'
for frame in [15,72,128,146,198]:
 row=next(r for r in qa if r['frame']==frame)
 if any(score(row)):continue
 s.frame_set(frame);s.render.filepath=str(P/f'Refined_Coherent_F{frame:03}.png');bpy.ops.render.render(write_still=True)
