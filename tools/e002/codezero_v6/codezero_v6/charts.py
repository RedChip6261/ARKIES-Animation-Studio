"""Offline charts from verified measurements. One scale per quantity and workload."""
import json,sys,statistics,html
from pathlib import Path
def read(p):return json.loads(Path('evidence',p+'.json').read_text())
def fmt(x):
    if x==int(x):return f'{x:,.0f}'
    return f'{x:,.3f}'.rstrip('0').rstrip('.')
metrics={
 'wall_s':('Elapsed time','s'),'cpu_s':('CPU time','s'),'peak_mib':('Peak process-tree RSS','MiB'),'fps':('Completed frames per second','fps'),
 'executed':('Tasks rebuilt','tasks'),'reused':('Tasks reused','tasks'),'rendered':('Frames rendered in Blender','frames'),'output_bytes':('Encoded output size','bytes'),
 'user_s':('CPU in user space','s'),'system_s':('CPU in kernel space','s'),'core_pct':('Mean CPU utilization','% of one core'),'rss_samples':('Memory observations','samples'),
 'blocks_read':('Block input','blocks'),'blocks_written':('Block output','blocks'),'minor_faults':('Minor page faults','faults'),'major_faults':('Major page faults','faults'),
 'voluntary_cs':('Voluntary context switches','switches'),'involuntary_cs':('Involuntary context switches','switches')}
names={'clean':'Cold start','unchanged':'Unchanged','one_shot':'One camera','shared_rig':'Shared rig','caption_only':'Caption only'}
modes=['original','v6']
def medians(rows,n,trials):
    out={}
    for key in n:
        group=[t for t in rows if t['scenario']==key]
        assert sorted(t['trial'] for t in group)==list(range(1,trials+1))
        assert all(t['proof'] and set(t[m])==set(metrics) for t in group for m in modes)
        assert all(t['proof']==group[0]['proof'] for t in group)
        out[key]={m:{k:statistics.median(t[m][k] for t in group) for k in metrics} for m in modes}
        out[key]['speedup']=out[key]['original']['wall_s']/out[key]['v6']['wall_s']
    total=[sum(t[m]['wall_s'] for t in rows) for m in modes]
    return dict(runs=len(rows),per_case=trials,times=dict(zip(modes,total)),ratio=total[0]/total[1],cases=out)
def legend(a='Original scripts',b='Code_Zero V6'):
    return f'<div class="legend"><span class="ori">{a}</span><span class="new">{b}</span></div>'
def bars(title,unit,rows):
    top=max([x for _,a,b in rows for x in (a,b)]+[0]) or 1
    parts=[f'<article><h3>{title} <small>{unit}</small></h3>']
    for label,a,b in rows:
        parts.append(f'<div class="row"><strong>{label}</strong>')
        for k,v in enumerate((a,b)):
            parts.append(f'<div class="axis c{k}"><i><b style="width:{v/top*100:.6f}%"></b></i><em>{fmt(v)}</em></div>')
        parts.append('</div>')
    return ''.join(parts)+'</article>'
def section(summary):
    cases=summary['cases']
    tab='<table><thead><tr><th>Revision</th><th>Original, s</th><th>V6, s</th><th>Speedup</th></tr></thead><tbody>'
    for k,r in cases.items():
        cls='gain' if r['speedup']>=3 else ('cost' if r['speedup']<1 else '')
        tab+=f'<tr><td>{names[k]}</td><td>{r["original"]["wall_s"]:.3f}</td><td>{r["v6"]["wall_s"]:.3f}</td><td class="{cls}">{r["speedup"]:.2f}×</td></tr>'
    tab+='</tbody></table>'
    block=''.join(bars(title,u,[(names[c],d['original'][m],d['v6'][m]) for c,d in cases.items()]) for m,(title,u) in metrics.items())
    return tab+legend()+'<div class="grid">'+block+'</div>'
css="""
*{box-sizing:border-box}body{margin:0;background:#f3f3ee;color:#122a30;font:16px/1.5 system-ui,sans-serif;font-variant-numeric:tabular-nums}
main,header>div,nav{width:min(1040px,92vw);margin:auto}header{background:#102e34;color:white;padding:39px 0 33px}
header p{color:#c7ddd8}header small{color:#91efc6;letter-spacing:.15em;font-weight:700}
h1{font-size:clamp(30px,5vw,55px);line-height:1.07;letter-spacing:-.045em;margin:15px 0 10px}
h2{font-size:26px;letter-spacing:-.025em;margin:0 0 10px}h3{display:flex;justify-content:space-between;align-items:baseline;font-size:17px;margin:0;gap:9px}
h3 small{color:#52616b;font-weight:500;font-size:12px;text-align:right}
section{margin-top:32px;border-top:2px solid #bdcdc7;padding-top:21px}p{max-width:83ch;margin:8px 0 14px}
header p{margin-bottom:0}nav{display:flex;flex-wrap:wrap;gap:12px 25px;padding-top:17px}a{color:#006653;font-weight:650}
.headline,.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
.headline{margin:24px 0 0}.headline article{border-left:5px solid #038574}.big{display:block;letter-spacing:-.045em;font-size:39px;font-weight:780;line-height:1.2}
article{background:white;border:1px solid #d9e1da;border-radius:9px;padding:18px;break-inside:avoid}
.row{margin-top:13px}.row strong{font-weight:540;font-size:13px}.axis{display:flex;gap:8px;align-items:center;height:19px}
i{display:block;background:#edf1ed;flex:1;height:9px}i b{display:block;height:100%;background:#6576a7}
.c1 i b{background:#007e69}em{font:600 13px system-ui;text-align:right;min-width:82px;font-variant-numeric:tabular-nums}
.legend{display:flex;gap:19px;font-size:14px;font-weight:600;flex-wrap:wrap;margin:20px 0 13px}
.legend span:before{content:"";display:inline-block;margin-right:7px;width:15px;height:10px;background:#6576a7}.legend .new:before{background:#007e69}
table{width:100%;border-collapse:collapse;background:white;font-size:15px}td,th{padding:10px;text-align:right;border-bottom:1px solid #dce3dd}th{background:#dfe8e1}
td:first-child,th:first-child{text-align:left}td:last-child{font-weight:720}.gain{color:#007159}.cost{color:#a73d1b}
details{margin:23px 0}summary{cursor:pointer;font-weight:630}pre{background:white;white-space:pre-wrap;overflow-wrap:anywhere;font-size:12px;padding:12px}
footer{padding:30px 0 60px;color:#57636b}li{margin:.4em 0}ul{padding-left:1.1em}
@media(max-width:700px){.grid,.headline{grid-template-columns:minmax(0,1fr)}td,th{font-size:12px;padding:9px 4px}article{padding:14px}h2{font-size:23px}.legend{font-size:13px}body{font-size:15px}}
@media print{nav,details{display:none}body{font-size:11pt}article{padding:10px}*{print-color-adjust:exact}}
"""
def main(dst):
    trials=read('trials');full=read('full_trials');lookup=read('lookup')
    small=medians(trials,names,3);large=medians(full,['unchanged','caption_only'],1)
    Path('evidence/medians.json').write_text(json.dumps(dict(paired=small,review=large),indent=2))
    def score(d,title,desc):
        return f'<article><strong>{title}</strong><span class="big">{d["ratio"]:.2f}×</span>{desc}<br>{d["times"]["original"]:.2f} s → {d["times"]["v6"]:.2f} s</article>'
    missing=[names[k].lower() for k,r in small["cases"].items() if r["speedup"]<1]
    losses='Slower V6 medians occurred for '+', '.join(missing)+'.' if missing else 'No V6 elapsed-time median exceeded its paired baseline.'
    hits=[names[k].lower() for k,r in small["cases"].items() if r["speedup"]>=3]
    hit='The 3× target was reached for '+', '.join(hits)+'.' if hits else 'No scenario reached 3×.'
    def context(k,title,u):
        return bars(title,u,[('Six project lookups',lookup['original'][k],lookup['v6'][k])])
    assets=read('verification')
    assert full[0]['proof']['build/E002_V6_Review.mp4']==assets['sha256']
    htmltext=f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ARKIES • E002 V6 performance</title><style>{css}</style>
<header><div><small>ARKIES &nbsp; / &nbsp; EPISODE 02 &nbsp; / &nbsp; 27 DEC 2026</small><h1>What changed render time?</h1>
<p>The Black Thread · Blender 4.3.2 on CPU · 24 fps · 180 × 320 native review frames</p></div></header>
<nav><a href="#cut">20-second cut</a><a href="#paired">Five edits</a><a href="#context">Retrieval</a><a href="#method">Method</a></nav><main>
<div class="headline">{score(large,'480 frames • already rendered','One replay and one caption revision')}{score(small,'Two frames • mixed work','Five scenarios, three trials each')}</div>
<p>Each headline divides total original time by total V6 time. The two workloads answer different questions. The full-cut tests start with all 480 images available. Only the small test includes a fresh render. Neither ratio predicts the first 150-second episode render.</p>
<section id="cut"><h2>Revising the 20-second cut</h2>
<p>One observed pair per revision. Both paths used the same 480 PNG files. The original frame checks opened Blender for six ranges and rebuilt sound, captions and the movie. V6 verified its receipts and skipped unchanged work. The caption edit rebuilt just the captions and movie. In each pair the resulting movie, PCM mix and subtitle file matched byte for byte.</p>
{section(large)}</section>
<section id="paired"><h2>Five edits on two native camera cuts</h2>
<p>Each bar shows the median of three trials. {hit} {losses} All 15 pairs matched for source RGB, decoded video, decoded audio and timestamps. An edit had to change the intended output to count.</p>
{section(small)}</section>
<section id="context"><h2>Finding production records</h2>
<p>Six local lookups used five unique questions on {lookup['documents']} indexed files. The batch returned the same answers within its 4,000-byte content allowance. The byte counts include the JSON-RPC envelope. Setup, indexing and the repeated verification request are excluded.</p>
{legend('Individual requests','V6 batch')}<div class="grid">{context('requests','Local tool requests','calls')}{context('sent','Request data','bytes')}{context('received','Response data','bytes')}</div></section>
<section id="method"><h2>How to read these measurements</h2>
<ul><li>All bars start at zero. The longest bar sets the scale for each panel. Green speedup values reach 3×. Rust values mark slower V6 results. The table divides the original time by the V6 time.</li>
<li>The baseline runs the supplied native E002 scripts with their existing PNG guards. An operator invalidates only affected frames for the original path. Both paths run one job at a time, with eight Blender threads, four Cycles samples and seed zero. Cold means an empty job cache. Filesystem caches were left intact.</li>
<li>The small trial uses source frames 94 and 150. Each fresh pair proceeds through load, replay, a camera shift of 0.018 on the first cut, a temporary 1.5% head-bone scale adjustment on both characters, then a Telugu punctuation edit. Trial order between implementations alternates. Changes stay in scratch copies.</li>
<li>Elapsed time includes process startup and pipeline checks. Paired hash comparisons run afterward. CPU time sums user and kernel time for descendants. 100% represents one occupied core. Process-tree RSS is sampled about every 25 ms and may count shared pages twice. Short peaks can be missed. Block counters reflect OS accounting and caching. Zero blocks can reflect memory-cached reads.</li>
<li>Throughput counts requested frames divided by elapsed time, including reuse. Task hits count whole ranges or layers. A full review has nine tasks and a small run has five. Output size covers the MP4 only. No changes to render resolution, sampling or frame rate were allowed between measured paths.</li>
<li>The paired scripts provide the available baseline. A verified V1 executable, account tokens, weekly quota, power, GPU use and monetary cost were unavailable. No estimates are reported for them. All measurements are local.</li></ul></section>
<details><summary>Inspect raw measurements and output hashes</summary><pre>{html.escape(json.dumps(dict(full=full,paired=trials),indent=2))}</pre></details>
<footer>ARKIES • Code_Zero V6 • E002 review only<br>Movie SHA-256 <span style="overflow-wrap:anywhere">{assets['sha256']}</span></footer></main></html>"""
    Path(dst).write_text(htmltext)
    print(small['ratio'],large['ratio'],{k:round(r['speedup'],3) for k,r in small['cases'].items()})
if __name__=='__main__':main(sys.argv[1])
