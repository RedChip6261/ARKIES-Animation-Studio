#!/usr/bin/env python3
"""Partition diagnostic source-clock frames into deterministic cut-local ranges.
Reuse only receipts with the exact current render key, dimensions, source
clock and bytes. No full episode plan here: E is exactly 480 native frames."""
import argparse,json,pathlib,hashlib
ROOT=pathlib.Path(__file__).resolve().parents[2]
def source_plan(ids,root=ROOT,existing=None,key=None):
    plan=json.loads((root/'tools/e002/master_diagnostic_plan.json').read_text())
    cuts=json.loads((root/'projects/E002_staging_review.json').read_text())['edits']['E002']['cuts']
    intervals=[]
    for id in ids:
        if id=='A':continue
        for segment in plan['diagnostics'][id]['segments']:intervals.append((segment['start'],segment['end']))
    union=[]
    for lo,hi in sorted(intervals):
        if union and lo<=union[-1][1]:union[-1]=(union[-1][0],max(hi,union[-1][1]))
        else:union.append((lo,hi))
    original_total=sum(b-a for a,b in union)
    # Subtract only actual byte-verified source-frame receipts of the identical key.
    # Incompatible prior source must never silently enter a new diagnostic.
    if existing:
        if not key:raise ValueError('exact render key required for reuse')
        for p in pathlib.Path(existing).rglob('receipt.json'):
            r=json.loads(p.read_text());vid=p.parent/'shot.mp4'
            if not vid.is_file():continue
            if r['render_key']!=key:raise ValueError('incompatible render-key at '+str(p))
            if r['end']-r['start']!=r['frames'] or hashlib.sha256(vid.read_bytes()).hexdigest()!=r['sha256']:raise ValueError('corrupt receipt '+str(p))
            lo,hi=r['start'],r['end'];remain=[]
            for a,b in union:
                if hi<=a or lo>=b:remain.append((a,b));continue
                if a<lo:remain.append((a,lo))
                if hi<b:remain.append((hi,b))
            union=remain
    rows=[]
    for i,c in enumerate(cuts,1):
        a,b=(c['start']+1)//2,(c['end']+1)//2
        for lo,hi in union:
            start,limit=max(lo,a),min(hi,b)
            if limit<=start:continue
            # Bound critical path for native closeups: split long cut-local
            # intervals without changing absolute source clock or camera.
            while start<limit:
                end=min(limit,start+80)
                offset=2*start-c['start'];span=min(2*(end-start),c['end']-2*start);n=end-start
                assert (span+1)//2==n and offset>=0
                rows.append({'range_id':f'cut{i:02d}_{start:04d}_{end:04d}','cut':i,'start':start,'end':end,'offset':offset,'span':span,'frames':n})
                start=end
    assert sum(r['frames'] for r in rows)==sum(b-a for a,b in union)
    return plan,rows
def groups(rows,count):
    loads=[0]*count;res=[[] for _ in loads]
    for row in sorted(rows,key=lambda r:-r['frames']):
        k=min(range(count),key=lambda i:(loads[i],i));res[k].append(row);loads[k]+=row['frames']
    return res,loads
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--ids',default='BCD');p.add_argument('--groups',type=int,default=12);p.add_argument('--out',type=pathlib.Path);p.add_argument('--existing',type=pathlib.Path);p.add_argument('--render-key');a=p.parse_args();plan,rows=source_plan(a.ids,existing=a.existing,key=a.render_key);gs,loads=groups(rows,a.groups)
    out={'ids':a.ids,'source_fps':24,'frames':sum(loads),'groups':gs,'loads':loads,'rows':rows}
    if a.out:a.out.write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({'ids':a.ids,'ranges':len(rows),'frames':sum(loads),'loads':loads}))
