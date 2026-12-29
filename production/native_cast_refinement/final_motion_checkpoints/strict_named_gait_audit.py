"""Representative native gait audit without editing any source asset.
Counts core garment/body, core/core and nonadjacent self-overlap separately."""
import bpy,numpy as np,sys,pathlib,json,hashlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tunic_full_gate'))
from contact_helpers import geom,tree,selfpairs
args=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(args[0]);s=bpy.context.scene
body=next(o for o in s.objects if o.type=='MESH'and ('integrated cc0 body'in o.name.lower()or 'connected cc0 body'in o.name.lower()or'01 • body and hands'in o.name.lower()))
tokens=('tunic','sari','skirt','pallu','trouser','dhoti','belt','blouse','choli','armor','armour','scarf','angavastram','robe','shirt','leg fabric','woven','collar','mantle','garment','panel','placket','vest edge')
skip=('hair','brow','paint','bangle','flower','clasp','badge','strap','earring','jewel','scroll','satchel','bundle','face','sash piping')
core=[o for o in s.objects if o.type=='MESH' and not o.hide_render and ('wardrobe' in o.name.lower() or any(t in o.name.lower()for t in ('continuous fitted torso','woven continuous sash','shoulder attached flowing cloth','bifurcating tailored dhoti','ceremonial shoulder-to-waist cotton sash','work vest edge','woven straight front placket'))) and any(t in o.name.lower()for t in tokens) and not any(t in o.name.lower()for t in skip)]
assert core,'No identified core garment; independent inspection required'
primary={o.name for o in core if not any(x in o.name.lower()for x in ('trim','border','edging','piping','braid'))}
groups={g.index:g.name.lower().replace('-','').replace('_','')for g in body.vertex_groups}
legmask={side:np.array([sum(w.weight for w in v.groups if groups.get(w.group,'').startswith(side) and any(k in groups.get(w.group,'')for k in ('thigh','shin','foot','toe')))>0.55 for v in body.data.vertices])for side in ('l','r')}
rows=[]
for fr in range(1,50):
 s.frame_set(fr);bpy.context.view_layer.update();B,BF,_=geom(body);bt=tree(B,BF)
 lf=[f for f in BF if all(legmask['l'][i]for i in f)];rf=[f for f in BF if all(legmask['r'][i]for i in f)];legcontact=len(tree(B,lf).overlap(tree(B,rf))) if lf and rf else None
 ds={o.name:geom(o)for o in core};T={n:tree(v,f)for n,(v,f,e)in ds.items()}
 body_hits={n:len(t.overlap(bt))for n,t in T.items()}
 self_hits={n:len(selfpairs(T[n],[set(f)for f in fs]))for n,(v,fs,e)in ds.items()}
 names=sorted(T);between={f'{a} | {b}':len(T[a].overlap(T[b]))for i,a in enumerate(names)for b in names[i+1:]}
 row={'frame':fr,'leg_skin_intersections':legcontact,'body':body_hits,'self':self_hits,'between':between,'primary_body_pairs':sum(v for k,v in body_hits.items()if k in primary),'primary_self_pairs':sum(v for k,v in self_hits.items()if k in primary),'primary_between_pairs':sum(v for k,v in between.items() if all(x in primary for x in k.split(' | ')))};rows.append(row);print(fr,row['primary_body_pairs'],row['primary_self_pairs'],row['primary_between_pairs'],flush=True)
q={'source_sha256':hashlib.sha256(pathlib.Path(bpy.data.filepath).read_bytes()).hexdigest(),'scope':'actual representative native gait, overlap counts include intentional layered garment contacts; no artistic approval','core_names':[o.name for o in core],'primary_cloth_names':sorted(primary),'frames':rows}
out.write_text(json.dumps(q,indent=2))
