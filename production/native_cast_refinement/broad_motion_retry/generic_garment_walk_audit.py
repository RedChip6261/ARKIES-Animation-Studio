"""Representative native gait audit without editing any source asset.
Counts core garment/body, core/core and nonadjacent self-overlap separately."""
import bpy,numpy as np,sys,pathlib,json,hashlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from contact_helpers import geom,tree,selfpairs
args=sys.argv[sys.argv.index('--')+1:];out=pathlib.Path(args[0]);s=bpy.context.scene
role=pathlib.Path(bpy.data.filepath).parent.name
objs=[o for o in s.objects if o.type=='MESH' and not o.hide_render]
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
assert body is not None,[(o.name,len(o.data.vertices))for o in objs]
types={o.name:kind(o)for o in objs}
if role=='lakshmi':
 for o in objs:
  if '02 • choli'in o.name.lower():types[o.name]='upper'
core=[o for o in objs if types[o.name] in ('upper','lower','belt','drape','trim')]
primary={o.name for o in core if types[o.name]!='trim'}
assert primary,(role,[(o.name,types[o.name])for o in objs])
rows=[]
for fr in (1,7,13,19,25,31,37,43,49):
 s.frame_set(fr);bpy.context.view_layer.update();B,BF,_=geom(body);bt=tree(B,BF)
 ds={o.name:geom(o)for o in core};T={n:tree(v,f)for n,(v,f,e)in ds.items()}
 body_hits={n:len(t.overlap(bt))for n,t in T.items()}
 self_hits={n:len(selfpairs(T[n],[set(f)for f in fs]))for n,(v,fs,e)in ds.items()}
 names=sorted(T);between={f'{a} | {b}':len(T[a].overlap(T[b]))for i,a in enumerate(names)for b in names[i+1:]}
 row={'frame':fr,'body':body_hits,'self':self_hits,'between':between,'primary_body_pairs':sum(v for k,v in body_hits.items()if k in primary),'primary_self_pairs':sum(v for k,v in self_hits.items()if k in primary),'primary_between_pairs':sum(v for k,v in between.items() if all(x in primary for x in k.split(' | ')))};rows.append(row);print(fr,row['primary_body_pairs'],row['primary_self_pairs'],row['primary_between_pairs'],flush=True)
q={'source_sha256':hashlib.sha256(pathlib.Path(bpy.data.filepath).read_bytes()).hexdigest(),'scope':'actual representative native gait, overlap counts include intentional layered garment contacts; no artistic approval','core_names':[o.name for o in core],'primary_cloth_names':sorted(primary),'frames':rows}
out.write_text(json.dumps(q,indent=2))
