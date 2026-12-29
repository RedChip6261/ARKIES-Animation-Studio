import sys,numpy as np, pathlib,json,struct
path=pathlib.Path(sys.argv[1]);role=sys.argv[2];out=pathlib.Path('cast_refine/results')
with path.open('rb')as f:
 assert f.read(4)==b'ARC2';count=struct.unpack('<I',f.read(4))[0]
 a=np.fromfile(f,dtype=[('f','<f4',(28,)),('obj','<u4')]);assert len(a)==count
meta=json.load(open(path.with_suffix('.json')));data={};details=[]
for j,oid in enumerate(np.unique(a['obj'])):
 aa=a[a['obj']==oid]['f'];v=aa[:,:27].reshape(-1,9);name=meta['objects'][oid-1]['name'];n=name.lower();pos=v[:,:3].copy();nor=v[:,3:6].copy();col=v[:,6:9]
 pos=pos[:,[0,2,1]];pos[:,2]*=-1;pos/=.003;nor=nor[:,[0,2,1]];nor[:,2]*=-1
 edge=.85;shine=.052
 if any(k in n for k in ('hair','scalp','groom','beard','moustache','fur')):edge=.6;shine=.08
 if any(k in n for k in ('source fitted','surface fitted brow','eye, lids','gaze','ocular globe','lash','pupil')):edge=0;shine=-1
 elif any(k in n for k in ('cloth','wardrobe','pallu','robe','sash','dhoti','belt','choli','pleat')):edge=.80;shine=.023
 elif any(k in n for k in ('gold','brass','jewel','bangle','copper')):edge=.35;shine=.35
 style=np.tile(np.array([edge,shine],dtype='f'),(len(v),1));data[f'v{j}']=np.concatenate([pos,nor,col,style],axis=1).astype('f');data[f'i{j}']=np.arange(len(v),dtype='u4')
 details.append({'name':name,'vertices':len(v),'triangles':len(v)//3,'edge':edge,'shine':shine})
np.savez_compressed(out/(role+'.npz'),**data);(out/(role+'_meta.json')).write_text(json.dumps(details));print(role,'actual triangles',count)
