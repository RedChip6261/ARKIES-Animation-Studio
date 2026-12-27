"""Retrieve exact shots and guard the live E002 delivery in a private worktree."""
import sys,json,sqlite3,subprocess,argparse,os,io,contextlib
from pathlib import Path
from engine import filehash
from runtime import Runtime
from arkies import compile_shots
from production import make
from finish import spec
targets={'opening':'E002_S1_B1','pour_pre':'E002_S1_B2','pour_contact':'E002_S1_B2',
         'pour_post':'E002_S1_B2','thread':'E002_S1_B2','cup':'E002_S2_B3',
         'captions':'E002_S1_B1','mix':'E002_S1_B1'}
def lookup(keys):
    keys=list(dict.fromkeys(keys))
    if not 1<=len(keys)<=9:raise ValueError('Request 1–9 distinct beats')
    base=Path('registry/shots.jsonl')
    folder=Path('.codezero-v6');folder.mkdir(exist_ok=True)
    index=sqlite3.connect(folder/'studio.sqlite')
    index.executescript('create table if not exists beats(id text primary key,episode text,record text);create table if not exists origin(k text primary key,sha text);')
    sha=filehash(base)
    with index:
        if index.execute("select sha from origin where k='registry'").fetchone()!=(sha,):
            index.execute('delete from beats')
            for line in base.read_text().splitlines():
                r=json.loads(line)
                index.execute('insert into beats values(?,?,?)',(r['id'],r['episode'],line))
            if index.execute('select count(*),count(distinct episode) from beats').fetchone()!=(972,108) or filehash(base)!=sha:
                raise ValueError('Incomplete or changing episode ledger')
            index.execute('insert or replace into origin values(?,?)',('registry',sha))
        records=[]
        for key in keys:
            hit=index.execute('select record from beats where id=?',(key,)).fetchone()
            if not hit:raise KeyError(key)
            records.append(json.loads(hit[0]))
    index.close()
    return records
def select(target):
    ids=list(targets.values()) if target=='delivery' else [targets[target]]
    rows=lookup(ids)
    for row in rows:
        if not row.get('renders') or row.get('approval')!='excerpt pending review':raise ValueError(row['id'])
        if row['id']=='E002_S1_B2' and 'RIGHT wrist' not in row.get('conflict',''):raise ValueError('Wrist direction gate')
    return rows
def build(target,plan_only=False):
    rows=select(target)
    if not plan_only:
        if subprocess.check_output(['blender','--version'],text=True).splitlines()[0]!='Blender 4.3.2':
            raise RuntimeError('Review requires the staged Blender version')
        with contextlib.redirect_stdout(io.StringIO()):
            make()
            spec()
    doc=json.loads(Path('delivery_spec.json').read_text())
    graph=compile_shots(doc);tasks=graph['tasks']
    wanted=set()
    def reachable(node):
        if node in wanted:return
        wanted.add(node)
        for name in tasks[node]['deps']:reachable(name)
    reachable(target)
    for name in wanted:
        if name=='delivery':continue
        beat=next(r for r in rows if targets[name]==r['id'])
        scope='pour' if name.startswith('pour_') else ('opening' if name in ('mix','captions') else name)
        if scope not in beat['renders']:raise RuntimeError('Unmapped shot '+name)
        if 'frames' in tasks[name]:
            config=json.loads(Path(tasks[name]['argv'][-1]).read_text())
            assets=json.loads(Path('cfg',('pour_contact' if name=='pour_contact' else scope)+'_assets.json').read_text())
            if assets['hash']!=filehash(config['source']) or assets['unresolved']:
                raise RuntimeError('Source scan required '+name)
    if 'opening' in wanted:
        cfg=json.loads(Path('cfg/opening.json').read_text())
        timing=json.loads(Path(cfg['timing']).read_text())
        if timing['onsets']!=cfg['authored_onsets'] or timing['sample_rate']!=48000 or any(filehash(p)!=h for p,h in cfg['authored_pcm'].items()):
            raise RuntimeError('PCM or dialogue timing changed. Re-author facial control curves.')
    summary=dict(target=target,beats=[r['id'] for r in rows],constraints=[r['conflict'] for r in rows if r.get('conflict')],tasks=sorted(wanted),approval='pending')
    if not plan_only:
        summary['run']=Runtime('.codezero-runtime.sqlite').execute(graph,Path.cwd(),targets=[target])
        # A receipt describes only the selected production work.
        receipt=Path('.codezero-v6/last-'+target+'.json')
        tmp=receipt.with_suffix('.tmp');tmp.write_text(json.dumps(summary,indent=2));os.replace(tmp,receipt)
    return summary
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['lookup','plan','build'])
    p.add_argument('ids',nargs='*')
    a=p.parse_args()
    if a.action=='lookup':
        print(json.dumps(lookup(a.ids),ensure_ascii=False))
    else:
        if len(a.ids)>1:p.error('Specify one task')
        print(json.dumps(build(a.ids[0] if a.ids else 'delivery',a.action=='plan'),ensure_ascii=False))
