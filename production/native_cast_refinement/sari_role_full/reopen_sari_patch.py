import bpy,numpy as np,sys,pathlib,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from contact_helpers import geom,tree,selfpairs
out=pathlib.Path(sys.argv[sys.argv.index('--')+1]);s=bpy.context.scene;body=next(o for o in s.objects if o.type=='MESH'and('connected cc0 body'in o.name.lower()or('integrated'in o.name.lower()and'body'in o.name.lower())));sari,choli=[next(o for o in s.objects if o.get('coherent_role')==k)for k in ('sari','choli')]
rows=[]
for f in range(1,50):
 s.frame_set(f);bpy.context.view_layer.update();B,BF,_=geom(body);S,SF,_=geom(sari);U,UF,_=geom(choli);bt,st,ut=tree(B,BF),tree(S,SF),tree(U,UF)
 p={'choli_body':len(ut.overlap(bt)),'sari_body':len(st.overlap(bt)),'sari_choli':len(st.overlap(ut)),'sari_self':len(selfpairs(st,[set(x)for x in SF])),'choli_self':len(selfpairs(ut,[set(x)for x in UF]))};row={'frame':f,'contacts':p};rows.append(row);print(row,flush=True)
out.write_text(json.dumps({'frames':rows,'scope':'native reopen all 49 core garment categories'},indent=2))
