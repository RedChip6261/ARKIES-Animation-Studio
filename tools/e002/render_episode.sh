#!/usr/bin/env bash
# Render exact 24 fps from the absolute 48 Hz edit. Never infer visual approval
# from technical checks. E002_WIDTH/HEIGHT must match the native renderer.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; cd "$ROOT"
OUT="$(realpath -m "${1:?output folder required}")"; mkdir -p "$OUT"
export ARKIES_LAKSHMI_BLEND="${ARKIES_LAKSHMI_BLEND:-$ROOT/tools/e002/assets/lakshmi/Lakshmi_draft.blend}"
export E002_WIDTH="${E002_WIDTH:-480}" E002_HEIGHT="${E002_HEIGHT:-854}"
export E002_SAMPLES="${E002_SAMPLES:-8}"
export E002_GROUP_COUNT="${E002_GROUP_COUNT:-7}" E002_WORKERS="${E002_WORKERS:-1}"
[[ "$E002_WIDTH" =~ ^[1-9][0-9]*$ && "$E002_HEIGHT" =~ ^[1-9][0-9]*$ ]]
(( E002_WIDTH % 2 == 0 && E002_HEIGHT % 2 == 0 ))
[[ "$E002_GROUP_COUNT" =~ ^[1-9][0-9]*$ && "$E002_WORKERS" =~ ^[1-9][0-9]*$ ]]
(( E002_GROUP_COUNT <= 35 ))
export ROOT OUT
node tools/e002/build_direction.mjs
python3 - <<'PY'
import json, os, pathlib, hashlib
r=pathlib.Path(os.environ['ROOT'])
o=pathlib.Path(os.environ['OUT'])
v=r/'audio/voices/E002'
t=json.loads((v/'verified_timing.json').read_text())
assert (t['episode'],t['rate'],t['master_samples'],t['duration'])==('E002',48000,7200000,150)
assert len(t['cues'])==17
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(v/t['master_flac'])==t['master_flac_sha256'], 'Dialogue master changed'
for i,c in enumerate(t['cues'],1):
    assert c['cue']==f'D{i:02d}' and sha(v/c['file'])==c['source_sha256'], 'Original cue changed'
    assert 0<=c['start_sample']<c['end_sample']<=7200000
    if i>1: assert t['cues'][i-2]['end_sample']<=c['start_sample']
p=json.loads((r/'projects/E002_staging_review.json').read_text())['edits']['E002']
cuts=p['cuts']; assert len(cuts)==35 and p['frames']==7200
requests=[]; cursor=0
for i,c in enumerate(cuts,1):
    start,end=c['start'],c['end']
    assert start==cursor and end>start
    cursor=end
    offset=start%2
    span=end-start-offset
    frames=(span+1)//2
    assert frames==(end+1)//2-(start+1)//2 and frames>0
    requests.append((i,offset,span,frames))
assert cursor==7200 and sum(q[3] for q in requests)==3600
# Greedy longest-first packing is deterministic and avoids a single
# disproportionately long matrix runner. Requests keep their cut order.
groups=int(os.environ['E002_GROUP_COUNT'])
loads=[0]*groups; assignment={}
for row in sorted(requests,key=lambda q:(-q[3],q[0])):
    g=min(range(groups),key=lambda g:(loads[g],g))
    assignment[row[0]]=g; loads[g]+=row[3]
(out:=o/'requests.tsv').write_text(''.join('\t'.join(map(str,q))+'\n' for q in requests))
(o/'groups.tsv').write_text(''.join('\t'.join(map(str,(*q,assignment[q[0]])))+'\n' for q in requests))
# Render key guards resume and artifact mixing. Include renderer dependencies,
# configuration, actual source voice/timing and the independent character asset.
h=hashlib.sha256()
for folder in ('src','studio','tools/blender','tools/e002','vendor'):
    for f in sorted((r/folder).rglob('*')):
        if f.is_file() and '__pycache__' not in f.parts and f.suffix!='.pyc':
            h.update(str(f.relative_to(r)).encode()+b'\0')
            with f.open('rb') as inp:
                for chunk in iter(lambda:inp.read(1024*1024),b''): h.update(chunk)
for f in (r/'projects/E002_staging_review.json',v/'verified_timing.json',v/'E002_measured.te.srt',pathlib.Path(os.environ['ARKIES_LAKSHMI_BLEND'])):
    h.update(f.name.encode()+b'\0');h.update(bytes.fromhex(sha(f)))
for k,v in sorted(os.environ.items()):
    if k in ('E002_WIDTH','E002_HEIGHT','E002_SAMPLES','E002_DENOISE','E002_ENGINE','E002_RENDER_ENGINE') or k.startswith('E002_CYCLES_'):
        h.update(f'{k}={v}\n'.encode())
key=h.hexdigest()
(o/'render-key.txt').write_text(key+'\n')
print(json.dumps({'frames':3600,'width':int(os.environ['E002_WIDTH']),'height':int(os.environ['E002_HEIGHT']),'group_frames':loads,'render_key':key}))
PY
export E002_RENDER_KEY="$(cat "$OUT/render-key.txt")"
if [[ "${E002_PLAN_ONLY:-0}" == 1 ]]; then exit 0; fi

# Receipts are produced only for a complete native shot. Resume and assembly
# independently verify the receipt, real media properties and byte hash.
function shot_receipt() {
 python3 - "$1" "$2" "$3" <<'PY'
import hashlib,json,os,pathlib,subprocess,sys
d=pathlib.Path(sys.argv[1]); count=int(sys.argv[2]); mode=sys.argv[3]
p=d/'shot.mp4'; receipt=d/'receipt.json'
m=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
assert len(m['streams'])==1
s=m['streams'][0]
assert (s['codec_type'],s['width'],s['height'],s['avg_frame_rate'],s['r_frame_rate'],int(s['nb_frames']))==('video',int(os.environ['E002_WIDTH']),int(os.environ['E002_HEIGHT']),'24/1','24/1',count)
assert abs(float(s['duration'])-count/24)<.001
assert all((d/f).is_file() and (d/f).stat().st_size>0 for f in ('first.png','mid.png','last.png'))
h=hashlib.sha256()
with p.open('rb') as inp:
    for chunk in iter(lambda:inp.read(1024*1024),b''):h.update(chunk)
expected={'render_key':os.environ['E002_RENDER_KEY'],'frames':count,'width':s['width'],'height':s['height'],'fps':'24/1','sha256':h.hexdigest()}
if mode=='write':
    tmp=receipt.with_suffix('.tmp');tmp.write_text(json.dumps(expected,indent=2)+'\n');tmp.replace(receipt)
else:
    assert json.loads(receipt.read_text())==expected,'Stale or corrupted render receipt'
PY
}
export -f shot_receipt
function render() {
 set -euo pipefail
 i="$1"; offset="$2"; span="$3"; frames="$4"; D="$OUT/shot_$(printf %02d "$i")"; mkdir -p "$D"
 if test -s "$D/receipt.json" && shot_receipt "$D" "$frames" check >/dev/null 2>&1;then
  printf 'shot %02d resumed: %s frames\n' "$i" "$frames"; return
 fi
 # Never reuse an incomplete or mismatched shot. Work in a fresh cache.
 rm -rf "$D/cache" "$D/render"
 rm -f "$D/shot.tmp.mp4" "$D/receipt.json" "$D/first.png" "$D/mid.png" "$D/last.png"
 node tools/blender/shot.mjs E002 "$i" --project projects/E002_staging_review.json --offset "$offset" --frames "$span" --step 2 --out "$D/cache" >"$D/bake.log" 2>&1
 blender -t "${E002_BLENDER_THREADS:-3}" -b --factory-startup --python-exit-code 80 -P tools/blender/open_cache.py -- "$D/cache" >"$D/import.log" 2>&1
 blender -t "${E002_BLENDER_THREADS:-3}" -b "$D/cache/Shot.blend" --python-exit-code 82 -P tools/e002/render_set.py -- "$D/cache" "$D/render" >"$D/render.log" 2>&1
 count="$(find "$D/render" -maxdepth 1 -name 'frame_*.png' | wc -l)"
 test "$count" = "$frames"
 # Catch missing filenames, and forbid resizing or final cadence conversion.
 python3 - "$D/render" "$frames" <<'PY'
import os,pathlib,struct,sys
d=pathlib.Path(sys.argv[1]); n=int(sys.argv[2])
for i in range(1,n+1):
    p=d/f'frame_{i:04d}.png'
    with p.open('rb') as f: h=f.read(24)
    assert h[:8]==b'\x89PNG\r\n\x1a\n' and h[12:16]==b'IHDR'
    assert struct.unpack('>II',h[16:24])==(int(os.environ['E002_WIDTH']),int(os.environ['E002_HEIGHT'])),p
PY
 ffmpeg -nostdin -y -v error -xerror -framerate 24 -start_number 1 -i "$D/render/frame_%04d.png" -an -c:v libx264 -crf 17 -preset fast -pix_fmt yuv420p -threads 2 "$D/shot.tmp.mp4"
 ffmpeg -nostdin -v error -xerror -i "$D/shot.tmp.mp4" -f null -
 mv "$D/shot.tmp.mp4" "$D/shot.mp4"
 cp "$D/render/frame_0001.png" "$D/first.png"
 cp "$D/render/frame_$(printf %04d "$(( (frames+1)/2 ))").png" "$D/mid.png"
 cp "$D/render/frame_$(printf %04d "$frames").png" "$D/last.png"
 shot_receipt "$D" "$frames" write
 # Delete disposable per-frame image/cache files only after receipt succeeds.
 rm "$D/render"/frame_*.png; rm -f "$D/cache/Shot.pc2"
 printf 'shot %02d rendered: %s frames\n' "$i" "$frames"
}
export -f render

if [[ "${E002_ASSEMBLE_ONLY:-0}" != 1 ]]; then
 if [[ -n "${E002_GROUP:-}" ]]; then
  [[ "$E002_GROUP" =~ ^[0-9]+$ ]] && (( E002_GROUP < E002_GROUP_COUNT ))
  awk -v g="$E002_GROUP" '$5==g {print $1,$2,$3,$4}' "$OUT/groups.tsv" > "$OUT/group.tsv"
  xargs -a "$OUT/group.tsv" -n4 -P"$E002_WORKERS" bash -c 'render "$@"' _
  exit 0
 fi
 xargs -a "$OUT/requests.tsv" -n4 -P"$E002_WORKERS" bash -c 'render "$@"' _
fi
# Assemble only the exact 35 locked native-resolution shots, never fallback.
while IFS=$'\t' read -r i offset span frames; do
 shot_receipt "$OUT/shot_$(printf %02d "$i")" "$frames" check
done < "$OUT/requests.tsv"
python3 - "$OUT" <<'PY'
import pathlib,sys
p=pathlib.Path(sys.argv[1]); files=[p/f'shot_{i:02d}'/'shot.mp4' for i in range(1,36)]
assert all(f.is_file() for f in files)
(p/'concat.txt').write_text(''.join("file '"+str(f.resolve())+"'\n" for f in files))
PY
ffmpeg -nostdin -y -v error -xerror -f concat -safe 0 -i "$OUT/concat.txt" -c copy "$OUT/picture.mp4"
VOICE=audio/voices/E002/E002_dialogue_150s_48kHz_mono.flac
# Only the supplied master is mapped. No edits, mix, extra music, or new voices.
ffmpeg -nostdin -y -v error -xerror -i "$OUT/picture.mp4" -i "$VOICE" -vf "settb=1/48000,setpts=N*2000,subtitles=audio/voices/E002/E002_measured.te.srt:fontsdir=audio/fonts:force_style='Fontname=Noto Sans Telugu,FontSize=17,Outline=1.6,MarginV=36'" -map 0:v:0 -map 1:a:0 -c:v libx264 -crf 17 -preset fast -r 24 -fps_mode cfr -c:a aac -b:a 160k -movflags +faststart -threads 4 "$OUT/final.tmp.mp4"
ffmpeg -nostdin -v error -xerror -i "$OUT/final.tmp.mp4" -f null -
ffprobe -v error -show_streams -show_format -of json "$OUT/final.tmp.mp4" > "$OUT/probe.json"
python3 - "$OUT" <<'PY'
import json,os,pathlib,subprocess,sys
o=pathlib.Path(sys.argv[1])
j=json.loads((o/'probe.json').read_text())
assert len(j['streams'])==2
v=next(s for s in j['streams'] if s['codec_type']=='video')
a=next(s for s in j['streams'] if s['codec_type']=='audio')
assert (v['width'],v['height'],v['avg_frame_rate'],v['r_frame_rate'],int(v['nb_frames']))==(int(os.environ['E002_WIDTH']),int(os.environ['E002_HEIGHT']),'24/1','24/1',3600)
assert abs(float(v['duration'])-150)<.001
assert abs(float(a['duration'])-150)<.05 and a['sample_rate']=='48000' and a['channels']==1
assert abs(float(j['format']['duration'])-150)<.05
# Verify all decoded video PTS, not merely the reported average FPS.
p=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_frames','-show_entries','frame=best_effort_timestamp','-of','json',str(o/'final.tmp.mp4')]))
pts=[int(f['best_effort_timestamp']) for f in p['frames']]
num,den=map(int,v['time_base'].split('/'))
assert len(pts)==3600 and pts[0]==0
assert all((y-x)*num*24==den for x,y in zip(pts,pts[1:]))
print('Native dimensions, every decoded frame PTS, duration, exact input voice lock and complete output decode PASS; artistic review pending.')
PY
mv "$OUT/final.tmp.mp4" "$OUT/ARKIES_E002_staging_review.mp4"
