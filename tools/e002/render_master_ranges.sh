#!/usr/bin/env bash
# Native diagnostic ranges only, never the full 150s episode.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)";cd "$ROOT"
OUT="${1:?output root}"; IDS="${2:-BCD}"; GROUP="${3:-0}"; GROUPS_N="${4:-12}"
export E002_WIDTH="${E002_WIDTH:-360}" E002_HEIGHT="${E002_HEIGHT:-640}" E002_SAMPLES="${E002_SAMPLES:-8}" E002_DENOISE="${E002_DENOISE:-1}" ARKIES_LAKSHMI_BLEND="$ROOT/tools/e002/assets/lakshmi/Lakshmi_draft.blend" E002_QA_CLOTH=1
mkdir -p "$OUT"
# Distinguish exact comparison camera from authored production camera in the render key and receipt.
if test -n "${MASTER_BASELINE_ROOT:-}";then
 export E002_CAMERA_REFERENCE=baseline
else
 export E002_CAMERA_REFERENCE=authored
fi
node tools/e002/build_direction.mjs
node tools/e002/test_staging.mjs
node tools/e002/test_churn_layout.mjs
E002_PLAN_ONLY=1 bash tools/e002/render_episode.sh "$OUT/lock" >"$OUT/source-lock.log"
KEY="$(cat "$OUT/lock/render-key.txt")";export KEY
reuse=()
if test -n "${MASTER_KEEP_RECEIPTS:-}";then
 reuse=(--existing "$MASTER_KEEP_RECEIPTS" --render-key "$KEY")
fi
python tools/e002/master_diagnostic_plan.py --ids "$IDS" --groups "$GROUPS_N" --out "$OUT/plan.json" "${reuse[@]}"
python - "$OUT/plan.json" "$GROUP" <<'PY' >"$OUT/group.tsv"
import json,sys
p=json.load(open(sys.argv[1]));g=int(sys.argv[2])
for r in p['groups'][g]:print(r['range_id'],r['cut'],r['start'],r['end'],r['offset'],r['span'],r['frames'],sep='\t')
PY
while IFS=$'\t' read -r id cut start end off span count <&3; do
 D="$OUT/$id";mkdir -p "$D"
 # Respect durable same-key receipts. Never reuse prior rejected geometry.
 if test -s "$D/receipt.json" && test -s "$D/shot.mp4";then
  if python - "$D" "$start" "$end" <<'PY'
import hashlib,json,os,pathlib,sys
d=pathlib.Path(sys.argv[1]);r=json.loads((d/'receipt.json').read_text())
assert r['render_key']==os.environ['KEY'] and r['start']==int(sys.argv[2]) and r['end']==int(sys.argv[3])
assert hashlib.sha256((d/'shot.mp4').read_bytes()).hexdigest()==r['sha256']
PY
  then echo "Reuse verified $id";continue;fi
 fi
 # Cache must be freshly baked for the exact current source.
 if test -d "$D/cache";then mv "$D/cache" "$D/cache_old_$(date +%s)";fi
 node tools/blender/shot.mjs E002 "$cut" --project projects/E002_staging_review.json --offset "$off" --frames "$span" --step 2 --out "$D/cache" >"$D/bake.log" 2>&1
 # Identical actual camera geometry for diagnostic before/after (not only
 # a similar lens preset). Preserve authored candidate cameras separately.
 if test -n "${MASTER_BASELINE_ROOT:-}";then
  cp "$D/cache/camera.json" "$D/cache/candidate_camera.json"
  node tools/e002/master_camera_reference.mjs "$MASTER_BASELINE_ROOT" "$cut" "$start" "$end" "$D/cache/camera.json"
  python - "$D/cache" <<'PYQA'
import json,pathlib,sys
p=pathlib.Path(sys.argv[1]);before=json.loads((p/'camera.json').read_text());after=json.loads((p/'candidate_camera.json').read_text())
assert len(before)==len(after) and all(len(a)==len(b)==9 for a,b in zip(before,after))
(p/'camera_compare.json').write_text(json.dumps({'reference':'actual frozen baseline camera transforms','frames':len(before),'max_authored_candidate_delta':max(abs(a-b) for x,y in zip(before,after) for a,b in zip(x,y))})+'\n')
PYQA
 fi

 blender -t "${E002_BLENDER_THREADS:-4}" -b --factory-startup --python-exit-code 80 -P tools/blender/open_cache.py -- "$D/cache" >"$D/import.log" 2>&1
 blender -t "${E002_BLENDER_THREADS:-4}" -b "$D/cache/Shot.blend" --python-exit-code 82 -P tools/e002/render_set.py -- "$D/cache" "$D/render" >"$D/render.log" 2>&1
 test "$(find "$D/render" -name 'frame_*.png' | wc -l)" = "$count"
 ffmpeg -nostdin -v error -framerate 24 -start_number 1 -i "$D/render/frame_%04d.png" -an -c:v libx264 -crf 17 -preset fast -pix_fmt yuv420p -threads 2 "$D/shot.mp4"
 ffmpeg -nostdin -v error -xerror -i "$D/shot.mp4" -f null -
 ffprobe -v error -select_streams v:0 -show_entries stream=width,height,nb_frames,avg_frame_rate -of json "$D/shot.mp4" > "$D/probe.json"
 python - "$D" "$start" "$end" "$count" <<'PY'
import hashlib,json,os,pathlib,sys
d=pathlib.Path(sys.argv[1]);a,b,n=map(int,sys.argv[2:]);p=d/'shot.mp4';v=json.loads((d/'probe.json').read_text())['streams'][0]
assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(int(os.environ['E002_WIDTH']),int(os.environ['E002_HEIGHT']),'24/1',n)
r={'render_key':os.environ['KEY'],'start':a,'end':b,'frames':n,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'camera_sha256':hashlib.sha256((d/'cache/camera.json').read_bytes()).hexdigest(),'camera_reference':os.environ['E002_CAMERA_REFERENCE'],'source_commit':os.environ.get('GITHUB_SHA','local-proof')}
(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
PY
 cp "$D/render/frame_0001.png" "$D/first.png";cp "$(find "$D/render" -name 'frame_*.png'|sort|sed -n "$(( (count+1)/2 ))p")" "$D/mid.png";cp "$(find "$D/render" -name 'frame_*.png'|sort|tail -1)" "$D/last.png"
 # Alternate diagnostic camera exposes seated garment and wrist attachment.
 if [[ "$cut" = 1 || "$cut" = 5 || "$cut" = 19 ]];then
  blender -t "${E002_BLENDER_THREADS:-4}" -b "$D/render/staged.blend" --python-exit-code 84 -P tools/e002/master_alternate_view.py -- "$D" "$cut" >"$D/alternate.log" 2>&1
 fi
 if [[ "$cut" = 5 ]];then
  mkdir -p "$D/churn_wide"
  blender -t "${E002_BLENDER_THREADS:-4}" -b "$D/render/staged.blend" --python-exit-code 84 -P tools/e002/master_alternate_view.py -- "$D/churn_wide" "$cut" --wide-churn >"$D/churn_wide.log" 2>&1
  cp "$D/churn_wide/alternate.png" "$D/churn_wide.png";cp "$D/churn_wide/alternate.json" "$D/churn_wide.json"
 fi
 cp "$D/render/master_prop_contact_qa.json" "$D/prop_qa.json"
 test ! -s "$D/cache/camera_compare.json" || cp "$D/cache/camera_compare.json" "$D/camera_compare.json"
 test ! -s "$D/render/master_cloth_qa.json" || cp "$D/render/master_cloth_qa.json" "$D/cloth_qa.json"
 test ! -s "$D/render/master_churn_qa.json" || cp "$D/render/master_churn_qa.json" "$D/churn_qa.json"
 rm "$D/render"/frame_*.png "$D/cache/Shot.pc2"
 echo "Native diagnostic range $id complete, $count frames"
done 3< "$OUT/group.tsv"
# Every assigned range must exist and match its real output, not merely an exit 0.
python - "$OUT" <<'PYGATE'
import json,pathlib,hashlib,os,sys
d=pathlib.Path(sys.argv[1]);expected=[line.split('\t') for line in (d/'group.tsv').read_text().splitlines() if line]
for ident,cut,start,end,off,span,count in expected:
 p=d/ident;r=json.loads((p/'receipt.json').read_text())
 assert r['render_key']==os.environ['KEY'] and r['start']==int(start) and r['end']==int(end) and r['frames']==int(count),ident
 assert hashlib.sha256((p/'shot.mp4').read_bytes()).hexdigest()==r['sha256'],ident
print('All assigned native ranges covered:',len(expected),sum(int(r[-1]) for r in expected),'frames')
PYGATE
