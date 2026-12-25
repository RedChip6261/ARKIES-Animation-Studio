#!/usr/bin/env bash
# Short native frame candidate, never a full episode or production approval.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; cd "$ROOT"
OUT="${1:?output directory}"; mode="${2:?motion or still}"; cut="${3:?cut number}"
export ARKIES_LAKSHMI_BLEND="$ROOT/tools/e002/assets/lakshmi/Lakshmi_draft.blend"
export E002_WIDTH="${E002_WIDTH:-360}" E002_HEIGHT="${E002_HEIGHT:-640}" E002_SAMPLES="${E002_SAMPLES:-8}" E002_DENOISE="${E002_DENOISE:-1}"
mkdir -p "$OUT"
node tools/e002/build_direction.mjs
node tools/e002/test_staging.mjs
E002_PLAN_ONLY=1 bash tools/e002/render_episode.sh "$OUT/lock" >"$OUT/source-lock.log"
# Global frame clock: actual 24 fps frames 787..897 (32.7917..37.4167s).
# These cross the full cut9 and actual cut8→9→10 boundary.
read -r offset span count start < <(python - "$cut" "$mode" <<'PY'
import json,sys,os
i=int(sys.argv[1]);mode=sys.argv[2];c=json.load(open('projects/E002_staging_review.json'))['edits']['E002']['cuts'][i-1]
a,b=(c['start']+1)//2,(c['end']+1)//2
if mode=='motion': start,end=max(a,787),min(b,898)
else:
 samples={1:0.7,2:4.2,5:18.4,13:51.0,19:79.5,20:83.8,24:100.9,32:135.1,33:138.5,34:142.25,35:148.65}
 t=float(os.environ['E002_PROOF_TIME']) if 'E002_PROOF_TIME' in os.environ else samples[i]
 start=max(a,min(b-1,round(t*24)));end=start+1
assert end>start
off=2*start-c['start'];span=min(2*(end-start),c['end']-2*start);assert (span+1)//2==end-start;print(off,span,end-start,start)
PY
)
D="$OUT/shot_$(printf %02d "$cut")";mkdir -p "$D"
node tools/blender/shot.mjs E002 "$cut" --project projects/E002_staging_review.json --offset "$offset" --frames "$span" --step 2 --out "$D/cache" >"$D/bake.log" 2>&1
blender -t "${E002_BLENDER_THREADS:-4}" -b --factory-startup --python-exit-code 80 -P tools/blender/open_cache.py -- "$D/cache" >"$D/import.log" 2>&1
args=();test "$mode" = still && args+=(--still)
blender -t "${E002_BLENDER_THREADS:-4}" -b "$D/cache/Shot.blend" --python-exit-code 82 -P tools/e002/render_set.py -- "$D/cache" "$D/render" "${args[@]}" >"$D/render.log" 2>&1
if test "$mode" = motion; then
 test "$(find "$D/render" -name 'frame_*.png' | wc -l)" = "$count"
 ffmpeg -nostdin -v error -framerate 24 -start_number 1 -i "$D/render/frame_%04d.png" -an -c:v libx264 -crf 17 -preset fast -pix_fmt yuv420p "$D/shot.mp4"
 ffmpeg -v error -xerror -i "$D/shot.mp4" -f null -
 ffprobe -v error -select_streams v:0 -show_entries stream=width,height,nb_frames,avg_frame_rate -of json "$D/shot.mp4" >"$D/probe.json"
 python - "$D" "$start" "$count" <<'PY'
import sys,json,pathlib,os,hashlib
d=pathlib.Path(sys.argv[1]);n=int(sys.argv[3]);v=json.loads((d/'probe.json').read_text())['streams'][0]
assert (v['width'],v['height'],int(v['nb_frames']),v['avg_frame_rate'])==(int(os.environ['E002_WIDTH']),int(os.environ['E002_HEIGHT']),n,'24/1')
(d/'proof_receipt.json').write_text(json.dumps({'start_frame24':int(sys.argv[2]),'frames':n,'sha256':hashlib.sha256((d/'shot.mp4').read_bytes()).hexdigest()})+'\n')
PY
 cp "$D/render/frame_0001.png" "$D/first.png";cp "$(find "$D/render" -name 'frame_*.png'|sort|tail -1)" "$D/last.png"
else test -s "$D/render/proof.png";cp "$D/render/proof.png" "$D/still.png";fi
