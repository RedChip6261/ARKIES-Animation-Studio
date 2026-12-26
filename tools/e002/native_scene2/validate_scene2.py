import bpy,json,sys,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'motion/pour_contact'));from vessel_pose import mesh,bvh
s=bpy.context.scene;hero=bpy.data.objects['E002 / 008 • animated geometry'];elder=bpy.data.objects['Lakshmi unique elderly female body'];cloth=bpy.data.objects['Lakshmi continuous woven saree ribbon'];shirt=bpy.data.objects['Lakshmi connected fitted blouse'];proxy=bpy.data.objects['Lakshmi master collision reference • full unmasked skin'];hr=bpy.data.objects['Krishna actual source native rig'];er=bpy.data.objects['Lakshmi armature']
# Actual triangle indices retained for local self and collision audit.
center=np.array([-.030133853,-.20927236,1.052572012])
def selfpairs(v,f,local=False):
 if local:f=f[np.linalg.norm(v[f].mean(1)-center,axis=1)<.12]
 b=bvh(v,f);pairs=np.array(b.overlap(b),dtype=np.int32).reshape(-1,2);pairs=pairs[pairs[:,0]<pairs[:,1]]
 a=f[pairs[:,0]];c=f[pairs[:,1]];return int(np.sum(~np.any(a[:,:,None]==c[:,None,:],axis=(1,2))))
def ids(o,tags,threshold=.4):
 names={g.index:g.name for g in o.vertex_groups};return np.array([v.index for v in o.data.vertices if any(names[g.group].startswith(tags)and g.weight>threshold for g in v.groups)],dtype=np.int32)
hgroups={k:ids(hero,tags)for k,tags in {'near':('NearHand','NearDigit'),'far':('FarHand','FarDigit','FarForearm'),'farhand':('FarHand','FarDigit'),'core':('Pelvis','Chest','Neck','Head','NearThigh','FarThigh'),'tip':('NearDigit0_2',)}.items()}
egroups={k:ids(elder,tags)for k,tags in {'near':('r-hand','r-finger-'),'far':('l-hand','l-finger-'),'core':('pelvis','spine-','neck','head','l-thigh','r-thigh')}.items()}
props=[o for o in s.objects if o.type=='MESH' and o.name.startswith(('Scene2 heirloom portrait stand top','Scene2 shrine wooden leg','Scene2 teak frame','Scene2 father portrait backing','Exact inherited father portrait painting','Scene2 small clay diya'))]
frames=[1,44,56,120,126,180,234,255,300,351,395,405,417,435,449,480,501,540,563,641,680,720,753,782,800,840,900,975,1030,1071,1150,1200]
rows=[]
for f in frames:
 s.frame_set(f);bpy.context.view_layer.update();hv,hf=mesh(hero);ev,ef=mesh(elder);pv,pf=mesh(proxy);cv,cf=mesh(cloth);sv,sf=mesh(shirt)
 hb=bvh(hv,hf);eb=bvh(ev,ef);pb=bvh(pv,pf);cb=bvh(cv,cf);sb=bvh(sv,sf)
 hfs={k:hf[np.all(np.isin(hf,ii),axis=1)]for k,ii in hgroups.items()};efs={k:ef[np.all(np.isin(ef,ii),axis=1)]for k,ii in egroups.items()}
 hbs={k:bvh(hv,ff)for k,ff in hfs.items()if len(ff)};ebs={k:bvh(ev,ff)for k,ff in efs.items()if len(ff)}
 pair=np.array(cb.overlap(sb),dtype=np.int32).reshape(-1,2)
 row={'frame':f,'episode_s':50+(f-1)/24,'actor_pairs':len(hb.overlap(eb)),'shirt_skin':len(sb.overlap(pb)),'pallu_skin':len(cb.overlap(pb)),'shirt_hero':len(sb.overlap(hb)),'pallu_hero':len(cb.overlap(hb)),'shirt_local_self':selfpairs(sv,sf,True),'pallu_local_self':selfpairs(cv,cf,True),'layer_local':int(np.sum(np.linalg.norm(cv[cf].mean(1)[pair[:,0]]-center,axis=1)<.12)),'layer_global':len(pair),'hero_near_far':len(hbs['near'].overlap(hbs['far'])),'hero_near_core':len(hbs['near'].overlap(hbs['core'])),'hero_far_core':len(hbs['farhand'].overlap(hbs['core'])),'elder_interhands':len(ebs['near'].overlap(ebs['far'])),'elder_near_core':len(ebs['near'].overlap(ebs['core'])),'elder_far_core':len(ebs['far'].overlap(ebs['core'])),'elder_neck_gap_mm':1000*(er.pose.bones['head'].head-er.pose.bones['neck'].tail).length,'hero_neck_gap_mm':1000*(hr.pose.bones['Head'].head-hr.pose.bones['Neck'].tail).length,'near_index_to_far_mm':1000*min(hbs['far'].find_nearest(Vector(x))[3]for x in hv[hgroups['tip']]),'prop_skin_pairs':{},'prop_hero_pairs':{}}
 for o in props:
  q=bvh(*mesh(o));a=len(q.overlap(pb))+len(q.overlap(cb))+len(q.overlap(sb));b=len(q.overlap(hb))
  if a:row['prop_skin_pairs'][o.name]=a
  if b:row['prop_hero_pairs'][o.name]=b
 gates=['actor_pairs','shirt_skin','pallu_skin','shirt_hero','pallu_hero','shirt_local_self','pallu_local_self','layer_local','hero_near_far','hero_near_core','hero_far_core','elder_interhands','elder_near_core','elder_far_core']
 row['pass']=not any(row[x]for x in gates) and not row['prop_skin_pairs'] and not row['prop_hero_pairs'] and row['elder_neck_gap_mm']<.01 and row['hero_neck_gap_mm']<.01
 rows.append(row);print('S2QA',f,row['pass'],{k:row[k]for k in gates if row[k]},row['prop_skin_pairs'],row['prop_hero_pairs'],'near mm',round(row['near_index_to_far_mm'],2),flush=True)
 (P/'scene2_sample_geometry_partial.json').write_text(json.dumps(rows,indent=2))
(P/'scene2_sample_geometry.json').write_text(json.dumps(rows,indent=2));print('S2 QA',len(rows),sum(r['pass']for r in rows),flush=True)
