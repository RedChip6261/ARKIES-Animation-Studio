#!/usr/bin/env python3
"""Assemble actual source-clock diagnostics from verified native range shots.
One encode per diagnostic, original master audio trimmed at exact samples.
Before is actual frozen rejected MP4. After camera mode is explicit and must not be mislabeled.
"""
import argparse,hashlib,json,os,pathlib,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2]
def run(args):subprocess.run(args,check=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def seconds(f):return f/24
def load_receipts(folder):
    rows=[];keys=set();modes=set()
    for p in folder.rglob('receipt.json'):
        r=json.loads(p.read_text());vid=p.parent/'shot.mp4'
        if not vid.is_file():continue
        if sha(vid)!=r['sha256']:raise ValueError('range byte mismatch '+str(vid))
        if r['end']-r['start']!=r['frames']:raise ValueError('range count mismatch')
        keys.add(r['render_key']);modes.add(r.get('camera_reference','baseline'));r['path']=str(vid.resolve());rows.append(r)
    if len(keys)!=1:raise ValueError('Missing or mixed render keys: '+repr(keys))
    if len(modes)!=1 or not modes.issubset({'baseline','authored'}):raise ValueError('Missing or mixed camera modes: '+repr(modes))
    return rows,keys.pop(),modes.pop()
def cover(rows,a,b):
    out=[];cursor=a
    while cursor<b:
        eligible=[r for r in rows if r['start']<=cursor<r['end']]
        if not eligible:raise ValueError(f'missing actual frame {cursor}')
        r=max(eligible,key=lambda r:r['end']);end=min(b,r['end'])
        out.append((r['path'],cursor-r['start'],end-r['start']));cursor=end
    return out
def make(id,segments,rows,master,baseline,out,w,h,after):
    args=['ffmpeg','-nostdin','-hide_banner','-v','error','-y']
    filters=[];vlabels=[];input_count=0
    # Use original source clock ASS. Global PTS during overlay, then reset.
    sub=str(ROOT/'audio/voices/E002/master_telugu.te.ass');font=str(ROOT/'audio/fonts')
    for k,s in enumerate(segments):
        lo,hi=s['start'],s['end'];pieces=cover(rows,lo,hi) if after else [(str(baseline),lo,hi)]
        labels=[]
        for f,(p,a,b) in enumerate(pieces):
            args+=['-i',p];name=f'q{k}_{f}'
            filters.append(f'[{input_count}:v]trim=start_frame={a}:end_frame={b},setpts=N/(24*TB),scale={w}:{h}:flags=lanczos,setsar=1,format=yuv420p[{name}]')
            input_count+=1;labels.append(name)
        src=labels[0]
        if len(labels)>1:
            name=f'join{k}';filters.append(''.join(f'[{n}]' for n in labels)+f'concat=n={len(labels)}:v=1:a=0,setpts=N/(24*TB)[{name}]');src=name
        name=f'segv{k}'
        if after:
            filters.append(f'[{src}]setpts=PTS+{lo}/(24*TB),ass={sub}:fontsdir={font},setpts=N/(24*TB)[{name}]')
        else:filters.append(f'[{src}]setpts=N/(24*TB)[{name}]')
        vlabels.append(name)
    args+=['-i',str(master)];audioidx=input_count;alabels=[]
    if len(segments)>1:filters.append(f'[{audioidx}:a]asplit={len(segments)}'+''.join(f'[master{k}]' for k in range(len(segments))))
    for k,s in enumerate(segments):
        label=f'sega{k}'
        aud=f'master{k}' if len(segments)>1 else f'{audioidx}:a'
        filters.append(f'[{aud}]atrim=start_sample={s["start"]*2000}:end_sample={s["end"]*2000},asetpts=PTS-STARTPTS[{label}]')
        alabels.append(label)
    if len(segments)>1:
        filters.append(''.join(f'[{n}]' for n in vlabels)+f'concat=n={len(vlabels)}:v=1:a=0,setpts=N/(24*TB)[outv]')
        filters.append(''.join(f'[{n}]' for n in alabels)+f'concat=n={len(alabels)}:v=0:a=1[outa]')
        vl,al='outv','outa'
    else:vl,al=vlabels[0],alabels[0]
    target=out/f'{id}_{"after" if after else "before"}.mp4'
    args+=['-filter_complex_threads','1','-filter_complex',';'.join(filters),'-map',f'[{vl}]','-map',f'[{al}]','-r','24','-c:v','libx264','-crf','18','-preset','fast','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart','-threads','3',str(target)]
    run(args)
    run(['ffmpeg','-v','error','-xerror','-i',str(target),'-f','null','-'])
    j=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(target)]));v,a=j['streams'];n=sum(s['end']-s['start'] for s in segments)
    assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(w,h,'24/1',n)
    assert abs(float(v['duration'])-n/24)<.02 and abs(float(a['duration'])-n/24)<.025
    return target,n,j
def main():
 p=argparse.ArgumentParser();p.add_argument('ranges',type=pathlib.Path);p.add_argument('out',type=pathlib.Path);p.add_argument('--ids',default='BCD');p.add_argument('--width',type=int,default=360);p.add_argument('--height',type=int,default=640);a=p.parse_args()
 a.out.mkdir(parents=True,exist_ok=True);rows,key,camera_mode=load_receipts(a.ranges)
 plan=json.loads((ROOT/'tools/e002/master_diagnostic_plan.json').read_text());master=ROOT/'audio/voices/E002/E002_dialogue_150s_48kHz_mono.flac';baseline=ROOT/'renders/e002/repaired-candidate/ARKIES_E002_repaired_native720_review.mp4'
 assert sha(master)=='284efec7de3f23cf87b5bbc2acc7cb49d54d7338fb7b94d6fe387ae048f17a2d'
 assert sha(baseline)=='ecad20219a38e47fcf99937a411d87956e9757e3b9e7dfb0c69289f6f9b20967'
 for id in a.ids:
  segs=plan['diagnostics'][id]['segments'];start=0;clock=[]
  for s in segs:
   clock.append({'label':s['label'],'source_start_s':seconds(s['start']),'source_end_s':seconds(s['end']),'output_start_s':seconds(start)});start+=s['end']-s['start']
  if id=='E':assert start==480
  before,n,_=make(id,segs,rows,master,baseline,a.out,a.width,a.height,False)
  after,n,j=make(id,segs,rows,master,baseline,a.out,a.width,a.height,True)
  comparison=a.out/f'{id}_{"same_angle" if camera_mode=="baseline" else "authored_camera"}_before_after.mp4'
  before_label='BEFORE' if camera_mode=='baseline' else 'BEFORE ORIGINAL CAMERA'
  after_label='AFTER' if camera_mode=='baseline' else 'AFTER AUTHORED CAMERA'
  run(['ffmpeg','-v','error','-y','-i',str(before),'-i',str(after),'-filter_complex',f"[0:v]drawbox=x=0:y=0:w=iw:h=24:color=black@0.55:t=fill,drawtext=text={before_label}:x=8:y=4:fontsize=16:fontcolor=white[b];[1:v]drawbox=x=0:y=0:w=iw:h=24:color=black@0.55:t=fill,drawtext=text={after_label}:x=8:y=4:fontsize=16:fontcolor=white[a];[b][a]hstack=inputs=2[v]",'-map','[v]','-map','1:a:0','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(comparison)])
  (a.out/f'{id}_source_clock.json').write_text(json.dumps({'segments':clock,'frames':n,'source_fps':24,'render_key':key,'camera_reference':'actual frozen baseline camera transforms' if camera_mode=='baseline' else 'authored production camera; comparison BEFORE uses original baseline camera, not identical-angle','before_sha256':sha(before),'after_sha256':sha(after),'comparison_sha256':sha(comparison),'camera_mode':camera_mode,'artistic_approval':False},indent=2)+'\n')
  (a.out/f'{id}_probe.json').write_text(json.dumps(j,indent=2)+'\n')
  print(id,n,seconds(n),'seconds','render_key',key)
if __name__=='__main__':main()
