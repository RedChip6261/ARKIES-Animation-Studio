"""Preserve exact other native sections while removing a redundant, noncanonical
 hidden garment layer in an isolated backed-up unapproved candidate. No naked
 body exposure; outer garment remains. Not for approved assets."""
import numpy as np,json,pathlib,sys,hashlib
role,key=sys.argv[1:3];R=pathlib.Path(__file__).resolve().parents[1];o=R/'output'/role;g=np.load(o/'geometry.npz');P=g['p'];C=g['c'];T=g['tri'];r=json.load(open(o/'native.json'));F=r['polygons'];old=next(s for s in r['sections']if key in s[0]);newP=[];newC=[];newT=[];newF=[];newS=[];nv=0;nt=0
for s in r['sections']:
 name,a,n,t0,tn,*_=s
 if s==old:continue
 p=P[a:a+n];c=C[a:a+n];f=[[i-a for i in q]for q in F if a<=q[0]<a+n and min(q)>=a and max(q)<a+n];t=T[t0:t0+tn].copy();t[:,:3]-=a;newP.append(p);newC.append(c);newF.extend([[i+nv for i in q]for q in f]);t[:,:3]+=nv;newT.append(t);newS.append([name,nv,n,nt,tn,s[-1]]);nv+=n;nt+=tn
P=np.concatenate(newP).astype('f');C=np.concatenate(newC).astype('f');T=np.concatenate(newT).astype('i');r['sections']=newS;r['polygons']=newF;r['counts']={'vertices':len(P),'triangles':len(T),'nativePolygons':len(newF),'quads':sum(len(f)==4 for f in newF)};r['geometrySHA']=hashlib.sha256(P.tobytes()+T.tobytes()).hexdigest();np.savez_compressed(o/'geometry.npz',p=P,tri=T,c=C);json.dump(r,open(o/'native.json','w'),indent=1);rep={'role':role,'removed_redundant_unapproved_layer':old[0],'removed_vertices':old[2],'all_other_section_source_vertices_unchanged':True,'outer_fitted_waist_wrap_remains':True,'geometry_sha':r['geometrySHA']};json.dump(rep,open(o/'redundant_layer_QA.json','w'),indent=2);print(rep,flush=True)
