#!/usr/bin/env bash
# Full 150-second review render of the new absolute-clock direction.
# Never auto-approve the output: inspect the report, contact sheet and playback.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; cd "$ROOT"
export ARKIES_LAKSHMI_BLEND="${ARKIES_LAKSHMI_BLEND:-$ROOT/tools/e002/assets/lakshmi/Lakshmi_draft.blend}"
OUT="${1:?output folder required}"; mkdir -p "$OUT"
node tools/e002/build_direction.mjs
python - <<'PY' > "$OUT/requests.tsv"
import json
p=json.load(open('projects/E002_staging_review.json'))['edits']['E002']['cuts']
for i,c in enumerate(p,1):
 off=c['start']%2; span=c['end']-c['start']-off
 print(i,off,span,(span+1)//2,sep='\t')
PY
export OUT ROOT
function render() {
 i="$1"; offset="$2"; span="$3"; frames="$4"; D="$OUT/shot_$(printf %02d "$i")"; mkdir -p "$D"
 if test -s "$D/shot.mp4";then
  have="$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$D/shot.mp4")"
  if test "$have" = "$frames";then return;fi
 fi
 # Fresh cache if a previous interrupted one failed. Preserve any complete source proof.
 if test -e "$D/cache"; then mv "$D/cache" "$D/cache_old_$(date +%s)"; fi
 node tools/blender/shot.mjs E002 "$i" --project projects/E002_staging_review.json --offset "$offset" --frames "$span" --step 2 --out "$D/cache" >"$D/bake.log" 2>&1
 blender -t "${E002_BLENDER_THREADS:-3}" -b --factory-startup --python-exit-code 80 -P tools/blender/open_cache.py -- "$D/cache" >"$D/import.log" 2>&1
 blender -t "${E002_BLENDER_THREADS:-3}" -b "$D/cache/Shot.blend" --python-exit-code 82 -P tools/e002/render_set.py -- "$D/cache" "$D/render" >"$D/render.log" 2>&1
 count="$(find "$D/render" -maxdepth 1 -name 'frame_*.png' | wc -l)"
 test "$count" = "$frames"
 ffmpeg -nostdin -v error -framerate 24 -start_number 1 -i "$D/render/frame_%04d.png" -an -c:v libx264 -crf 18 -preset fast -pix_fmt yuv420p -threads 2 "$D/shot.tmp.mp4"
 mv "$D/shot.tmp.mp4" "$D/shot.mp4"
 # Preserve diagnostic last/first stills and logs; clean generated per-frame cache only.
 cp "$D/render/frame_0001.png" "$D/first.png"; cp "$(find "$D/render" -name 'frame_*.png' | sort | tail -1)" "$D/last.png"
 rm "$D/render"/frame_*.png; rm "$D/cache/Shot.pc2"
 printf 'shot %02d rendered: %s frames\n' "$i" "$frames"
}
export -f render
if [[ "${E002_ASSEMBLE_ONLY:-0}" != 1 ]]; then
 if [[ -n "${E002_GROUP:-}" ]]; then
  awk -v g="$E002_GROUP" '($1-1)%7==g {print}' "$OUT/requests.tsv" > "$OUT/group.tsv"
  xargs -a "$OUT/group.tsv" -n4 -P"${E002_WORKERS:-2}" bash -c 'render "$@"' _
  exit 0
 fi
 xargs -a "$OUT/requests.tsv" -n4 -P"${E002_WORKERS:-2}" bash -c 'render "$@"' _
fi
python - "$OUT" <<'PY'
import pathlib,sys
p=pathlib.Path(sys.argv[1]); files=sorted(p.glob('shot_*/shot.mp4'));assert len(files)==35
(p/'concat.txt').write_text(''.join("file '"+str(f.resolve())+"'\n" for f in files))
PY
ffmpeg -nostdin -v error -f concat -safe 0 -i "$OUT/concat.txt" -c copy "$OUT/picture.mp4"
ffmpeg -nostdin -v error -i "$OUT/picture.mp4" -i audio/voices/E002/E002_dialogue_150s_48kHz_mono.flac -vf "subtitles=audio/voices/E002/E002_measured.te.srt:fontsdir=audio/fonts:force_style='Fontname=Noto Sans Telugu,FontSize=17,Outline=1.6,MarginV=36'" -map 0:v:0 -map 1:a:0 -c:v libx264 -crf 20 -preset fast -c:a aac -b:a 128k -movflags +faststart -threads 4 "$OUT/ARKIES_E002_staging_review.mp4"
ffprobe -v error -show_streams -show_format -of json "$OUT/ARKIES_E002_staging_review.mp4" > "$OUT/probe.json"
