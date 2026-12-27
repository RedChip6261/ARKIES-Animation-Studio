"""Measure local MCP traffic on six lookups, comparing identical answers."""
from pathlib import Path
import json,subprocess as sp,sys,os,tempfile
def run():
    files=sorted([*Path('codezero_v6').glob('*.py'),Path('cfg/opening.json'),Path('story/original/episode_002.json'),Path('evidence/continuity/CONTINUITY.md')])
    terms=['execute','compile_shots','execute','D03','Krishna','atomic']
    with tempfile.TemporaryDirectory(dir='build') as root:
        bot=sp.Popen([sys.executable,'codezero_v6/server.py'],env=dict(os.environ,CODEZERO_DB=root+'/test.sqlite'),stdin=sp.PIPE,stdout=sp.PIPE)
        def rpc(name,**args):
            msg=dict(jsonrpc='2.0',id=1,method='tools/call',params=dict(name=name,arguments=args))
            body=(json.dumps(msg,ensure_ascii=False)+'\n').encode();bot.stdin.write(body);bot.stdin.flush()
            raw=bot.stdout.readline();data=json.loads(json.loads(raw)['result']['content'][0]['text'])
            return data,len(body),len(raw)
        try:
            for p in files:rpc('index',path=str(p),text=p.read_text())
            batch,s,r=rpc('batch',queries=terms,budget=4000)
            assert set(batch)==set(terms) and all(batch.values())
            budget=4000-len(json.dumps(dict.fromkeys(batch,[]),ensure_ascii=False).encode())+2*len(batch);limits={}
            for i,(q,rows) in enumerate(batch.items()):
                limits[q]=budget//(len(batch)-i);budget-=len(json.dumps(rows,ensure_ascii=False).encode())
            first=[rpc('retrieve',query=q,budget=limits[q]) for q in terms]
            assert all(a[0]==batch[q] for a,q in zip(first,terms)) and rpc('batch',queries=terms,budget=4000)[0]==batch
            proof=dict(documents=len(files),source_bytes=sum(p.stat().st_size for p in files),indexed=[str(p) for p in files],terms=terms,batch=batch,query_only=True,matching=True,original=dict(requests=len(first),sent=sum(a[1] for a in first),received=sum(a[2] for a in first)),v6=dict(requests=1,sent=s,received=r))
            Path('evidence/lookup.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2))
            print(len(files),proof['original'],proof['v6'])
        finally:bot.stdin.close();bot.wait()
if __name__=='__main__':run()
